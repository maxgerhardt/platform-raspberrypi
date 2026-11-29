# `framework = picosdk` options

The Pico SDK builder (`builder/frameworks/picosdk.py`) builds the SDK libraries that a CMake build links by
default, plus the optional ones below. Options are set in `platformio.ini`, either as `-D` defines in
`build_flags` or as `board_build.*` / `board_upload.*` options. The defines are only read by the builder; they
don't need to appear in your code.

The [examples](../examples) named in the tables show the options in use.

```ini
[env:pico2w]
platform = raspberrypi
framework = picosdk
board = rpipico2w
board_build.picosdk.freertos = yes
build_flags =
    -D PIO_USE_MBEDTLS
    -D PIO_STDIO_USB_CONNECT_WAIT_TIMEOUT_MS=3000
```

## Optional libraries

| Option | Effect | Example |
|---|---|---|
| `-D PIO_USE_MBEDTLS` | Builds mbedTLS and lwIP's TLS layer (`pico_mbedtls`, `pico_lwip_mbedtls`). Configure it with `mbedtls_config.h` in `include/`. | `picosdk-wifi-https` |
| `-D PIO_USE_BTSTACK_BLE` | Builds BTstack with BLE for the CYW43 chip (`pico_btstack_ble`, `pico_btstack_cyw43`). `.gatt` files in `src/` are compiled to `<name>.h` automatically. Configure it with `btstack_config.h` in `include/`. | `picosdk-ble-temp-sensor` |
| `-D PIO_USE_BTSTACK_CLASSIC` | Builds BTstack with Bluetooth Classic (`pico_btstack_classic`: RFCOMM/SPP, SDP, A2DP, AVRCP, HFP, HSP, HID, PAN, GOEP/OBEX, PBAP) and the SBC codec (`pico_btstack_sbc_encoder` / `_decoder`, only linked if used). Can be combined with `PIO_USE_BTSTACK_BLE` for dual mode. Configure it with `btstack_config.h` in `include/`. | `picosdk-bt-classic-spp-streamer` |
| `-D PIO_USE_BTSTACK_BNEP_LWIP` | IP over Bluetooth Classic: BNEP with lwIP (`pico_btstack_bnep_lwip`, includes Classic), e.g. for PAN. Builds lwIP also without WiFi (`-D CYW43_LWIP=0`), with `NO_SYS=1` or, with FreeRTOS, like `pico_btstack_bnep_lwip_sys_freertos`. Also builds BTstack's DHCP server (`3rd-party/lwip/dhcp-server`, only linked if used). | `picosdk-bt-pan-http-server` |
| `board_build.picosdk.freertos = yes` | Builds FreeRTOS SMP with the port for the chip (RP2040, RP2350 Arm, RP2350 RISC-V) and `pico_async_context_freertos`. Needs `FreeRTOSConfig.h` in `include/`. The kernel package `framework-picosdk-freertos` is only downloaded when this is set. | `picosdk-freertos-hello` |
| `board_build.picosdk.freertos_heap = 4` | FreeRTOS heap: `1` to `5` (`heap_<N>.c`, default `4`), or `static` for no heap and static allocation only (`FreeRTOS-Kernel-Static`). | `picosdk-freertos-hello` |
| `-D PIO_USE_TINYUSB_DEVICE` | The program's own USB device with TinyUSB (`tinyusb_device`), configured by its `tusb_config.h` (in `include/` or `src/`), with its own descriptors. Also builds TinyUSB's board support (`bsp/board_api.h`, `tinyusb_board`). Without a `PIO_STDIO_*` option, stdio defaults to UART; with `-D PIO_STDIO_USB` it uses the first CDC interface of the program's configuration. Add `-D PICO_ENABLE_USB_RESET_VIA_BAUD_RATE=1` so that `pio run -t upload` can reboot the board into BOOTSEL. | `picosdk-usb-device-multi-cdc` |
| `-D PIO_USE_TINYUSB_HOST` | USB host with TinyUSB (`tinyusb_host`, CDC, HID, MSC and vendor class drivers), configured by the program's `tusb_config.h`. stdio defaults to UART; USB stdio isn't possible, since the native port is the host. | `picosdk-usb-host-cdc-msc-hid` |
| `-D PIO_USE_TINYUSB_HOST -D CFG_TUH_RPI_PIO_USB=1` | The host on PIO-USB (`tinyusb_pico_pio_usb`) instead of the native port, which stays a device: combine with `-D PIO_USE_TINYUSB_DEVICE` for the program's own device, or with `-D PIO_STDIO_USB` for USB stdio. Needs the [Pico-PIO-USB](https://github.com/sekigon-gonnoc/Pico-PIO-USB) library, e.g. `lib_deps = https://github.com/sekigon-gonnoc/Pico-PIO-USB.git#0.6.1` with `lib_ignore = Adafruit TinyUSB Library`, `lib_compat_mode = off` and `lib_ldf_mode = off` (its manifest is for Arduino), or `board_build.picosdk.pio_usb_path` (like `PICO_PIO_USB_PATH` in CMake). A project that only uses USB stdio can also run a host on PIO-USB through its own `tusb_config.h` (with `CFG_TUH_ENABLED` and `CFG_TUH_RPI_PIO_USB`): a `tusb_config.h` in `include/` or `src/` always replaces `pico_stdio_usb`'s. Then `stdio_init_all()` also starts the host port (its `tusb_init()` covers all ports of the config), so call `tuh_configure()` with the PIO-USB pins before it. | `picosdk-usb-dual-pio-usb-host`, `picosdk-usb-dual-hid-keyboard`, `picosdk-usb-msc-host-fatfs` |
| `-D PIO_USE_HARDWARE_EXCEPTION` | RISC-V only: builds `hardware_exception`, which replaces the startup code's exception handler with its own table. It is always built on Arm. | |

