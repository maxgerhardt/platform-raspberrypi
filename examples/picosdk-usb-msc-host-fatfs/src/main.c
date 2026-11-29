// USB mass storage (USB stick, card reader) on a USB host port on PIO-USB, with the FatFs file system, and USB
// stdio on the native USB port at the same time.
//
// pico_stdio_usb drives TinyUSB (no PIO_USE_TINYUSB_* options): the project's include/tusb_config.h has its device
// part plus the host on PIO-USB. When a drive is connected, its FAT volume (partition 1) is mounted, and its
// information and root directory are shown. Commands, one key on the USB serial port:
//   i  volume information     l  list the root directory     w  write and read back test files
//   r  show TEST.TXT          F  format: new partition table and a 2 GB FAT16 partition (ERASES THE DRIVE)

#include <stdio.h>
#include <string.h>

#include "pico/stdlib.h"
#include "hardware/clocks.h"
#include "tusb.h"
#include "pio_usb.h"
#include "ff.h"

#include "msc_disk.h"

#ifndef PIO_USB_DP_PIN
#define PIO_USB_DP_PIN 16 // D+ of the host port, D- is the next GPIO
#endif

// FatFs volume 0 is partition 1 of drive 0
PARTITION VolToPart[FF_VOLUMES] = {{0, 1}};

static FATFS fs;
static FIL file;
static BYTE work[4096]; // for f_fdisk() / f_mkfs(), and as I/O buffer
static volatile bool mount_pending, unmount_pending;
static bool mounted;

static const char* fresult_str(FRESULT res) {
    static const char* const names[] = {
        "OK", "DISK_ERR", "INT_ERR", "NOT_READY", "NO_FILE", "NO_PATH", "INVALID_NAME", "DENIED", "EXIST",
        "INVALID_OBJECT", "WRITE_PROTECTED", "INVALID_DRIVE", "NOT_ENABLED", "NO_FILESYSTEM", "MKFS_ABORTED",
        "TIMEOUT", "LOCKED", "NOT_ENOUGH_CORE", "TOO_MANY_OPEN_FILES", "INVALID_PARAMETER"};
    return res < sizeof(names) / sizeof(names[0]) ? names[res] : "?";
}

static void show_info(void) {
    DWORD free_clusters;
    FATFS* pfs;
    FRESULT res = f_getfree("", &free_clusters, &pfs);
    if (res != FR_OK) {
        printf("f_getfree: %s\n", fresult_str(res));
        return;
    }
    char label[12] = "";
    f_getlabel("", label, NULL);
    const char* type = pfs->fs_type == FS_FAT12 ? "FAT12" : pfs->fs_type == FS_FAT16 ? "FAT16" : "FAT32";
    uint64_t cluster_bytes = (uint64_t) pfs->csize * FF_MAX_SS;
    printf("volume: %s, label \"%s\", %lu clusters of %lu bytes, %llu MB total, %llu MB free\n", type, label,
           (unsigned long) (pfs->n_fatent - 2), (unsigned long) cluster_bytes,
           (unsigned long long) ((pfs->n_fatent - 2) * cluster_bytes / 1000000),
           (unsigned long long) (free_clusters * cluster_bytes / 1000000));
}

static void list_root(void) {
    DIR dir;
    FILINFO info;
    FRESULT res = f_opendir(&dir, "/");
    if (res != FR_OK) {
        printf("f_opendir: %s\n", fresult_str(res));
        return;
    }
    printf("root directory:\n");
    unsigned count = 0;
    while (f_readdir(&dir, &info) == FR_OK && info.fname[0]) {
        printf("  %s %10lu  %s\n", (info.fattrib & AM_DIR) ? "<DIR>" : "     ", (unsigned long) info.fsize,
               info.fname);
        count++;
    }
    f_closedir(&dir);
    printf("  (%u entries)\n", count);
}

static void mount_volume(void) {
    FRESULT res = f_mount(&fs, "", 1);
    mounted = res == FR_OK;
    if (mounted) {
        show_info();
        list_root();
    } else {
        printf("f_mount: %s%s\n", fresult_str(res), res == FR_NO_FILESYSTEM ? " (format it with F)" : "");
    }
}

static void format_fat16(void) {
    LBA_t sectors = tuh_msc_get_block_count(msc_disk_address(), 0);
    // FAT16 allows up to 65524 clusters: 2 GB with 32 kB clusters
    LBA_t part_sectors = 2000000000ull / FF_MAX_SS;
    if (part_sectors > sectors - 2048) part_sectors = sectors - 2048;
    printf("creating a partition table with one %lu MB partition...\n",
           (unsigned long) ((uint64_t) part_sectors * FF_MAX_SS / 1000000));
    f_mount(NULL, "", 0);
    mounted = false;
    LBA_t plist[] = {part_sectors, 0};
    FRESULT res = f_fdisk(0, plist, work);
    if (res != FR_OK) {
        printf("f_fdisk: %s\n", fresult_str(res));
        return;
    }
    printf("formatting partition 1 as FAT16...\n");
    MKFS_PARM opt = {.fmt = FM_FAT, .n_fat = 2, .align = 0, .n_root = 512, .au_size = 0};
    res = f_mkfs("", &opt, work, sizeof(work));
    if (res != FR_OK) {
        printf("f_mkfs: %s\n", fresult_str(res));
        return;
    }
    mount_volume();
    if (mounted) {
        f_setlabel("PICO");
        show_info();
    }
}

