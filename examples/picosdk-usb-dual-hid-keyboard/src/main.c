/*
 * The MIT License (MIT)
 *
 * Copyright (c) 2019 Ha Thach (tinyusb.org)
 *
 * Permission is hereby granted, free of charge, to any person obtaining a copy
 * of this software and associated documentation files (the "Software"), to deal
 * in the Software without restriction, including without limitation the rights
 * to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
 * copies of the Software, and to permit persons to whom the Software is
 * furnished to do so, subject to the following conditions:
 *
 * The above copyright notice and this permission notice shall be included in
 * all copies or substantial portions of the Software.
 *
 * THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
 * IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
 * FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
 * AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
 * LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
 * OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN
 * THE SOFTWARE.
 *
 */

// Based on TinyUSB examples/dual/host_hid_to_device_cdc: USB device (CDC) on the native USB port and USB host on
// PIO-USB at the same time. A keyboard on the host port is read in boot protocol: every pressed and released key is
// printed on the CDC port, and Num Lock, Caps Lock and Scroll Lock toggle their state, which is sent back to the
// keyboard (HID output report) so that its LEDs show it. Num Lock is switched on when a keyboard is connected.

#include <stdarg.h>
#include <stdio.h>
#include <string.h>

#include "bsp/board_api.h"
#include "tusb.h"

static uint8_t const keycode2ascii[128][2] = {HID_KEYCODE_TO_ASCII};

// Num Lock, Caps Lock and Scroll Lock state (KEYBOARD_LED_* bits), sent to every keyboard
static uint8_t lock_leds = 0;
// output report buffer: must stay valid until the control transfer is done
static uint8_t leds_report;
// mounted boot keyboards (dev_addr, HID instance), and which of them still need the current LED state
static struct {
  uint8_t dev_addr;
  uint8_t instance;
  bool leds_pending;
} keyboards[CFG_TUH_HID];

static void led_blinking_task(void);
static void keyboard_leds_task(void);

// print on the CDC port (the native USB port)
static void cdc_printf(const char* format, ...) {
  char buf[128];
  va_list args;
  va_start(args, format);
  int count = vsnprintf(buf, sizeof(buf), format, args);
  va_end(args);
  if (count > 0) {
    tud_cdc_write(buf, (uint32_t) (count < (int) sizeof(buf) ? count : (int) sizeof(buf) - 1));
    tud_cdc_write_flush();
  }
}

/*------------- MAIN -------------*/
int main(void) {
  board_init();

  // init device and host stack on configured roothub port
  tusb_rhport_init_t dev_init = {
    .role = TUSB_ROLE_DEVICE,
    .speed = TUSB_SPEED_AUTO
  };
  tusb_init(BOARD_TUD_RHPORT, &dev_init);

  tusb_rhport_init_t host_init = {
    .role = TUSB_ROLE_HOST,
    .speed = TUSB_SPEED_AUTO
  };
  tusb_init(BOARD_TUH_RHPORT, &host_init);

  if (board_init_after_tusb) {
    board_init_after_tusb();
  }

  while (1) {
    tud_task(); // tinyusb device task
    tuh_task(); // tinyusb host task
    keyboard_leds_task();
    led_blinking_task();
  }

  return 0;
}

//--------------------------------------------------------------------+
// Device CDC
//--------------------------------------------------------------------+

enum {
  BLINK_NOT_MOUNTED = 250,
  BLINK_MOUNTED = 1000,
  BLINK_SUSPENDED = 2500,
};

static uint32_t blink_interval_ms = BLINK_NOT_MOUNTED;

void tud_mount_cb(void) {
  blink_interval_ms = BLINK_MOUNTED;
}

void tud_umount_cb(void) {
  blink_interval_ms = BLINK_NOT_MOUNTED;
}

void tud_suspend_cb(bool remote_wakeup_en) {
  (void) remote_wakeup_en;
  blink_interval_ms = BLINK_SUSPENDED;
}

void tud_resume_cb(void) {
  blink_interval_ms = tud_mounted() ? BLINK_MOUNTED : BLINK_NOT_MOUNTED;
}

// text sent to the CDC port is ignored
void tud_cdc_rx_cb(uint8_t itf) {
  (void) itf;
  char buf[64];
  (void) tud_cdc_read(buf, sizeof(buf));
}