The lwIP apps (MQTT, HTTP server and client, SNTP, mDNS, NetBIOS, TFTP, SMTP, iperf) are always available on
CYW43 boards; the ones the program uses get linked. Each is configured in `lwipopts.h` as usual.
`pico_lwip_snmp` is not included.

## WiFi (CYW43 boards)

A `lwipopts.h` in `include/` is used for the SDK's and lwIP's sources too, not only for your own code.

| Option | Effect | Example |
|---|---|---|
| *(default)* | `pico_cyw43_arch_lwip_threadsafe_background`: lwIP runs in the background from interrupts (`NO_SYS=1`). | `picosdk-wifi-scan` |
| `-D CYW43_LWIP=0` | `pico_cyw43_arch_none`: WiFi chip driver without lwIP, e.g. for Bluetooth only or just the LED. | `picosdk-ble-temp-sensor` |
| `-D PICO_CYW43_ARCH_POLL=1` | `pico_cyw43_arch_(lwip_)poll`: nothing runs in the background, the program calls `cyw43_arch_poll()`. | |
| `-D PICO_CYW43_ARCH_FREERTOS=1` | `pico_cyw43_arch_(lwip_)sys_freertos`: driver and lwIP run in a FreeRTOS task. Needs `board_build.picosdk.freertos = yes`, plus `NO_SYS=0` (and `LWIP_SOCKET=1` for the socket API). | `picosdk-freertos-wifi-httpd` |
| `board_build.picosdk.httpd_content = <folder>` | Compiles the files in `<folder>` (relative to the project) into `pico_fsdata.inc` for lwIP's httpd, like `pico_set_lwip_httpd_content()`. Use it with `#define HTTPD_FSDATA_FILE "pico_fsdata.inc"` in `lwipopts.h`. | `picosdk-wifi-httpd` |

## stdio

| Option | Effect |
|---|---|
| `-D PIO_STDIO_USB` | stdio over USB CDC (`pico_stdio_usb`). This is the default if none of the `PIO_STDIO_*` drivers is given (UART if the program uses TinyUSB itself). |
| `-D PIO_STDIO_UART` | stdio over UART (`pico_stdio_uart`). |
| `-D PIO_STDIO_SEMIHOSTING` | stdio over the debugger's semihosting (`pico_stdio_semihosting`). |
| `-D PIO_STDIO_RTT` | stdio over SEGGER RTT (`pico_stdio_rtt`). |
| `-D PIO_STDIO_NONE` | No stdio driver. |
| `-D PIO_STDIO_USB_CONNECT_WAIT_TIMEOUT_MS=<ms>` | With USB stdio, `stdio_init_all()` waits up to `<ms>` for a serial monitor to connect (default 0: no wait). Useful when the program prints right at startup. |

Several drivers can be combined, e.g. `-D PIO_STDIO_USB -D PIO_STDIO_UART`.

## Runtime libraries

These pick the implementation of the libraries `pico_runtime` links in CMake. The default, `pico`, is the
SDK's optimized implementation, using the bootrom, hardware divider or coprocessors depending on the chip.

