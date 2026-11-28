/**
 * Binary types (board_build.picosdk.binary_type), and a custom linker script (board_build.ldscript).
 *
 * Prints where the code, constant data and variables were placed and checks that this matches the binary type:
 *
 *   default      code and constants in flash (XIP), variables in SRAM
 *   copy_to_ram  stored in flash, copied to SRAM at boot: everything in SRAM
 *   no_flash     loaded straight into SRAM (by picotool, UF2 or a debugger), nothing in flash
 *   blocked_ram  (RP2040) like default, but SRAM is used through the non-striped alias at 0x21000000
 *   xip_ram      (RP2350) like no_flash, but in the 16 kB XIP cache used as RAM
 */

#include <stdio.h>
#include <string.h>
#include "pico/stdlib.h"
#include "hardware/regs/addressmap.h"

#if PICO_XIP_RAM
// The XIP RAM (16 kB, minus 4 kB for the stacks) is too small for printf and stdio: show the result with the LED
#define printf(...) ((void)0)
#endif

#if PICO_XIP_RAM
#define BINARY_TYPE "xip_ram"
#elif PICO_NO_FLASH
#define BINARY_TYPE "no_flash"
#elif PICO_COPY_TO_RAM
#define BINARY_TYPE "copy_to_ram"
#elif PICO_USE_BLOCKED_RAM
#define BINARY_TYPE "blocked_ram"
#else
#define BINARY_TYPE "default"
#endif

static const uint32_t constant_table[4] = {1, 2, 3, 4};
static uint32_t variable = 42;

// defined by the custom linker script in linker/, if that one is used
extern char __reserved_ram_start __attribute__((weak));
extern char __HeapLimit;

static const char *region(const void *p) {
    uintptr_t a = (uintptr_t)p;
#ifdef XIP_SRAM_BASE
    if (a >= XIP_SRAM_BASE && a < XIP_SRAM_END) return "XIP RAM";
#endif
    if (a >= XIP_BASE && a < XIP_BASE + 0x04000000) return "flash";
#if PICO_RP2040
    if (a >= SRAM_BASE + 0x01000000 && a < SRAM_END + 0x01000000) return "SRAM (non-striped)";
#endif
    if (a >= SRAM_BASE && a < SRAM_END) return "SRAM";
    return "?";
}

static bool check(const char *what, const void *p, const char *expected) {
    const char *r = region(p);
    bool ok = r == expected || (r && expected && strcmp(r, expected) == 0);
    printf("  %-10s %p  %-18s %s\n", what, p, r, ok ? "OK" : "WRONG");
    return ok;
}

// LED (if the board has one on a GPIO): one short blink = test passed, fast blinking = test failed
static void show_result(bool ok) {
#ifdef PICO_DEFAULT_LED_PIN
    for (int i = 0; i < (ok ? 1 : 25); i++) {
        gpio_put(PICO_DEFAULT_LED_PIN, 1);
        sleep_ms(100);
        gpio_put(PICO_DEFAULT_LED_PIN, 0);
        sleep_ms(100);
    }
#endif
    sleep_ms(ok ? 4800 : 0);
}

int main() {
    stdio_init_all();
#ifdef PICO_DEFAULT_LED_PIN
    gpio_init(PICO_DEFAULT_LED_PIN);
    gpio_set_dir(PICO_DEFAULT_LED_PIN, GPIO_OUT);
#endif

    const char *code, *data, *vars;
#if PICO_XIP_RAM
    code = data = vars = "XIP RAM";
#elif PICO_NO_FLASH || PICO_COPY_TO_RAM
    code = data = vars = "SRAM";
#elif PICO_USE_BLOCKED_RAM
    code = data = "flash";
    vars = "SRAM (non-striped)";
#else
    code = data = "flash";
    vars = "SRAM";
#endif

    while (true) {
        printf("\nBinary type: %s\n", BINARY_TYPE);
        bool ok = true;
        ok &= check("code", (const void *)main, code);
        ok &= check("constants", constant_table, data);
        ok &= check("variables", &variable, vars);
        if (&__reserved_ram_start) {
            // custom linker script: the heap must end before the reserved RAM
            bool res_ok = &__HeapLimit <= &__reserved_ram_start;
            printf("  custom linker script: heap ends at %p, reserved RAM from %p %s\n",
                   (void *)&__HeapLimit, (void *)&__reserved_ram_start, res_ok ? "OK" : "WRONG");
            ok &= res_ok;
        }
        printf("%s\n", ok ? "binary type test passed" : "binary type test FAILED");
        show_result(ok);
    }
}