static void write_test(void) {
    // a text file
    FRESULT res = f_open(&file, "TEST.TXT", FA_CREATE_ALWAYS | FA_WRITE);
    if (res != FR_OK) {
        printf("f_open TEST.TXT: %s\n", fresult_str(res));
        return;
    }
    for (int i = 1; i <= 100; i++) {
        f_printf(&file, "Line %d: written by a Raspberry Pi Pico over USB host on PIO-USB\n", i);
    }
    res = f_close(&file);
    printf("wrote TEST.TXT: %s\n", fresult_str(res));

    // a binary file, for the throughput
    const UINT size = 256 * 1024;
    res = f_open(&file, "SPEED.BIN", FA_CREATE_ALWAYS | FA_WRITE);
    if (res != FR_OK) {
        printf("f_open SPEED.BIN: %s\n", fresult_str(res));
        return;
    }
    uint32_t t = time_us_32();
    for (UINT done = 0; done < size && res == FR_OK; done += sizeof(work)) {
        for (UINT i = 0; i < sizeof(work); i++) work[i] = (BYTE) (done / sizeof(work) + i * 31);
        UINT written;
        res = f_write(&file, work, sizeof(work), &written);
        if (written != sizeof(work)) res = FR_DENIED; // disk full
    }
    f_close(&file);
    uint32_t us = time_us_32() - t;
    printf("wrote SPEED.BIN (%u kB): %s, %lu kB/s\n", size / 1024, fresult_str(res),
           (unsigned long) (size * 1000ull / us));

    // read both back
    res = f_open(&file, "SPEED.BIN", FA_READ);
    unsigned errors = 0;
    t = time_us_32();
    for (UINT done = 0; done < size && res == FR_OK; done += sizeof(work)) {
        UINT read;
        res = f_read(&file, work, sizeof(work), &read);
        for (UINT i = 0; i < sizeof(work); i++) {
            if (work[i] != (BYTE) (done / sizeof(work) + i * 31)) errors++;
        }
    }
    f_close(&file);
    us = time_us_32() - t;
    printf("read SPEED.BIN: %s, %u wrong bytes, %lu kB/s\n", fresult_str(res), errors,
           (unsigned long) (size * 1000ull / us));

    unsigned lines = 0;
    res = f_open(&file, "TEST.TXT", FA_READ);
    while (res == FR_OK && f_gets((TCHAR*) work, sizeof(work), &file)) lines++;
    printf("read TEST.TXT: %s, %u lines, %lu bytes -> %s\n", fresult_str(res), lines, (unsigned long) f_size(&file),
           (res == FR_OK && lines == 100 && errors == 0) ? "OK" : "FAIL");
    f_close(&file);
}

static void show_test_file(void) {
    FRESULT res = f_open(&file, "TEST.TXT", FA_READ);
    if (res != FR_OK) {
        printf("f_open TEST.TXT: %s\n", fresult_str(res));
        return;
    }
    while (f_gets((TCHAR*) work, sizeof(work), &file)) printf("%s", (char*) work);
    f_close(&file);
}

void tuh_msc_mount_cb(uint8_t dev_addr) {
    uint16_t vid, pid;
    tuh_vid_pid_get(dev_addr, &vid, &pid);
    printf("drive connected: %04x:%04x, %lu MB\n", vid, pid,
           (unsigned long) ((uint64_t) tuh_msc_get_block_count(dev_addr, 0) * tuh_msc_get_block_size(dev_addr, 0) /
                            1000000));
    msc_disk_attach(dev_addr);
    mount_pending = true; // FatFs runs in the main loop, not in TinyUSB callbacks
}

void tuh_msc_umount_cb(uint8_t dev_addr) {
    (void) dev_addr;
    printf("drive disconnected\n");
    msc_disk_detach();
    unmount_pending = true;
}

int main(void) {
    set_sys_clock_khz(120000, true); // PIO-USB needs a multiple of 12 MHz
    // before stdio_init_all(), whose tusb_init() also starts the host port (CFG_TUSB_RHPORT1_MODE)
    pio_usb_configuration_t pio_cfg = PIO_USB_DEFAULT_CONFIG;
    pio_cfg.pin_dp = PIO_USB_DP_PIN;
    tuh_configure(1, TUH_CFGID_RPI_PIO_USB_CONFIGURATION, &pio_cfg);
    stdio_init_all();

    printf("USB mass storage host on PIO-USB with FatFs. Keys: i l w r F\n");
    while (true) {
        tuh_task();
        if (mount_pending) {
            mount_pending = false;
            mount_volume();
        }
        if (unmount_pending) {
            unmount_pending = false;
            f_mount(NULL, "", 0);
            mounted = false;
        }
        int c = getchar_timeout_us(0);
        if (c == PICO_ERROR_TIMEOUT) continue;
        if (!msc_disk_address()) {
            printf("no drive connected\n");
            continue;
        }
        switch (c) {
            case 'i': if (mounted) show_info(); else printf("no FAT volume\n"); break;
            case 'l': if (mounted) list_root(); else printf("no FAT volume\n"); break;
            case 'w': if (mounted) write_test(); else printf("no FAT volume\n"); break;
            case 'r': if (mounted) show_test_file(); else printf("no FAT volume\n"); break;
            case 'F': {
                printf("This erases the whole drive. Press y to continue.\n");
                int confirm;
                do {
                    tuh_task();
                    confirm = getchar_timeout_us(0);
                } while (confirm == PICO_ERROR_TIMEOUT);
                if (confirm == 'y') format_fat16(); else printf("not formatted\n");
                break;
            }
            default: printf("keys: i (info), l (list), w (write test), r (show TEST.TXT), F (format FAT16)\n"); break;
        }
    }
}