// a terminal opened the CDC port: say hello and show the lock state
void tud_cdc_line_state_cb(uint8_t itf, bool dtr, bool rts) {
  (void) itf;
  (void) rts;
  if (dtr) {
    cdc_printf("USB host HID keyboard on PIO-USB <-> device CDC. Locks: Num %s, Caps %s, Scroll %s\r\n",
               (lock_leds & KEYBOARD_LED_NUMLOCK) ? "on" : "off", (lock_leds & KEYBOARD_LED_CAPSLOCK) ? "on" : "off",
               (lock_leds & KEYBOARD_LED_SCROLLLOCK) ? "on" : "off");
  }
}

//--------------------------------------------------------------------+
// Host HID keyboard
//--------------------------------------------------------------------+

// name of a key without a printable character, or NULL
static const char* key_name(uint8_t keycode) {
  static const char* const f_keys[] = {"F1", "F2", "F3", "F4", "F5", "F6", "F7", "F8", "F9", "F10", "F11", "F12"};
  static const char* const nav_keys[] = {"PrintScreen", "ScrollLock", "Pause", "Insert", "Home", "PageUp",
                                         "Delete", "End", "PageDown", "Right", "Left", "Down", "Up", "NumLock"};
  if (keycode >= HID_KEY_F1 && keycode <= HID_KEY_F12) return f_keys[keycode - HID_KEY_F1];
  if (keycode >= HID_KEY_PRINT_SCREEN && keycode <= HID_KEY_NUM_LOCK) return nav_keys[keycode - HID_KEY_PRINT_SCREEN];
  switch (keycode) {
    case HID_KEY_ENTER: return "Enter";
    case HID_KEY_ESCAPE: return "Escape";
    case HID_KEY_BACKSPACE: return "Backspace";
    case HID_KEY_TAB: return "Tab";
    case HID_KEY_SPACE: return "Space";
    case HID_KEY_CAPS_LOCK: return "CapsLock";
    case HID_KEY_KEYPAD_ENTER: return "Keypad Enter";
    case HID_KEY_APPLICATION: return "Menu";
    default: return NULL;
  }
}

static void print_key(const char* action, uint8_t keycode, uint8_t modifier) {
  bool const is_shift = modifier & (KEYBOARD_MODIFIER_LEFTSHIFT | KEYBOARD_MODIFIER_RIGHTSHIFT);
  bool const is_keypad = keycode >= HID_KEY_KEYPAD_DIVIDE && keycode <= HID_KEY_KEYPAD_DECIMAL;
  const char* name = key_name(keycode);
  uint8_t ch = keycode < 128 ? keycode2ascii[keycode][is_shift ? 1 : 0] : 0;
  if (name) {
    cdc_printf("%s %s (0x%02x)\r\n", action, name, keycode);
  } else if (ch >= ' ' && ch < 0x7f) {
    // Caps Lock only changes letters
    if ((lock_leds & KEYBOARD_LED_CAPSLOCK) && ch >= 'a' && ch <= 'z') ch -= 'a' - 'A';
    else if ((lock_leds & KEYBOARD_LED_CAPSLOCK) && ch >= 'A' && ch <= 'Z') ch += 'a' - 'A';
    cdc_printf("%s %s'%c' (0x%02x)\r\n", action, is_keypad ? "keypad " : "", ch, keycode);
  } else {
    cdc_printf("%s key 0x%02x\r\n", action, keycode);
  }
}

static void print_modifiers(uint8_t changed, uint8_t modifier) {
  static const char* const names[] = {"LeftCtrl", "LeftShift", "LeftAlt", "LeftGUI",
                                      "RightCtrl", "RightShift", "RightAlt", "RightGUI"};
  for (uint8_t bit = 0; bit < 8; bit++) {
    if (changed & (1u << bit)) {
      cdc_printf("%s %s\r\n", (modifier & (1u << bit)) ? "pressed " : "released", names[bit]);
    }
  }
}

static bool key_in_report(hid_keyboard_report_t const* report, uint8_t keycode) {
  for (uint8_t i = 0; i < 6; i++) {
    if (report->keycode[i] == keycode) return true;
  }
  return false;
}

static void toggle_lock(uint8_t led) {
  lock_leds ^= led;
  for (uint8_t i = 0; i < CFG_TUH_HID; i++) {
    if (keyboards[i].dev_addr) keyboards[i].leds_pending = true;
  }
}

