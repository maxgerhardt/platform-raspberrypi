/**
 * Copyright (c) 2023 Raspberry Pi (Trading) Ltd.
 *
 * SPDX-License-Identifier: BSD-3-Clause
 *
 * main() of pico-examples bluetooth/btstack_examples (without the WiFi, iperf and I2S audio parts), for the
 * BTstack examples spp_streamer.c (src/server) and spp_streamer_client.c (src/client) from pico-sdk/lib/btstack.
 */

#include "pico/stdlib.h"
#include "pico/cyw43_arch.h"
#include "btstack.h"

int btstack_main(int argc, const char * argv[]);

void hal_led_toggle(void){
    static int led_state;
    led_state = 1 - led_state;
    cyw43_arch_gpio_put(CYW43_WL_GPIO_LED_PIN, led_state);
}

int main() {
    stdio_init_all();

    // initialize CYW43 driver architecture (will enable BT if/because CYW43_ENABLE_BLUETOOTH == 1)
    if (cyw43_arch_init()) {
        panic("failed to cyw43");
    }

    // Setup the example
    btstack_main(0, NULL);

    btstack_run_loop_execute(); // run until btstack_run_loop_trigger_exit is called

    cyw43_arch_deinit();
    return 0;
}