| Option | Values |
|---|---|
| `-D PIO_DEFAULT_FLOAT_IMPL=<impl>` | `pico` (default), `compiler`, `none` (RP2040 and RISC-V only) |
| `-D PIO_DEFAULT_DOUBLE_IMPL=<impl>` | `pico` (default; same as `compiler` on RISC-V), `compiler`, `none` |
| `-D PIO_DEFAULT_DIVIDER_IMPL=<impl>` | `pico` (default), `compiler`, `hardware` (RP2040 only) |
| `-D PIO_DEFAULT_INT64_OPS_IMPL=<impl>` | `pico` (default), `compiler` |
| `-D PIO_DEFAULT_BIT_OPS_IMPL=<impl>` | `pico` (default), `compiler` |
| `-D PIO_DEFAULT_MEM_OPS_IMPL=<impl>` | `pico` (default), `compiler` |
| `-D PIO_DEFAULT_PRINTF_IMPL=<impl>` | `pico` (default: the SDK's `printf`, with `%f`), `compiler` (the C library's, newlib-nano without `%f`), `none` (no `printf` code; calling it panics) |

`compiler` uses libgcc / the C library, and `none` makes any use of the functions a link error.

## Multicore and memory

| Option | Effect |
|---|---|
| `-D PIO_NO_MULTICORE` | Don't define `LIB_PICO_MULTICORE`; SDK code such as `flash_safe_execute()` then assumes only one core runs. |
| `-D PIO_NO_PICO_MALLOC` | Don't wrap `malloc`/`calloc`/`realloc`/`free` with `pico_malloc`. They are then not safe to use from both cores. |
| `-D PICO_PSRAM_SIZE_BYTES=<bytes>` | Size of the PSRAM linker region (for `__in_psram` / `__uninitialized_psram`), like `pico_override_psram_size()`. |
| `board_upload.psram_length = <bytes>` | The same, as a board option. By default the board's value is used (e.g. 8 MB on the Pimoroni Pico Plus 2 (W)), but only if the SDK board header defines `PICO_PSRAM_CS_PIN` or PSRAM auto-detection; otherwise the region is 0 bytes. See `picosdk-psram`. |

## Memory layout (binary type)

| Option | Effect |
|---|---|
| `board_build.picosdk.binary_type = <type>` | Selects the SDK linker script `memmap_<type>.ld`, like `pico_set_binary_type()`. See `picosdk-binary-type`. |
| `board_build.ldscript = <file>.ld` | Use your own linker script (relative to the project), like `pico_set_linker_script()`. To build on the SDK's fragments, start it with `INCLUDE "default_locations.ld"`, change e.g. `RAM_LENGTH`, then `INCLUDE "memmap_default.incl"` (or another `memmap_*.incl`). |

| Type | Chip | |
|---|---|---|
| `default` | both | Runs from flash (XIP). |
| `copy_to_ram` | both | Stored in flash, copied to SRAM at boot and run from there. |
| `no_flash` | both | SRAM only: loaded by picotool, UF2 or a debugger; nothing is written to flash and it's gone after a reset. No boot2. |
| `blocked_ram` | RP2040 | Like `default`, with SRAM used through the non-striped alias at `0x21000000`. |
| `xip_ram` | RP2350 | Like `no_flash`, but in the 16 kB XIP cache used as RAM (12 kB after the stacks): only for very small programs, e.g. with `-D PIO_STDIO_NONE -D PIO_DEFAULT_PRINTF_IMPL=none -D PICO_HEAP_SIZE=0x200`. |

The builder sets `PICO_NO_FLASH`, `PICO_COPY_TO_RAM`, `PICO_USE_BLOCKED_RAM` and `PICO_XIP_RAM` to match, always to
0 or 1 like CMake (so test them with `#if`, not `#ifdef`); the CMake-style `-D PICO_NO_FLASH=1`, `-D PICO_COPY_TO_RAM=1` and `-D PICO_USE_BLOCKED_RAM=1` select the type too.
`no_flash` and `xip_ram` binaries are uploaded with `upload_protocol = picotool` (default) or `mbed` (UF2 copy); the
debug probe protocols reset the chip after loading and can't start them, use `pio debug` instead.
With `no_flash` on RP2040 the SDK doesn't read the flash's unique ID, so the USB serial number is `EEEEEEEEEEEEEEEE`.
For `copy_to_ram` and `no_flash`, the size report counts every section at an SRAM address as RAM, so data that the
program keeps in flash (e.g. `.flashdata` sections) isn't counted. The `picosdk-wifi-scan` example has a `copy_to_ram`
environment that keeps the CYW43 firmware in flash this way.

## picotool post-processing (RP2350)

Like the picotool functions of the SDK's CMake build, run on the ELF after linking (and so in the `.bin` and
`.uf2` too). See `picosdk-partition-table-signing`.

