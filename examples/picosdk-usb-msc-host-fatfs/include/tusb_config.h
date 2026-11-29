// TinyUSB configuration of the project. It replaces pico_stdio_usb's tusb_config.h (a tusb_config.h in include/ or
// src/ always comes first): the device part is the same as pico_stdio_usb's (one CDC interface for stdio), plus a
// USB host on PIO-USB (rhport 1) with the mass storage class driver.

#ifndef TUSB_CONFIG_H
#define TUSB_CONFIG_H

#include "pico/stdio_usb.h"

//--------------------------------------------------------------------+
// Device on the native USB port (rhport 0): USB stdio, as in pico_stdio_usb
//--------------------------------------------------------------------+
#define CFG_TUSB_RHPORT0_MODE    (OPT_MODE_DEVICE)
#define CFG_TUD_CDC              (1)
#define CFG_TUD_CDC_RX_BUFSIZE   (64)
#define CFG_TUD_CDC_TX_BUFSIZE   (64)
#define CFG_TUD_CDC_EP_BUFSIZE   (64)
// pico_stdio_usb's reset interface is a vendor interface with its own driver
#define CFG_TUD_VENDOR           (0)

//--------------------------------------------------------------------+
// Host on PIO-USB (rhport 1): mass storage
//--------------------------------------------------------------------+
#define CFG_TUH_ENABLED          (1)
#define CFG_TUH_RPI_PIO_USB      (1)
// pico_stdio_usb's tusb_init() in stdio_init_all() starts this port too: call tuh_configure() with the PIO-USB
// pins before stdio_init_all()
#define CFG_TUSB_RHPORT1_MODE    (OPT_MODE_HOST)
#define CFG_TUH_MSC              (1)
#define CFG_TUH_DEVICE_MAX       (1)
#define CFG_TUH_ENUMERATION_BUFSIZE (256)

#endif
