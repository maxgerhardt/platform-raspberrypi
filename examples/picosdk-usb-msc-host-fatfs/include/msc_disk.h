#ifndef MSC_DISK_H
#define MSC_DISK_H

#include <stdint.h>

// the USB mass storage device that FatFs uses as drive 0 (src/diskio_tinyusb.c)
void msc_disk_attach(uint8_t dev_addr);
void msc_disk_detach(void);
// its TinyUSB device address, 0 if none is connected
uint8_t msc_disk_address(void);

#endif