| Option | Effect |
|---|---|
| `board_build.picosdk.partition_table = <file>.json` | Embed a partition table in the binary (`pico_embed_pt_in_binary()`). |
| `board_build.picosdk.hash = yes` | Add a SHA-256 hash, which the bootrom checks before starting the image (`pico_hash_binary()`). |
| `board_build.picosdk.sign_key = <file>.pem` | Sign the image with a secp256k1 key (`pico_sign_binary()`). The key's hash for the OTP is written to `.pio/build/<env>/firmware.otp.json`. A signed binary also runs without secure boot; nothing is written to the chip's OTP. The SDK's example key is refused, unless `board_build.picosdk.allow_example_keys = yes`. |
| `board_build.picosdk.otp_file = <file>.json` | Where to write the OTP JSON (`pico_set_otp_key_output_file()`). |
| `board_build.picosdk.version = <major>.<minor>` | The binary's version in its image definition (`pico_set_binary_version()`). |
| `board_build.picosdk.rollback = <version> [<rows>]` | Rollback version (and OTP rows) in the seal; needs `sign_key`. |
| `board_build.picosdk.clear_sram = yes` | The bootrom clears the SRAM before loading (`pico_load_map_clear_sram()`). |
| `board_build.picosdk.load_map = yes` | Add a load map (`pico_ensure_load_map()`). |
| `board_build.picosdk.uf2_family = <family>` | UF2 family, e.g. `rp2350-arm-ns` or `data` (`pico_set_uf2_family()`). |
| `board_build.picosdk.uf2_package_addr = <address>` | Write the UF2 for another flash address, e.g. a partition (`pico_package_uf2_output()`). |

RP2350 UF2 files get the absolute block of the RP2350-E10 workaround, like in CMake, unless the board header or
`-D PICO_RP2350_A2_SUPPORTED=0` turns off A2 support. Encrypted binaries (`pico_encrypt_binary()`) aren't
supported: the picotool package (2.0.0) doesn't have the options SDK 2.3 uses for them.

## C++

Like in a CMake build of the SDK, C++ is compiled without exceptions and RTTI by default. The same names as the
CMake variables turn them on (see `picosdk-cpp-exceptions-rtti`):

| Option | Effect |
|---|---|
| `-D PICO_CXX_ENABLE_EXCEPTIONS=1` | `try` / `throw` / `catch`. Links the full newlib and libstdc++ instead of newlib-nano (whose libstdc++ has no exception support). Arm only: on RISC-V a `throw` hangs, with CMake builds of the SDK too. |
| `-D PICO_CXX_ENABLE_RTTI=1` | `dynamic_cast` and `typeid`. |
| `-D PICO_CXX_ENABLE_CXA_ATEXIT=1` | Register static destructors with `__cxa_atexit` (by default they're compiled out with `-fno-use-cxa-atexit`, as they'd never run). |

The Arm toolchain for `framework = picosdk` is GCC 14.2 (Arm GNU Toolchain 14.2.Rel1, as in the SDK's VS Code
extension), RISC-V uses GCC 15.1. Another version can be selected with e.g.
`platform_packages = toolchain-gccarmnoneeabi@~1.120301.0`.

## Board

| Option | Effect |
|---|---|
| `board_build.picosdk.board_header = <file>.h` | SDK board header from `src/boards/include/boards` (pin definitions, flash, PSRAM, WiFi chip). By default there is a mapping per board, then a header with the same name as the board or its variant, then `pico.h` / `pico2.h`. |
| `board_build.mcu = rp2350-riscv` | Build for the RP2350's RISC-V cores instead of Arm. |

## Program information (`picotool info`)

The binary info that `picotool info` shows, like in CMake: the program name is the project folder's name (CMake's
target name, `PICO_TARGET_NAME`), and also `pico_board`, `boot2_name` and the build type (`Release`, or `Debug` with
`build_type = debug`).

| Option | Effect |
|---|---|
| `board_build.picosdk.program_name = <text>` | Program name instead of the folder name (`pico_set_program_name()`). |
| `board_build.picosdk.program_version = <text>` | Version string (`pico_set_program_version()`). |
| `board_build.picosdk.program_description = <text>` | Description (`pico_set_program_description()`). |
| `board_build.picosdk.program_url = <text>` | Web site (`pico_set_program_url()`). |

The texts can contain spaces and quotes (write `%` as `%%` in `platformio.ini`). They go into a generated C file
rather than onto the command line. `-D PICO_PROGRAM_NAME=\"...\"` and the other `PICO_PROGRAM_*` defines in
`build_flags` still work and take precedence.

## Build details

| Option | Effect |
|---|---|
| `-D PIO_NO_BINARY_INFO` | Don't embed binary info (`PICO_BINARY_INFO_ENABLED`), which `picotool info` reads. |
| `-D PIO_USE_DEFAULT_PAGE_SIZE` | Don't link with `-z max-page-size=4096`. |
| `board_build.generate_disassembly = yes` | Also write a disassembly listing of the firmware. |

Other SDK `PICO_*` / `LIB_*` defines in `build_flags` are passed to the SDK as usual. The builder doesn't
override `LIB_*` values you set yourself.