static void process_kbd_report(hid_keyboard_report_t const* report) {
  static hid_keyboard_report_t prev_report = {0, 0, {0}};

  print_modifiers(report->modifier ^ prev_report.modifier, report->modifier);
  for (uint8_t i = 0; i < 6; i++) {
    uint8_t keycode = report->keycode[i];
    // 0x01 (ErrorRollOver): too many keys pressed at the same time
    if (keycode > HID_KEY_NONE && keycode != 0x01 && !key_in_report(&prev_report, keycode)) {
      switch (keycode) {
        case HID_KEY_NUM_LOCK: toggle_lock(KEYBOARD_LED_NUMLOCK); break;
        case HID_KEY_CAPS_LOCK: toggle_lock(KEYBOARD_LED_CAPSLOCK); break;
        case HID_KEY_SCROLL_LOCK: toggle_lock(KEYBOARD_LED_SCROLLLOCK); break;
        default: break;
      }
      print_key("pressed ", keycode, report->modifier);
    }
    keycode = prev_report.keycode[i];
    if (keycode > HID_KEY_NONE && keycode != 0x01 && !key_in_report(report, keycode)) {
      print_key("released", keycode, report->modifier);
    }
  }
  prev_report = *report;
}

// sends the lock state to the keyboards that don't have it yet (one control transfer at a time)
static void keyboard_leds_task(void) {
  for (uint8_t i = 0; i < CFG_TUH_HID; i++) {
    if (keyboards[i].dev_addr && keyboards[i].leds_pending) {
      leds_report = lock_leds;
      if (tuh_hid_set_report(keyboards[i].dev_addr, keyboards[i].instance, 0, HID_REPORT_TYPE_OUTPUT, &leds_report,
                             sizeof(leds_report))) {
        keyboards[i].leds_pending = false;
      }
      return; // retried in the next loop if the control endpoint was busy
    }
  }
}

void tuh_hid_mount_cb(uint8_t dev_addr, uint8_t instance, uint8_t const* desc_report, uint16_t desc_len) {
  (void) desc_report;
  (void) desc_len;
  uint16_t vid, pid;
  tuh_vid_pid_get(dev_addr, &vid, &pid);
  uint8_t const itf_protocol = tuh_hid_interface_protocol(dev_addr, instance);
  if (itf_protocol != HID_ITF_PROTOCOL_KEYBOARD) {
    cdc_printf("[%04x:%04x] HID interface %u is not a boot keyboard, ignored\r\n", vid, pid, instance);
    return;
  }
  cdc_printf("[%04x:%04x] keyboard connected (address %u, interface %u), Num Lock on\r\n", vid, pid, dev_addr,
             instance);
  // Num Lock is switched on with every new keyboard, so that its LED shows that the keyboard is connected
  if (!(lock_leds & KEYBOARD_LED_NUMLOCK)) toggle_lock(KEYBOARD_LED_NUMLOCK);
  for (uint8_t i = 0; i < CFG_TUH_HID; i++) {
    if (!keyboards[i].dev_addr) {
      keyboards[i].dev_addr = dev_addr;
      keyboards[i].instance = instance;
      keyboards[i].leds_pending = true; // show the current lock state on the new keyboard
      break;
    }
  }
  if (!tuh_hid_receive_report(dev_addr, instance)) {
    cdc_printf("Error: cannot request report\r\n");
  }
}

void tuh_hid_umount_cb(uint8_t dev_addr, uint8_t instance) {
  for (uint8_t i = 0; i < CFG_TUH_HID; i++) {
    if (keyboards[i].dev_addr == dev_addr && keyboards[i].instance == instance) {
      keyboards[i].dev_addr = 0;
      cdc_printf("keyboard disconnected (address %u, interface %u)\r\n", dev_addr, instance);
    }
  }
}

void tuh_hid_report_received_cb(uint8_t dev_addr, uint8_t instance, uint8_t const* report, uint16_t len) {
  if (tuh_hid_interface_protocol(dev_addr, instance) == HID_ITF_PROTOCOL_KEYBOARD &&
      len >= sizeof(hid_keyboard_report_t)) {
    process_kbd_report((hid_keyboard_report_t const*) report);
  }
  // continue to request to receive report
  if (!tuh_hid_receive_report(dev_addr, instance)) {
    cdc_printf("Error: cannot request report\r\n");
  }
}

//--------------------------------------------------------------------+
// Blinking Task
//--------------------------------------------------------------------+
static void led_blinking_task(void) {
  static uint32_t start_ms = 0;
  static bool led_state = false;

  // Blink every interval ms
  if (board_millis() - start_ms < blink_interval_ms) return; // not enough time
  start_ms += blink_interval_ms;

  board_led_write(led_state);
  led_state = 1 - led_state; // toggle
}
