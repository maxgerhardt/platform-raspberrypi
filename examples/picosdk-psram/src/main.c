/**
 * PSRAM example for RP2350 boards with PSRAM (e.g. Pimoroni Pico Plus 2 / 2 W).
 *
 * - __in_psram(): initialised data, copied from flash into PSRAM at startup
 * - __uninitialized_psram(): uninitialised data (e.g. big buffers)
 * - hardware/psram.h: is PSRAM available, and how big is it
 *
 * The PSRAM is set up at startup by hardware_psram (runtime_init_setup_psram()), using the chip select pin and
 * size from the board header. The size of the linker's PSRAM region comes from the board too (see platformio.ini).
 */

#include <stdio.h>
#include "pico/stdlib.h"
#include "hardware/psram.h"

#ifndef PICO_PSRAM_SIZE_BYTES
#error "This example needs a board with PSRAM (PICO_PSRAM_SIZE_BYTES), see platformio.ini"
#endif

// initialised data in PSRAM
static uint32_t __in_psram("example") table[4] = {0xdeadbeef, 0x12345678, 42, 0xa5a5a5a5};

// a buffer that fills the rest of the PSRAM region (minus a little for the table above)
#define BUFFER_WORDS ((PICO_PSRAM_SIZE_BYTES - 64) / sizeof(uint32_t))
static uint32_t __uninitialized_psram("example") buffer[BUFFER_WORDS];

// linker symbols around everything placed in PSRAM
extern uint32_t __psram_start__, __psram_end__;

static inline uint32_t pattern(size_t i, uint32_t seed) {
    return (uint32_t)(i * 2654435761u) ^ seed;
}

static bool run_test(uint32_t seed) {
    bool table_ok = table[0] == 0xdeadbeef && table[1] == 0x12345678 && table[2] == 42 && table[3] == 0xa5a5a5a5;
    printf("initialised table at %p: %08lx %08lx %lu %08lx -> %s\n", (void *)table,
           (unsigned long)table[0], (unsigned long)table[1], (unsigned long)table[2], (unsigned long)table[3],
           table_ok ? "OK" : "WRONG");

    absolute_time_t start = get_absolute_time();
    for (size_t i = 0; i < BUFFER_WORDS; i++) {
        buffer[i] = pattern(i, seed);
    }
    int64_t write_us = absolute_time_diff_us(start, get_absolute_time());

    start = get_absolute_time();
    size_t errors = 0;
    for (size_t i = 0; i < BUFFER_WORDS; i++) {
        if (buffer[i] != pattern(i, seed)) errors++;
    }
    int64_t read_us = absolute_time_diff_us(start, get_absolute_time());

    printf("buffer %p..%p (%u bytes): %u errors, write %.1f MB/s, read %.1f MB/s\n",
           (void *)buffer, (void *)(buffer + BUFFER_WORDS), (unsigned)sizeof(buffer), (unsigned)errors,
           sizeof(buffer) / (double)write_us, sizeof(buffer) / (double)read_us);
    return table_ok && errors == 0;
}

int main() {
    stdio_init_all();

    printf("\nPSRAM example\n");
    printf("PSRAM available: %s, size %u bytes (linker region %u bytes, %u bytes used)\n",
           psram_is_available() ? "yes" : "no", (unsigned)psram_get_size(), (unsigned)PICO_PSRAM_SIZE_BYTES,
           (unsigned)((uintptr_t)&__psram_end__ - (uintptr_t)&__psram_start__));
    if (!psram_is_available() || psram_get_size() < PICO_PSRAM_SIZE_BYTES) {
        // accessing PSRAM that isn't there causes a bus fault
        printf("Not enough PSRAM on this board for the linker region, not testing it.\n");
        while (true) sleep_ms(1000);
    }

    uint32_t seed = 0x5a5a1234;
    while (true) {
        printf("%s\n", run_test(seed) ? "PSRAM test passed" : "PSRAM test FAILED");
        seed = seed * 1664525u + 1013904223u; // different pattern each round
        sleep_ms(10000);
    }
}
