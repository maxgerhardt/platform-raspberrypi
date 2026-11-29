# FatFs

[FatFs](http://elm-chan.org/fsw/ff/) R0.16 by ChaN (`ff16.zip`), with the two official patches for R0.16:

- `ff16p1.diff` (patch 1): minimum volume size 64 sectors, minimum FAT12 cluster count
- `ff16p2.diff` (patch 2): checks of the exFAT cluster count, the FAT size and the exFAT volume label length
  (CVE-2026-6682, CVE-2026-6683, CVE-2026-6687)

The source files are unchanged apart from the patches and LF line endings. `diskio.c` and `ffconf.h` of the
distribution aren't used: the project's disk I/O is `src/diskio_tinyusb.c` and its configuration `include/ffconf.h`.
See `LICENSE.txt` for the license (BSD-style, 1 clause).
