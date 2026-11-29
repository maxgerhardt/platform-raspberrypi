// FatFs disk I/O on a USB mass storage device of the TinyUSB host (LUN 0). FatFs expects blocking reads and writes,
// so each request starts the SCSI command and runs tuh_task() until it is done, like TinyUSB's msc_file_explorer
// example. Only call FatFs functions from the main loop, not from TinyUSB callbacks.

#include "ff.h"
#include "diskio.h"
#include "tusb.h"

#include "msc_disk.h"

static volatile bool busy;
static volatile bool failed;

static uint8_t disk_addr; // TinyUSB device address of the mass storage device, 0 if none

void msc_disk_attach(uint8_t dev_addr) { disk_addr = dev_addr; }
void msc_disk_detach(void) { disk_addr = 0; }
uint8_t msc_disk_address(void) { return disk_addr; }

static bool io_complete(uint8_t dev_addr, tuh_msc_complete_data_t const* cb_data) {
    (void) dev_addr;
    failed = cb_data->csw->status != 0;
    busy = false;
    return true;
}

// waits until the device is ready for a command, then until the started command is done
static bool wait_ready(void) {
    while (disk_addr && !tuh_msc_ready(disk_addr)) tuh_task();
    return disk_addr != 0;
}

static DRESULT wait_done(void) {
    while (busy && disk_addr) tuh_task();
    if (busy) {
        busy = false; // device was removed
        return RES_NOTRDY;
    }
    return failed ? RES_ERROR : RES_OK;
}

DSTATUS disk_status(BYTE pdrv) {
    return (pdrv == 0 && disk_addr && tuh_msc_mounted(disk_addr)) ? 0 : STA_NOINIT;
}

DSTATUS disk_initialize(BYTE pdrv) {
    return disk_status(pdrv); // the TinyUSB MSC driver already initialized the device when it was mounted
}

DRESULT disk_read(BYTE pdrv, BYTE* buff, LBA_t sector, UINT count) {
    if (disk_status(pdrv) || !wait_ready()) return RES_NOTRDY;
    busy = true;
    if (!tuh_msc_read10(disk_addr, 0, buff, sector, (uint16_t) count, io_complete, 0)) {
        busy = false;
        return RES_ERROR;
    }
    return wait_done();
}

DRESULT disk_write(BYTE pdrv, const BYTE* buff, LBA_t sector, UINT count) {
    if (disk_status(pdrv) || !wait_ready()) return RES_NOTRDY;
    busy = true;
    if (!tuh_msc_write10(disk_addr, 0, buff, sector, (uint16_t) count, io_complete, 0)) {
        busy = false;
        return RES_ERROR;
    }
    return wait_done();
}

DRESULT disk_ioctl(BYTE pdrv, BYTE cmd, void* buff) {
    if (disk_status(pdrv)) return RES_NOTRDY;
    switch (cmd) {
        case CTRL_SYNC:
            return wait_ready() ? RES_OK : RES_NOTRDY; // writes are done when their command completes
        case GET_SECTOR_COUNT:
            *(LBA_t*) buff = tuh_msc_get_block_count(disk_addr, 0);
            return RES_OK;
        case GET_SECTOR_SIZE:
            *(WORD*) buff = (WORD) tuh_msc_get_block_size(disk_addr, 0);
            return RES_OK;
        case GET_BLOCK_SIZE:
            *(DWORD*) buff = 1; // erase block size unknown
            return RES_OK;
        default:
            return RES_PARERR;
    }
}
