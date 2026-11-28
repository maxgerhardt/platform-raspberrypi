/*
 * Custom linker script, used with board_build.ldscript. It builds on the SDK's linker script fragments:
 * default_locations.ld first, then one of the memmap_*.incl, and changes the memory layout in between.
 *
 * Here: keep the last 16 kB of SRAM out of the program (e.g. for data shared with a bootloader).
 */
INCLUDE "default_locations.ld"

RAM_LENGTH = RAM_LENGTH_DEFAULT - 16k;
__reserved_ram_start = RAM_ORIGIN_DEFAULT + RAM_LENGTH;

INCLUDE "memmap_default.incl"
