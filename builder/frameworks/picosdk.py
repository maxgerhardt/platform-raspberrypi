from os.path import isdir, isfile, join
from os import listdir, makedirs
from pathlib import Path
import re
import sys
from SCons.Script import DefaultEnvironment

env = DefaultEnvironment()
platform = env.PioPlatform()
board = env.BoardConfig()

FRAMEWORK_DIR = platform.get_package_dir("framework-picosdk")
assert isdir(FRAMEWORK_DIR)

mcu = "rp2350" if "rp2350" in board.get('build.mcu') else "rp2040"
is_rp2350 = mcu == "rp2350" # could be ARM or RISC-V
is_riscv = board.get('build.mcu') == "rp2350-riscv"
rp2_variant_dir = join(FRAMEWORK_DIR, "src", mcu)
# load known mappings
known_mappings: dict[str, str] = {
    # exact matches
    "0xcb_helios": "0xcb_helios.h",
    "adafruit_kb2040": "adafruit_kb2040.h",
    "arduino_nano_connect": "arduino_nano_rp2040_connect.h",
    "cytron_maker_pi_rp2040": "cytron_maker_pi_rp2040.h",
    "generic_rp2350": "pico2.h",
    "melopero_shake_rp2040": "melopero_shake_rp2040.h",
    "newsan_archi": "archi.h",
    "pimoroni_plasma2350w": "pimoroni_plasma2350_w.h",
    "vccgnd_yd_rp2040": "vcc-gnd_yd-rp2040_16m.h",
    "weact_rp2350b": "weact_studio_rp2350b_core.h",
    "nullbits_bit_c_pro": "nullbits_bit_c_pro.h",
    "pico": "pico.h",
    "pimoroni_pga2040": "pimoroni_pga2040.h",
    "pimoroni_pga2350": "pimoroni_pga2350.h",
    "pimoroni_plasma2040": "pimoroni_plasma2040.h",
    "pimoroni_plasma2350": "pimoroni_plasma2350.h",
    "pimoroni_servo2040": "pimoroni_servo2040.h",
    "pimoroni_tiny2040": "pimoroni_tiny2040_2mb.h",
    "pimoroni_tiny2350": "pimoroni_tiny2350.h",
    "rpipico": "pico.h",
    "rpipico2": "pico2.h",
    "seeed_xiao_rp2040": "seeed_xiao_rp2040.h",
    "seeed_xiao_rp2350": "seeed_xiao_rp2350.h",
    "solderparty_rp2040_stamp": "solderparty_rp2040_stamp.h",
    "solderparty_rp2350_stamp": "solderparty_rp2350_stamp.h",
    "solderparty_rp2350_stamp_xl": "solderparty_rp2350_stamp_xl.h",
    "sparkfun_iotredboard_rp2350": "sparkfun_iotredboard_rp2350.h",
    "sparkfun_xrp_controller": "sparkfun_xrp_controller.h",
    "sparkfun_xrp_controller_beta": "pico_w.h",
    "waveshare_rp2040_matrix": "waveshare_rp2040_matrix.h",
    "waveshare_rp2040_one": "waveshare_rp2040_one.h",
    "waveshare_rp2040_pizero": "waveshare_rp2040_pizero.h",
    "waveshare_rp2040_plus_16mb": "waveshare_rp2040_plus_16mb.h",
    "waveshare_rp2040_plus_4mb": "waveshare_rp2040_plus_4mb.h",
    "waveshare_rp2040_zero": "waveshare_rp2040_zero.h",
    "waveshare_rp2350_zero": "waveshare_rp2350_zero.h",
    # suggested matches and manually checked /modified
    "adafruit_feather": "adafruit_feather_rp2040.h",
    "adafruit_feather_adalogger": "adafruit_feather_rp2040_adalogger.h",
    "adafruit_feather_can": "adafruit_feather_rp2040.h",
    "adafruit_feather_dvi": "adafruit_feather_rp2040.h",
    "adafruit_feather_prop_maker": "adafruit_feather_rp2040",
    "adafruit_feather_rfm": "adafruit_feather_rp2040.h",
    "adafruit_feather_rp2350_adalogger": "adafruit_feather_rp2350.h",
    "adafruit_feather_rp2350_hstx": "adafruit_feather_rp2350.h",
    "adafruit_feather_scorpio": "adafruit_feather_rp2040.h",
    "adafruit_feather_thinkink": "adafruit_feather_rp2040.h",
    "adafruit_feather_usb_host": "adafruit_feather_rp2040_usb_host.h",
    "adafruit_fruitjam": "adafruit_fruit_jam.h",
    "adafruit_itsybitsy": "adafruit_itsybitsy_rp2040.h",
    "adafruit_macropad2040": "adafruit_macropad_rp2040.h",
    "adafruit_qtpy": "adafruit_qtpy_rp2040.h",
    "adafruit_trinkeyrp2040qt": "adafruit_trinkey_qt2040.h",
    "challenger_2350_bconnect": "ilabs_challenger_rp2350_bconnect.h",
    "challenger_2350_wifi6_ble5": "ilabs_challenger_rp2350_wifi_ble.h",
    "cytron_maker_nano_rp2040": "cytron_maker_pi_rp2040.h",
    "cytron_maker_uno_rp2040": "cytron_maker_pi_rp2040.h",
    "datanoisetv_picoadk" : "datanoisetv_rp2040_dsp.h",
    "datanoisetv_picoadk_v2": "datanoisetv_rp2350_dsp.h",
    "generic": "pico.h",
    "nanorp2040connect": "arduino_nano_rp2040_connect.h",
    "olimex_pico2xl": "olimex_rp2350_xl.h",
    "olimex_pico2xxl": "olimex_rp2350_xxl.h",
    "pimoroni_pico_plus_2": "pimoroni_pico_plus2_rp2350.h",
    "pimoroni_pico_plus_2w": "pimoroni_pico_plus2_w_rp2350.h",
    "rpipico2w": "pico2_w.h",
    "rpipicow": "pico_w.h",
    "sparkfun_iotnode_lorawanrp2350": "sparkfun_iotnode_lorawan_rp2350.h",
    "sparkfun_micromodrp2040": "sparkfun_micromod.h",
    "sparkfun_promicrorp2040": "sparkfun_promicro.h",
    "sparkfun_promicrorp2350": "sparkfun_promicro_rp2350.h",
    "sparkfun_thingplusrp2040": "sparkfun_thingplus.h",
    "sparkfun_thingplusrp2350": "sparkfun_thingplus_rp2350.h",
    "waveshare_rp2040_lcd_0_96": "waveshare_rp2040_lcd_0.96.h",
    "waveshare_rp2040_lcd_1_28": "waveshare_rp2040_lcd_1.28.h",
    "waveshare_rp2040_plus": "waveshare_rp2040_plus_4mb.h",
    "waveshare_rp2350_lcd_0_96": "waveshare_rp2350_lcd_0.96.h",
    "waveshare_rp2350_plus": "waveshare_rp2350_plus_4mb.h",
    "wiznet_5100s_evb_pico": "wiznet_w5100s_evb_pico.h",
    "wiznet_5100s_evb_pico2": "wiznet_w5100s_evb_pico2.h"
}

# check if the board JSON or the platformio.ini is dictating the use of a specific board header
if board.get("build.picosdk.board_header", "") != "":
    rp2_board_header = board.get("build.picosdk.board_header")
    print("Using specified Pico-SDK board header: %s" % rp2_board_header)
else:
    # is there a known mapping for this board?
    sdk_boards_dir = join(FRAMEWORK_DIR, "src", "boards", "include", "boards")
    # otherwise, the SDK may have a header with the same name as the board or its variant
    same_name_header = next((
        "%s.h" % name for name in (board.id, board.get("build.variant", ""))
        if name and isfile(join(sdk_boards_dir, "%s.h" % name))
    ), None)
    if board.id in known_mappings:
        rp2_board_header = known_mappings[board.id]
        print("Using known Pico-SDK board header for %s: %s" % (board.id, rp2_board_header))
    elif same_name_header:
        rp2_board_header = same_name_header
        print("Using Pico-SDK board header for %s: %s" % (board.id, rp2_board_header))
    else:
        # fallback to either pico.h or pico2.h depending on rp2040 or rp2350
        rp2_board_header = "pico2.h" if is_rp2350 else "pico.h"
        print("[WARN] No known Pico-SDK board header for %s, falling back to '%s'. Set one using 'board_build.picosdk.board_header = ..' in the platformio.ini" % (board.id, rp2_board_header))

# board header file must exist at this point.
if not isfile(join(FRAMEWORK_DIR, "src", "boards", "include", "boards", rp2_board_header)):
    sys.stderr.write("Could not find board header file %s in the Pico-SDK, aborting.\n" % rp2_board_header)
    env.Exit(-1)

# include basic settings
env.SConscript("_bare.py")

# process .pio files of user NOW
env.SConscript("_build_pioasm.py")

# for processing .pio files of the Pico-SDK. Build and depend only on C files within the module
def preprocess_pio_sources(src_dir):
    """Scan a folder recursively for .pio files and generate .pio.h in build_dir/generated."""
    from pathlib import Path
    pio_sources = list(Path(src_dir).rglob("*.pio"))
    headers = []

    # place all generated headers in $BUILD_DIR/generated
    genned_dir = Path(env.subst("$BUILD_DIR")) / "generated"
    genned_dir.mkdir(parents=True, exist_ok=True)

    for src in pio_sources:
        target = genned_dir / src.with_suffix(".pio.h").name
        headers.append(env.PioToPioH(str(target), str(src)))
    return headers

# generate version file
# .. actually unmutable, so pre-generatable
# generate config_autogen.h
# filled with the content of the board header file, and "rename_exceptions.h"
def gen_config_autogen(target_base_dir, board_hdr):
    try:
        makedirs(join(target_base_dir, "pico"), exist_ok=True)
    except Exception as exc:
        sys.stderr.write("Failed to create folder for automatic header file generation: %s\n" % repr(exc))
        env.Exit(-1)
    autogen_content_paths = [
        join(FRAMEWORK_DIR, "src", "boards", "include", "boards", board_hdr),
        join(FRAMEWORK_DIR, "src" , "rp2_common", "cmsis", "include", "cmsis", "rename_exceptions.h")
    ]
    # read content
    autogen_content = ""
    for file in autogen_content_paths:
        p = Path(file)
        if not p.exists():
            sys.stderr.write("Automatic header file generation failed: %s not found.\n" % file)
            env.Exit(-1)
        autogen_content += p.read_text()
    # write content back to disk
    Path(join(target_base_dir), "pico", "config_autogen.h").write_text(autogen_content)

genned_dir = join(env.subst("$PROJECT_BUILD_DIR"), env.subst("$PIOENV"), "generated")
gen_config_autogen(genned_dir, rp2_board_header)

env.Append(
    #ASFLAGS=[f for f in ccflags if isinstance(f, str) and f.startswith("-m")],
    #ASPPFLAGS=["-x", "assembler-with-cpp"],
    #CFLAGS=sorted(list(cflags - ccflags)),
    #CCFLAGS=sorted(list(ccflags)),
    CPPDEFINES=[
        ("PICO_RP2350" if is_rp2350 else "PICO_RP2040", 1),
        ("PICO_RISCV", int(is_riscv)),
        ("PICO_ARM", int(not is_riscv)),
        ("PICO_CMSIS_DEVICE", "\"%s\"" % mcu.upper()),
        ("PICO_DEFAULT_FLASH_SIZE_BYTES", 2 * 1024 * 1024),
        # default SDK defines for on-hardware build
        ("PICO_ON_DEVICE", "1"),
        ("PICO_NO_HARDWARE", "0"),
        ("PICO_BUILD", "1"),
        ("LIB_CMSIS_CORE", 1)
    ],
    CPPPATH=[
        # for version.h, one-time generated
        join(FRAMEWORK_DIR, "generated"),
        # this is 'genned_dir', but late-evaluated
        "$PROJECT_BUILD_DIR/$PIOENV/generated",
        
        # Boards Directory
        join(FRAMEWORK_DIR, "src", "boards", "include"),
        
        # Common for all (host, rp2040, rp2350)
        join(FRAMEWORK_DIR, "src", "common", "boot_picobin_headers", "include"),
        join(FRAMEWORK_DIR, "src", "common", "boot_picoboot_headers", "include"),
        join(FRAMEWORK_DIR, "src", "common", "boot_uf2_headers", "include"),
        join(FRAMEWORK_DIR, "src", "common", "pico_base_headers", "include"),
        join(FRAMEWORK_DIR, "src", "common", "pico_usb_reset_interface_headers", "include"),
        join(FRAMEWORK_DIR, "src", "common", "pico_bit_ops_headers", "include"),
        join(FRAMEWORK_DIR, "src", "common", "pico_binary_info", "include"),
        join(FRAMEWORK_DIR, "src", "common", "pico_divider_headers", "include"),
        join(FRAMEWORK_DIR, "src", "common", "pico_sync", "include"),
        join(FRAMEWORK_DIR, "src", "common", "pico_time", "include"),
        join(FRAMEWORK_DIR, "src", "common", "pico_util", "include"),
        join(FRAMEWORK_DIR, "src", "common", "pico_stdlib_headers", "include"),
        join(FRAMEWORK_DIR, "src", "common", "hardware_claim", "include"),

        # variant specific
        join(rp2_variant_dir, "pico_platform", "include"),
        join(rp2_variant_dir, "hardware_regs", "include"),
        join(rp2_variant_dir, "hardware_structs", "include"),
        join(rp2_variant_dir, "boot_stage2", "include"),

        # common for rp2040, rp2350
        join(FRAMEWORK_DIR, "src", "rp2_common", "boot_bootrom_headers", "include"),
        join(FRAMEWORK_DIR, "src", "rp2_common", "hardware_adc", "include"),
        join(FRAMEWORK_DIR, "src", "rp2_common", "hardware_base", "include"),
        join(FRAMEWORK_DIR, "src", "rp2_common", "hardware_boot_lock", "include"),
        join(FRAMEWORK_DIR, "src", "rp2_common", "hardware_clocks", "include"),
        join(FRAMEWORK_DIR, "src", "rp2_common", "hardware_dcp", "include"),
        join(FRAMEWORK_DIR, "src", "rp2_common", "hardware_divider", "include"),
        join(FRAMEWORK_DIR, "src", "rp2_common", "hardware_dma", "include"),
        join(FRAMEWORK_DIR, "src", "rp2_common", "hardware_exception", "include"),
        join(FRAMEWORK_DIR, "src", "rp2_common", "hardware_flash", "include"),
        join(FRAMEWORK_DIR, "src", "rp2_common", "hardware_gpio", "include"),
        join(FRAMEWORK_DIR, "src", "rp2_common", "hardware_hazard3", "include"),
        join(FRAMEWORK_DIR, "src", "rp2_common", "hardware_i2c", "include"),
        join(FRAMEWORK_DIR, "src", "rp2_common", "hardware_interp", "include"),
        join(FRAMEWORK_DIR, "src", "rp2_common", "hardware_irq", "include"),
        join(FRAMEWORK_DIR, "src", "rp2_common", "hardware_pio", "include"),
        join(FRAMEWORK_DIR, "src", "rp2_common", "hardware_pll", "include"),
        join(FRAMEWORK_DIR, "src", "rp2_common", "hardware_pwm", "include"),
        join(FRAMEWORK_DIR, "src", "rp2_common", "hardware_resets", "include"),
        join(FRAMEWORK_DIR, "src", "rp2_common", "hardware_rcp", "include"),
        join(FRAMEWORK_DIR, "src", "rp2_common", "hardware_riscv", "include"),
        join(FRAMEWORK_DIR, "src", "rp2_common", "hardware_riscv_platform_timer", "include"),
        join(FRAMEWORK_DIR, "src", "rp2_common", "hardware_rtc", "include"),
        join(FRAMEWORK_DIR, "src", "rp2_common", "hardware_spi", "include"),
        join(FRAMEWORK_DIR, "src", "rp2_common", "hardware_sync_spin_lock", "include"),
        join(FRAMEWORK_DIR, "src", "rp2_common", "hardware_sync", "include"),
        join(FRAMEWORK_DIR, "src", "rp2_common", "hardware_ticks", "include"),
        join(FRAMEWORK_DIR, "src", "rp2_common", "hardware_timer", "include"),
        join(FRAMEWORK_DIR, "src", "rp2_common", "hardware_uart", "include"),
        join(FRAMEWORK_DIR, "src", "rp2_common", "hardware_vreg", "include"),
        join(FRAMEWORK_DIR, "src", "rp2_common", "hardware_watchdog", "include"),
        join(FRAMEWORK_DIR, "src", "rp2_common", "hardware_xosc", "include"),
        join(FRAMEWORK_DIR, "src", "rp2_common", "hardware_xip_cache", "include"),

        join(FRAMEWORK_DIR, "src", "rp2_common", "pico_aon_timer", "include"),
        join(FRAMEWORK_DIR, "src", "rp2_common", "pico_atomic", "include"),
        join(FRAMEWORK_DIR, "src", "rp2_common", "pico_bit_ops", "include"),
        join(FRAMEWORK_DIR, "src", "rp2_common", "pico_bootrom", "include"),
        join(FRAMEWORK_DIR, "src", "rp2_common", "pico_bootsel_via_double_reset", "include"),
        join(FRAMEWORK_DIR, "src", "rp2_common", "pico_divider", "include"),
        join(FRAMEWORK_DIR, "src", "rp2_common", "pico_double", "include"),
        join(FRAMEWORK_DIR, "src", "rp2_common", "pico_flash", "include"),
        join(FRAMEWORK_DIR, "src", "rp2_common", "pico_float", "include"),
        join(FRAMEWORK_DIR, "src", "rp2_common", "pico_int64_ops", "include"),
        join(FRAMEWORK_DIR, "src", "rp2_common", "pico_malloc", "include"),
        join(FRAMEWORK_DIR, "src", "rp2_common", "pico_mem_ops", "include"),
        join(FRAMEWORK_DIR, "src", "rp2_common", "pico_multicore", "include"),
        join(FRAMEWORK_DIR, "src", "rp2_common", "pico_platform_common", "include"),
        join(FRAMEWORK_DIR, "src", "rp2_common", "pico_platform_compiler", "include"),
        join(FRAMEWORK_DIR, "src", "rp2_common", "pico_platform_panic", "include"),
        join(FRAMEWORK_DIR, "src", "rp2_common", "pico_platform_sections", "include"),
        join(FRAMEWORK_DIR, "src", "rp2_common", "pico_printf", "include"),
        join(FRAMEWORK_DIR, "src", "rp2_common", "pico_rand", "include"),
        join(FRAMEWORK_DIR, "src", "rp2_common", "pico_status_led", "include"),
        join(FRAMEWORK_DIR, "src", "rp2_common", "pico_stdio_rtt", "include"),
        join(FRAMEWORK_DIR, "src", "rp2_common", "pico_stdio_rtt", "SEGGER", "RTT"),
        join(FRAMEWORK_DIR, "src", "rp2_common", "pico_stdio_semihosting", "include"),
        join(FRAMEWORK_DIR, "src", "rp2_common", "pico_stdio_uart", "include"),
        join(FRAMEWORK_DIR, "src", "rp2_common", "pico_thread_local", "include"), # SDK >= 2.3.0
        join(FRAMEWORK_DIR, "src", "rp2_common", "pico_unique_id", "include"),
        join(FRAMEWORK_DIR, "src", "rp2_common", "pico_usb_reset", "include"), # SDK >= 2.3.0
        join(FRAMEWORK_DIR, "src", "rp2_common", "hardware_rosc", "include"), # SDK >= 2.3.0
        join(FRAMEWORK_DIR, "src", "rp2_common", "hardware_psram", "include"), # SDK >= 2.3.0, RP2350 only
        join(FRAMEWORK_DIR, "src", "rp2_common", "pico_low_power", "include"), # SDK >= 2.3.0
        # CMSIS only for ARM
        join(FRAMEWORK_DIR, "src", "rp2_common", "cmsis", "include"),
        join(FRAMEWORK_DIR, "src", "rp2_common", "cmsis", "stub", "CMSIS", "Core", "Include"),
        join(FRAMEWORK_DIR, "src", "rp2_common", "cmsis", "stub", "CMSIS", "Device", mcu.upper(), "Include"),

        join(FRAMEWORK_DIR, "src", "rp2_common", "tinyusb", "include"),
        join(FRAMEWORK_DIR, "src", "rp2_common", "pico_stdio_usb", "include"),
        join(FRAMEWORK_DIR, "src", "rp2_common", "pico_i2c_slave", "include"),
        # Network
        join(FRAMEWORK_DIR, "src", "rp2_common", "pico_async_context", "include"),
        join(FRAMEWORK_DIR, "src", "rp2_common", "pico_btstack", "include"),
        join(FRAMEWORK_DIR, "src", "rp2_common", "pico_cyw43_driver", "include"),
        join(FRAMEWORK_DIR, "src", "rp2_common", "pico_lwip", "include"),
        join(FRAMEWORK_DIR, "src", "rp2_common", "pico_cyw43_arch", "include"),
        join(FRAMEWORK_DIR, "src", "rp2_common", "pico_mbedtls", "include"),
        join(FRAMEWORK_DIR, "src", "rp2_common", "pico_time_adapter", "include"),

        join(FRAMEWORK_DIR, "src", "rp2_common", "pico_crt0", "include"),
        join(FRAMEWORK_DIR, "src", "rp2_common", "pico_clib_interface", "include"),
        join(FRAMEWORK_DIR, "src", "rp2_common", "pico_cxx_options", "include"),
        join(FRAMEWORK_DIR, "src", "rp2_common", "pico_standard_binary_info", "include"),
        join(FRAMEWORK_DIR, "src", "rp2_common", "pico_standard_link", "include"),
        join(FRAMEWORK_DIR, "src", "rp2_common", "pico_fix", "rp2040_usb_device_enumeration", "include"),

        join(FRAMEWORK_DIR, "src", "rp2_common", "pico_runtime_init", "include"),
        join(FRAMEWORK_DIR, "src", "rp2_common", "pico_runtime", "include"),
        
        join(FRAMEWORK_DIR, "src", "rp2_common", "pico_stdio", "include"),
        join(FRAMEWORK_DIR, "src", "rp2_common", "pico_stdlib", "include"),

        join(FRAMEWORK_DIR, "src", mcu, "boot_stage2", "asminclude"),
        join(FRAMEWORK_DIR, "src", mcu, "pico_platform", "include"),
    ],
    #CXXFLAGS=sorted(list(cxxflags - ccflags)),
    LIBPATH=[
        # will be needed for linker script
        genned_dir
    #    os.path.join(FRAMEWORK_DIR, "variants", board.get("build.variant")),
    #    os.path.join(FRAMEWORK_DIR, "variants", board.get("build.variant"), "libs")
    ],

    # boot2.S is added to LINKFLAGS below, unless it's a no_flash binary
    #LIBSOURCE_DIRS=[os.path.join(FRAMEWORK_DIR, "libraries")],
    #LIBS=["mbed"]
)

cpp_defines = env.Flatten(env.get("CPPDEFINES", []))

def get_define_value(name, default=None):
    # value of a -D macro from CPPDEFINES (build_flags, board), or default if not defined
    for d in env.get("CPPDEFINES", []):
        if isinstance(d, (tuple, list)) and len(d) >= 2 and d[0] == name:
            return str(d[1])
        if d == name:
            return "1"
    return default

flags = []
# configure default but overridable defines
# todo figure this out from arduino-pico info? :))
if not "PICO_DEFAULT_BOOT_STAGE2_FILE" in cpp_defines:
    pass
if not "PICO_DEFAULT_BOOT_STAGE2" in cpp_defines:
    pass
use_multicore = "PIO_NO_MULTICORE" not in cpp_defines
if use_multicore:
    # PICO_MULTICORE_ENABLED is the name of the SDK's Bazel config option. No SDK source reads it,
    # but it's kept for compatibility with user code that may check it. What the SDK actually reads
    # is LIB_PICO_MULTICORE (e.g. pico/flash.h, pico/malloc.h, async_context_threadsafe_background.h),
    # which is emitted below together with the other LIB_<library> defines.
    flags.append(("PICO_MULTICORE_ENABLED", 1))
# pico_malloc wraps malloc/calloc/realloc/free and makes them multicore-safe (mutex), like in a CMake build.
use_pico_malloc = "PIO_NO_PICO_MALLOC" not in cpp_defines
# float / double / divider / int64_ops / bit_ops / mem_ops implementations: see "runtime support libraries" below
# printf implementation: pico or compiler
printf_impl = get_define_value("PIO_DEFAULT_PRINTF_IMPL", "pico")
if not "PIO_NO_BINARY_INFO" in cpp_defines:
    flags.append(("PICO_BINARY_INFO_ENABLED", 1))

if not "PIO_USE_DEFAULT_PAGE_SIZE" in cpp_defines:
    env.Append(LINKFLAGS=["-Wl,-z,max-page-size=4096"])

def linker_supports(option):
    # like pico_standard_link: ask the toolchain's ld whether it knows an option (e.g. binutils >= 2.39 options)
    import subprocess
    try:
        sysenv = dict(env["ENV"])
        ld = subprocess.run([env.subst("$CC"), "-print-prog-name=ld"], capture_output=True, text=True,
                            env=sysenv, timeout=30).stdout.strip()
        return option in subprocess.run([ld, "--help"], capture_output=True, text=True, env=sysenv,
                                        timeout=30).stdout
    except Exception:
        return False

# binutils >= 2.39 warns about the RWX segments the SDK's linker scripts create; CMake turns that off too
if linker_supports("no-warn-rwx-segments"):
    env.Append(LINKFLAGS=["-Wl,--no-warn-rwx-segments"])

# Binary type (CMake: PICO_DEFAULT_BINARY_TYPE / pico_set_binary_type): which memmap_<type>.ld is linked.
#   default     - runs from flash (XIP)
#   copy_to_ram - stored in flash, copied to RAM at boot and run from there
#   no_flash    - RAM only, loaded by picotool / UF2 / debugger, nothing in flash, no boot2
#   blocked_ram - RP2040 only: like default, but with the non-striped SRAM alias
#   xip_ram     - RP2350 only: like no_flash, but in the XIP cache used as RAM
BINARY_TYPES = {
    "default": ("rp2040", "rp2350"),
    "copy_to_ram": ("rp2040", "rp2350"),
    "no_flash": ("rp2040", "rp2350"),
    "blocked_ram": ("rp2040",),
    "xip_ram": ("rp2350",),
}
# The legacy CMake options PICO_NO_FLASH, PICO_COPY_TO_RAM and PICO_USE_BLOCKED_RAM can be given as -D flags too.
legacy_binary_type = [t for t, d in (("no_flash", "PICO_NO_FLASH"), ("copy_to_ram", "PICO_COPY_TO_RAM"),
                                     ("blocked_ram", "PICO_USE_BLOCKED_RAM"))
                      if get_define_value(d, "0") not in ("0", "")]
binary_type = str(board.get("build.picosdk.binary_type", "")).strip().lower()
if len(legacy_binary_type) > 1 or (legacy_binary_type and binary_type and legacy_binary_type[0] != binary_type):
    sys.stderr.write("Error: conflicting binary types: board_build.picosdk.binary_type = %s, -D %s\n" % (
        binary_type or "(not set)", ", ".join(legacy_binary_type)))
    env.Exit(1)
binary_type = binary_type or (legacy_binary_type[0] if legacy_binary_type else "default")
if binary_type not in BINARY_TYPES:
    sys.stderr.write("Error: unknown board_build.picosdk.binary_type = %s, use one of %s\n" % (
        binary_type, ", ".join(BINARY_TYPES)))
    env.Exit(1)
if mcu not in BINARY_TYPES[binary_type]:
    sys.stderr.write("Error: board_build.picosdk.binary_type = %s is not supported on %s\n" % (
        binary_type, mcu.upper()))
    env.Exit(1)
is_no_flash = binary_type in ("no_flash", "xip_ram")

# Program information for picotool info (binary info), like CMake: the program name (PICO_TARGET_NAME, i.e. the
# target name, here the project folder's name, or pico_set_program_name()), version, description and URL
# (board_build.picosdk.program_name / _version / _description / _url), PICO_BOARD, PICO_CMAKE_BUILD_TYPE and the
# boot2 name (LIB_BOOT_STAGE2_HEADERS, set for flash binaries).
# Free-form strings (spaces, quotes, "&" ...) can't be passed safely as -D on every OS's shell, so the name,
# version, description and URL are written into a generated C file (build_program_info()) instead.
def c_string_define(value):
    return "\\\"%s\\\"" % value
target_name = Path(env.subst("$PROJECT_DIR")).name
if re.fullmatch(r"[A-Za-z0-9._+-]+", target_name) and get_define_value("PICO_TARGET_NAME") is None:
    flags.append(("PICO_TARGET_NAME", c_string_define(target_name)))
board_name = rp2_board_header[:-2] if rp2_board_header.endswith(".h") else rp2_board_header
if get_define_value("PICO_BOARD") is None:
    flags.append(("PICO_BOARD", c_string_define(board_name)))
if get_define_value("PICO_CMAKE_BUILD_TYPE") is None:
    flags.append(("PICO_CMAKE_BUILD_TYPE", c_string_define("Debug" if env.GetBuildType() == "debug" else "Release")))
if not is_no_flash:
    flags.append(("LIB_BOOT_STAGE2_HEADERS", 1))
program_info = {
    "bi_program_name": board.get("build.picosdk.program_name", "") or target_name,
    "bi_program_version_string": board.get("build.picosdk.program_version", ""),
    "bi_program_description": board.get("build.picosdk.program_description", ""),
    "bi_program_url": board.get("build.picosdk.program_url", ""),
}
# A -D PICO_PROGRAM_NAME / _VERSION_STRING / _DESCRIPTION / _URL in build_flags is used by standard_binary_info.c
# itself, as in CMake: then that entry isn't generated.
for macro, define in (("bi_program_name", "PICO_PROGRAM_NAME"),
                      ("bi_program_version_string", "PICO_PROGRAM_VERSION_STRING"),
                      ("bi_program_description", "PICO_PROGRAM_DESCRIPTION"),
                      ("bi_program_url", "PICO_PROGRAM_URL")):
    if get_define_value(define) is not None:
        program_info[macro] = ""
# otherwise standard_binary_info.c would add the name (from PICO_TARGET_NAME) a second time
if get_define_value("PICO_NO_BI_PROGRAM_NAME") is not None:
    program_info["bi_program_name"] = ""
elif program_info["bi_program_name"]:
    flags.append(("PICO_NO_BI_PROGRAM_NAME", 1))

def build_program_info():
    def c_string(value):
        return "\"%s\"" % str(value).replace("\\", "\\\\").replace("\"", "\\\"").replace("\n", "\\n")
    lines = [
        "// generated by the PlatformIO picosdk builder: program information for picotool info",
        "#include \"pico/binary_info.h\"",
        "#if !PICO_NO_BINARY_INFO && !PICO_NO_PROGRAM_INFO",
        "#if PICO_NO_FLASH",
        "#define section_hack_attr __attribute__((section(\".binary_info_header\")))",
        "#else",
        "#define section_hack_attr",
        "#endif",
    ]
    for macro, value in program_info.items():
        if value:
            attr = "section_hack_attr" if macro == "bi_program_name" else ""
            lines.append("bi_decl_with_attr(%s(%s), %s)" % (macro, c_string(value), attr))
    lines.append("#endif")
    out_dir = env.subst(join("$BUILD_DIR", "program_info"))
    makedirs(out_dir, exist_ok=True)
    out = join(out_dir, "pio_program_info.c")
    content = "\n".join(lines) + "\n"
    if not isfile(out) or open(out, encoding="utf-8").read() != content:
        with open(out, "w", encoding="utf-8") as f:
            f.write(content)
    env.BuildSources(join("$BUILD_DIR", "PicoSDKProgramInfo"), out_dir)

# remove the legacy defines (if given), the builder sets all of them like pico_standard_link does
env["CPPDEFINES"] = [d for d in env["CPPDEFINES"] if not (
    (isinstance(d, (tuple, list)) and d[0] in ("PICO_NO_FLASH", "PICO_COPY_TO_RAM", "PICO_USE_BLOCKED_RAM"))
    or d in ("PICO_NO_FLASH", "PICO_COPY_TO_RAM", "PICO_USE_BLOCKED_RAM"))]
flags += [
    ("PICO_NO_FLASH", int(is_no_flash)),
    ("PICO_USE_BLOCKED_RAM", int(binary_type == "blocked_ram")),
    ("PICO_COPY_TO_RAM", int(binary_type == "copy_to_ram")),
    ("PICO_XIP_RAM", int(binary_type == "xip_ram")),
]
if binary_type != "default":
    print("Binary type: %s" % binary_type)
# for main.py: no_flash binaries are started differently by debug probe uploads
env.Replace(PICOSDK_BINARY_TYPE=binary_type)
# size report: what is stored in flash, and what occupies RAM
# For RAM binaries, RAM is every section whose address ("size -A -d", decimal) is in SRAM (0x20000000 = 536870912
# up to 0x20082000 = 537403392), except the heap and stack placeholders. So sections that the project keeps in
# flash (e.g. the CYW43 firmware in .rodata) aren't counted as RAM.
# (no "$" at the end: SCons would take it as a variable)
ram_sections_regexp = r"^(?!\.heap\s|\.stack1?_dummy\s)\.[\w.]+\s+(\d+)\s+53[67]\d{6}(?!\d)"
if binary_type == "copy_to_ram":
    env.Replace(
        SIZEPROGREGEXP=r"^(?:\.boot2|\.flashtext|\.text|\.rodata|\.data|\.ARM.exidx|\.binary_info)\s+(\d+).*",
        SIZEDATAREGEXP=ram_sections_regexp,
    )
elif is_no_flash:
    env.Replace(
        SIZEPROGREGEXP=r"^(?!)",  # nothing in flash
        SIZEDATAREGEXP=ram_sections_regexp,
    )

timeout = get_define_value("PIO_STDIO_USB_CONNECT_WAIT_TIMEOUT_MS", 0)
flags.append(("PICO_STDIO_USB_CONNECT_WAIT_TIMEOUT_MS", timeout))

# default to USB stdio if nothing else defined (or explicitly disabled)
# (only the stdio selection flags count, not options like PIO_STDIO_USB_CONNECT_WAIT_TIMEOUT_MS)
stdio_select_flags = ("PIO_STDIO_USB", "PIO_STDIO_UART", "PIO_STDIO_SEMIHOSTING", "PIO_STDIO_RTT", "PIO_STDIO_NONE")
# The program's own TinyUSB device or host (tinyusb_device / tinyusb_host in CMake), with its own tusb_config.h
use_tinyusb_device = "PIO_USE_TINYUSB_DEVICE" in cpp_defines
use_tinyusb_host = "PIO_USE_TINYUSB_HOST" in cpp_defines
# The host on PIO-USB (CFG_TUH_RPI_PIO_USB=1, like family_add_pico_pio_usb() in CMake): the native USB port stays a
# device, for USB stdio or the program's own device. The project provides the Pico-PIO-USB library.
use_pio_usb_host = use_tinyusb_host and get_define_value("CFG_TUH_RPI_PIO_USB", "0") not in ("0", "")
if not any(flag in cpp_defines for flag in stdio_select_flags):
    if use_tinyusb_device or use_tinyusb_host:
        # USB stdio would need a CDC interface in the program's own USB configuration (or is impossible in
        # host mode); the program can still enable it with -D PIO_STDIO_USB
        print("No stdio implementation defined, the program uses TinyUSB itself: defaulting to UART.")
        cpp_defines.append("PIO_STDIO_UART")
    else:
        print("No stdio implementation defined, defaulting to USB.")
        cpp_defines.append("PIO_STDIO_USB")
if use_tinyusb_host and not use_pio_usb_host and "PIO_STDIO_USB" in cpp_defines:
    sys.stderr.write("Error: PIO_STDIO_USB can't be used with PIO_USE_TINYUSB_HOST (the USB port is the host). "
                     "For a host on PIO-USB, add -D CFG_TUH_RPI_PIO_USB=1.\n")
    env.Exit(1)
if use_tinyusb_device and use_tinyusb_host and not use_pio_usb_host:
    sys.stderr.write("Error: the USB controller is either device (PIO_USE_TINYUSB_DEVICE) "
                     "or host (PIO_USE_TINYUSB_HOST), not both. "
                     "For a host on PIO-USB, add -D CFG_TUH_RPI_PIO_USB=1.\n")
    env.Exit(1)

is_cyw43_board = any(str(flag).startswith("PICO_CYW43_SUPPORTED") for flag in cpp_defines)

def find_pico_pio_usb():
    # folder with pio_usb.h: board_build.picosdk.pio_usb_path, else a library in lib_deps or lib/
    custom = board.get("build.picosdk.pio_usb_path", "")
    candidates = [custom, join(custom, "src")] if custom else []
    for libs_dir in (join(env.subst("$PROJECT_LIBDEPS_DIR"), env.subst("$PIOENV")), env.subst("$PROJECT_LIB_DIR")):
        if isdir(libs_dir):
            for name in sorted(listdir(libs_dir)):
                candidates += [join(libs_dir, name, "src"), join(libs_dir, name)]
    for d in candidates:
        if isfile(join(env.subst(d), "pio_usb.h")):
            return env.subst(d)
    return None

def build_tinyusb():
    # TinyUSB, with the sources of lib/tinyusb/hw/bsp/rp2040/family.cmake:
    #   tinyusb_device: for pico_stdio_usb, and for the program's own USB device (PIO_USE_TINYUSB_DEVICE)
    #   tinyusb_host:   for the program's own USB host (PIO_USE_TINYUSB_HOST), on the native port or, with
    #                   CFG_TUH_RPI_PIO_USB=1, on PIO-USB (tinyusb_pico_pio_usb, next to the native port's device)
    #   tinyusb_board:  TinyUSB's board support (bsp/board_api.h: board_init(), board_led_write(), ...), which
    #                   the TinyUSB and pico-examples USB examples use. Built as a library: only linked if used.
    tusb_dir = join(FRAMEWORK_DIR, "lib", "tinyusb")
    defines = [
        ("CFG_TUSB_MCU", "OPT_MCU_RP2040"),
        ("CFG_TUSB_OS", "OPT_OS_PICO"),
    ]
    if get_define_value("CFG_TUSB_DEBUG") is None:
        defines.append(("CFG_TUSB_DEBUG", 0))
    native_host = use_tinyusb_host and not use_pio_usb_host
    if native_host:
        defines.append(("RP2040_USB_HOST_MODE", 1))
    else:
        defines += [
            ("PICO_RP2040_USB_DEVICE_UFRAME_FIX", 1),
            ("PICO_RP2040_USB_DEVICE_ENUMERATION_FIX", 1),
        ]
    env.Append(CPPPATH=[join(tusb_dir, "src"), join(tusb_dir, "hw")], CPPDEFINES=defines)
    if use_tinyusb_device or use_tinyusb_host:
        # LIB_TINYUSB_DEVICE / LIB_TINYUSB_HOST make pico_stdio_usb leave TinyUSB to the program (no tusb_init(),
        # no background task, no descriptors of its own). The program's tusb_config.h (in include/ or src/,
        # like target_include_directories() in CMake) comes before pico_stdio_usb's.
        if use_tinyusb_host:
            flags.append("LIB_TINYUSB_HOST")
        if use_tinyusb_device:
            flags.append("LIB_TINYUSB_DEVICE")
    if use_tinyusb_device or use_tinyusb_host or any(
            isfile(join(env.subst(d), "tusb_config.h")) for d in ("$PROJECT_INCLUDE_DIR", "$PROJECT_SRC_DIR")):
        # also with only USB stdio: a project's own tusb_config.h (e.g. for a host on PIO-USB next to stdio)
        # replaces pico_stdio_usb's, like in CMake, where the program's include folders come first
        env.Prepend(CPPPATH=["$PROJECT_INCLUDE_DIR", "$PROJECT_SRC_DIR"])

    src = ["src/tusb.c", "src/common/tusb_fifo.c", "src/portable/raspberrypi/rp2040/rp2040_usb.c"]
    host_src = [
        "src/host/usbh.c", "src/host/hub.c", "src/class/cdc/cdc_host.c", "src/class/hid/hid_host.c",
        "src/class/msc/msc_host.c", "src/class/vendor/vendor_host.c",
    ]
    device_src = [
        "src/portable/raspberrypi/rp2040/dcd_rp2040.c", "src/device/usbd.c", "src/device/usbd_control.c",
        "src/class/audio/audio_device.c", "src/class/cdc/cdc_device.c", "src/class/dfu/dfu_device.c",
        "src/class/dfu/dfu_rt_device.c", "src/class/hid/hid_device.c", "src/class/midi/midi_device.c",
        "src/class/msc/msc_device.c", "src/class/net/ecm_rndis_device.c", "src/class/net/ncm_device.c",
        "src/class/usbtmc/usbtmc_device.c", "src/class/vendor/vendor_device.c",
        "src/class/video/video_device.c",
    ]
    if native_host:
        src += host_src + ["src/portable/raspberrypi/rp2040/hcd_rp2040.c"]
    elif use_tinyusb_device and not use_tinyusb_host:
        src += device_src
    else:
        # Host on PIO-USB next to the native port's device. Also for USB stdio: a project can run a host on
        # PIO-USB through its own tusb_config.h (CFG_TUH_ENABLED, CFG_TUH_RPI_PIO_USB) while pico_stdio_usb
        # drives TinyUSB. The host files compile to nothing unless the config enables the host.
        src += device_src + host_src + ["src/portable/raspberrypi/pio_usb/hcd_pio_usb.c"]
        # hcd_pio_usb.c and TinyUSB's board support include pio_usb.h. Like PICO_PIO_USB_PATH in CMake, find the
        # Pico-PIO-USB library (which the project builds, e.g. from lib_deps) and add its include folder.
        pio_usb_dir = find_pico_pio_usb()
        if pio_usb_dir:
            print("PIO-USB: Pico-PIO-USB in %s" % pio_usb_dir)
            env.Append(CPPPATH=[pio_usb_dir])
        elif use_pio_usb_host:
            sys.stderr.write(
                "Error: CFG_TUH_RPI_PIO_USB needs the Pico-PIO-USB library, e.g. lib_deps = "
                "https://github.com/sekigon-gonnoc/Pico-PIO-USB.git, or board_build.picosdk.pio_usb_path\n")
            env.Exit(1)
    env.BuildSources(
        join("$BUILD_DIR", "PicoSDKTinyUSB"), tusb_dir,
        "-<*> " + " ".join("+<%s>" % f for f in src if isfile(join(tusb_dir, f)))
    )
    if not native_host:
        # pico_fix_rp2040_usb_device_enumeration
        env.BuildSources(
            join("$BUILD_DIR", "PicoSDKPicoFix"),
            join(FRAMEWORK_DIR, "src", "rp2_common", "pico_fix")
        )
    if use_tinyusb_device or use_tinyusb_host:
        env.Append(LIBS=[env.BuildLibrary(
            join("$BUILD_DIR", "PicoSDKTinyUSBBoard"),
            join(tusb_dir, "hw", "bsp", "rp2040"),
            "-<*> +<family.c>"
        )])

def configure_printf_impl():
    # remap PIO macros to macros used in the SDK
    remap_dict = {
        "PIO_STDIO_USB": "LIB_PICO_STDIO_USB",
        "PIO_STDIO_UART": "LIB_PICO_STDIO_UART",
        "PIO_STDIO_SEMIHOSTING": "LIB_PICO_STDIO_SEMIHOSTING",
        "PIO_STDIO_RTT": "LIB_PICO_STDIO_RTT"
    }
    for key in remap_dict:
        if key in cpp_defines:
            flags.append(remap_dict[key])
            if "LIB_PICO_STDIO" not in flags:
                flags.append("LIB_PICO_STDIO")
    # USB stdio needs TinyUSB, and so does a program using TinyUSB itself
    if "LIB_PICO_STDIO_USB" in flags or use_tinyusb_device or use_tinyusb_host:
        build_tinyusb()
    # in any case, when stdio_usb_descriptors.c is compiled, 
    # it will complain if USBD_MAX_POWER_MA is already defined.
    # so, let's remove it if it exists.
    if "USBD_MAX_POWER_MA" in cpp_defines:
        new_defines = env["CPPDEFINES"].copy()
        # remove USBD_MAX_POWER_MA tuple
        new_defines = [d for d in new_defines if not (isinstance(d, tuple) and d[0] == "USBD_MAX_POWER_MA")]
        env.Replace(CPPDEFINES=new_defines)

def compile_gatt_files():
    """Compile the project's .gatt files to $BUILD_DIR/generated/<name>.h (like pico_btstack_make_gatt_header)."""
    compile_gatt = join(FRAMEWORK_DIR, "lib", "btstack", "tool", "compile_gatt.py")
    for gatt_file in Path(env.subst("$PROJECT_SRC_DIR")).rglob("*.gatt"):
        header_file = Path(genned_dir) / gatt_file.with_suffix(".h").name
        if header_file.exists() and header_file.stat().st_mtime >= gatt_file.stat().st_mtime:
            continue
        action = env.VerboseAction(
            '"$PYTHONEXE" "%s" "%s" "%s"' % (compile_gatt, str(gatt_file), str(header_file)),
            "Generating %s" % str(header_file))
        if env.Execute(action) != 0:
            sys.stderr.write("Failed to compile GATT file %s\n" % str(gatt_file))
            env.Exit(1)

def build_btstack():
    # opt-in Bluetooth: pico_btstack_ble (PIO_USE_BTSTACK_BLE) and/or pico_btstack_classic with the SBC codec
    # (PIO_USE_BTSTACK_CLASSIC), with pico_btstack_cyw43, as in a CMake build. Also pico_btstack_bnep_lwip
    # (PIO_USE_BTSTACK_BNEP_LWIP, includes Classic; lwIP is built too, see build_cyw43_arch()).
    # (pico_btstack_mesh is not supported.)
    # The project has to provide a btstack_config.h, e.g. in its include/ folder.
    use_bnep_lwip = "PIO_USE_BTSTACK_BNEP_LWIP" in cpp_defines
    use_ble = "PIO_USE_BTSTACK_BLE" in cpp_defines
    use_classic = "PIO_USE_BTSTACK_CLASSIC" in cpp_defines or use_bnep_lwip
    btstack_dir = join(FRAMEWORK_DIR, "lib", "btstack")
    defines = [
        ("CYW43_ENABLE_BLUETOOTH", 1),
        ("LIB_PICO_BTSTACK_CYW43", 1),
        ("LIB_PICO_BTSTACK_FLASH_BANK", 1),
    ]
    if use_ble:
        defines += [("ENABLE_BLE", 1), ("LIB_PICO_BTSTACK_BLE", 1)]
    if use_classic:
        defines += [("ENABLE_CLASSIC", 1), ("LIB_PICO_BTSTACK_CLASSIC", 1)]
    if use_bnep_lwip:
        defines += [("LIB_PICO_BTSTACK_BNEP_LWIP", 1)]
        env.Append(CPPPATH=[join(btstack_dir, "platform", "lwip")])
        if use_freertos:
            # pico_btstack_bnep_lwip_sys_freertos
            env.Append(CPPPATH=[join(btstack_dir, "platform", "freertos")])
            defines += [("LWIP_PROVIDE_ERRNO", 1), ("PICO_LWIP_CUSTOM_LOCK_TCPIP_CORE", 1)]
    env.Append(CPPPATH=[
        btstack_dir,
        join(btstack_dir, "3rd-party", "md5"),
        join(btstack_dir, "3rd-party", "yxml"),
        join(btstack_dir, "3rd-party", "rijndael"),
        join(btstack_dir, "3rd-party", "micro-ecc"),
        join(btstack_dir, "3rd-party", "segger-rtt"),
        join(btstack_dir, "3rd-party", "bluedroid", "decoder", "include"),
        join(btstack_dir, "3rd-party", "bluedroid", "encoder", "include"),
        join(FRAMEWORK_DIR, "src", "rp2_common", "pico_btstack", "include"),
    ], CPPDEFINES=defines)
    # pico_btstack_base
    base_src = [
        "3rd-party/micro-ecc/uECC.c",
        "3rd-party/rijndael/rijndael.c",
        "3rd-party/segger-rtt/SEGGER_RTT_printf.c",
        "platform/embedded/btstack_tlv_flash_bank.c",
        "platform/embedded/hci_dump_embedded_stdout.c",
        "platform/embedded/hci_dump_segger_rtt_stdout.c",
        "src/ad_parser.c", "src/btstack_audio.c", "src/btstack_base64_decoder.c", "src/btstack_crypto.c",
        "src/btstack_hid.c", "src/btstack_hid_parser.c", "src/btstack_linked_list.c", "src/btstack_memory.c",
        "src/btstack_memory_pool.c", "src/btstack_resample.c", "src/btstack_ring_buffer.c", "src/btstack_run_loop.c",
        "src/btstack_run_loop_base.c", "src/btstack_slip.c", "src/btstack_tlv.c", "src/btstack_tlv_none.c",
        "src/btstack_util.c", "src/hci.c", "src/hci_cmd.c", "src/hci_dump.c", "src/hci_event.c", "src/l2cap.c",
        "src/l2cap_signaling.c", "3rd-party/md5/md5.c", "3rd-party/yxml/yxml.c",
    ]
    # SEGGER_RTT.c is already part of pico_stdio_rtt
    if "LIB_PICO_STDIO_RTT" not in flags:
        base_src.append("3rd-party/segger-rtt/SEGGER_RTT.c")
    # pico_btstack_ble
    ble_src = [
        "src/ble/att_db.c", "src/ble/att_db_util.c", "src/ble/att_dispatch.c", "src/ble/att_server.c",
        "src/ble/gatt-service/battery_service_server.c", "src/ble/gatt-service/battery_service_client.c",
        "src/ble/gatt-service/cycling_power_service_server.c",
        "src/ble/gatt-service/cycling_speed_and_cadence_service_server.c",
        "src/ble/gatt-service/device_information_service_server.c",
        "src/ble/gatt-service/device_information_service_client.c",
        "src/ble/gatt-service/heart_rate_service_server.c", "src/ble/gatt-service/hids_device.c",
        "src/ble/gatt-service/nordic_spp_service_server.c", "src/ble/gatt-service/ublox_spp_service_server.c",
        "src/ble/gatt-service/ancs_client.c", "src/ble/gatt_client.c", "src/ble/le_device_db_memory.c",
        "src/ble/le_device_db_tlv.c", "src/ble/sm.c",
    ]
    if isfile(join(btstack_dir, "src", "hci_event_builder.c")):
        ble_src.append("src/hci_event_builder.c")
    if isfile(join(btstack_dir, "src", "ble", "gatt-service", "hids_host.c")):
        ble_src += ["src/ble/gatt-service/hids_host.c", "src/ble/gatt_service_client.c"]
    else:
        ble_src.append("src/ble/gatt-service/hids_client.c")
    # pico_btstack_classic
    classic_src = [
        "src/classic/%s.c" % f for f in (
            "a2dp", "a2dp_sink", "a2dp_source", "avdtp", "avdtp_acceptor", "avdtp_initiator", "avdtp_sink",
            "avdtp_source", "avdtp_util", "avrcp", "avrcp_browsing", "avrcp_browsing_controller",
            "avrcp_browsing_target", "avrcp_controller", "avrcp_cover_art_client", "avrcp_media_item_iterator",
            "avrcp_target", "btstack_cvsd_plc", "btstack_link_key_db_tlv", "btstack_sbc_plc", "device_id_server",
            "gatt_sdp", "goep_client", "goep_server", "hfp", "hfp_ag", "hfp_gsm_model", "hfp_hf", "hfp_msbc",
            "hid_device", "hid_host", "hsp_ag", "hsp_hs", "obex_iterator", "obex_message_builder", "obex_parser",
            "obex_srm_client", "pan", "pbap_client", "rfcomm", "sdp_client", "sdp_client_rfcomm", "sdp_server",
            "sdp_util", "spp_server")
    ]
    # pico_btstack_bnep_lwip
    bnep_src = ["src/classic/bnep.c", "platform/lwip/bnep_lwip.c"]
    src = base_src + (ble_src if use_ble else []) + (classic_src if use_classic else []) \
        + (bnep_src if use_bnep_lwip else [])
    if use_bnep_lwip:
        # BTstack's small DHCP server for lwIP (3rd-party/lwip/dhcp-server), which its PAN examples use (in CMake,
        # pico-examples compiles it into the example). A library: only linked if the program uses it.
        dhcp_dir = join(btstack_dir, "3rd-party", "lwip", "dhcp-server")
        env.Append(CPPPATH=[dhcp_dir])
        env.Append(LIBS=[env.BuildLibrary(join("$BUILD_DIR", "BTstackDhcpServer"), dhcp_dir, "-<*> +<dhserver.c>")])
    env.BuildSources(
        join("$BUILD_DIR", "BTstack"),
        btstack_dir,
        "-<*> " + " ".join("+<%s>" % f for f in src if isfile(join(btstack_dir, f)))
    )
    if use_classic:
        # pico_btstack_sbc_encoder / _decoder (and _common), for A2DP and HFP: a library, so that they're only
        # linked if the program uses them
        sbc_src = ["src/classic/btstack_sbc_bluedroid.c", "src/classic/btstack_sbc_encoder_bluedroid.c",
                   "src/classic/btstack_sbc_decoder_bluedroid.c"]
        sbc_src += ["3rd-party/bluedroid/encoder/srce/%s.c" % f for f in (
            "sbc_analysis", "sbc_dct", "sbc_dct_coeffs", "sbc_enc_bit_alloc_mono", "sbc_enc_bit_alloc_ste",
            "sbc_enc_coeffs", "sbc_encoder", "sbc_packing")]
        sbc_src += ["3rd-party/bluedroid/decoder/srce/%s.c" % f for f in (
            "alloc", "bitalloc", "bitalloc-sbc", "bitstream-decode", "decoder-oina", "decoder-private",
            "decoder-sbc", "dequant", "framing", "framing-sbc", "oi_codec_version", "synthesis-sbc",
            "synthesis-dct8", "synthesis-8-generated")]
        env.Append(LIBS=[env.BuildLibrary(
            join("$BUILD_DIR", "BTstackSBC"),
            btstack_dir,
            "-<*> " + " ".join("+<%s>" % f for f in sbc_src if isfile(join(btstack_dir, f)))
        )])
    # pico_btstack_flash_bank, pico_btstack_run_loop_async_context and btstack_stdin_pico.c (pico_btstack_base)
    env.BuildSources(
        join("$BUILD_DIR", "PicoSDKBTstack"),
        join(FRAMEWORK_DIR, "src", "rp2_common", "pico_btstack"),
        "-<*> +<btstack_flash_bank.c> +<btstack_run_loop_async_context.c> +<btstack_stdin_pico.c>"
    )
    compile_gatt_files()

def build_freertos():
    # FreeRTOS, like linking FreeRTOS-Kernel(-Heap<N>|-Static) from the FreeRTOS-Kernel's RP2040 / RP2350 ports
    # in CMake. Enabled with board_build.picosdk.freertos = yes. The kernel is the framework-picosdk-freertos
    # package (Raspberry Pi's FreeRTOS-Kernel, which has the RP2350 ports). The project provides FreeRTOSConfig.h
    # in its include/ folder. board_build.picosdk.freertos_heap selects the heap: 1 to 5 (heap_<N>.c, default 4)
    # or "static" (FreeRTOS-Kernel-Static: no heap, static allocation, kernel-provided idle/timer task memory).
    if not use_freertos:
        return
    kernel_dir = platform.get_package_dir("framework-picosdk-freertos")
    if not kernel_dir or not isdir(kernel_dir):
        sys.stderr.write("FreeRTOS kernel package framework-picosdk-freertos is not installed\n")
        env.Exit(-1)
    port = "RP2350_RISC-V" if is_riscv else ("RP2350_ARM_NTZ" if is_rp2350 else "RP2040")
    # Upstream FreeRTOS has the RP2040 port in portable/ThirdParty/GCC and the RP2350 ports in the
    # FreeRTOS-Kernel-Community-Supported-Ports submodule; the old raspberrypi/FreeRTOS-Kernel fork has all in GCC.
    port_dir = next((d for d in (
        join(kernel_dir, "portable", "ThirdParty", "GCC", port),
        join(kernel_dir, "portable", "ThirdParty", "Community-Supported-Ports", "GCC", port),
    ) if isdir(d)), None)
    if not port_dir:
        sys.stderr.write("FreeRTOS port %s not found in %s\n" % (port, kernel_dir))
        env.Exit(-1)
    port_include = join(port_dir, "non_secure") if port == "RP2350_ARM_NTZ" else join(port_dir, "include")
    port_sources = {
        "RP2040": "-<*> +<port.c>",
        "RP2350_ARM_NTZ": "-<*> +<non_secure/port.c> +<non_secure/portasm.c>",
        "RP2350_RISC-V": "-<*> +<port.c> +<portASM.S>",
    }[port]
    env.AppendUnique(CPPPATH=[join(kernel_dir, "include"), port_include, "$PROJECT_INCLUDE_DIR"])
    env.Append(CPPDEFINES=[
        # the SDK includes this header in all its sources (e.g. to make pico_sync and pico_time FreeRTOS aware)
        ("PICO_CONFIG_RTOS_ADAPTER_HEADER", "freertos_sdk_config.h"),
        ("LIB_FREERTOS_KERNEL", 1),
        ("FREE_RTOS_KERNEL_SMP", 1),
        ("LIB_PICO_ASYNC_CONTEXT_FREERTOS", 1),
    ])
    heap = str(board.get("build.picosdk.freertos_heap", "4")).strip().lower()
    if heap == "static":
        env.Append(CPPDEFINES=[("configSUPPORT_STATIC_ALLOCATION", 1), ("configKERNEL_PROVIDED_STATIC_MEMORY", 1)])
        heap_filter = ""
    elif heap in ("1", "2", "3", "4", "5"):
        heap_filter = " +<portable/MemMang/heap_%s.c>" % heap
    else:
        sys.stderr.write("board_build.picosdk.freertos_heap: unknown value '%s', use 1 to 5 or static\n" % heap)
        env.Exit(-1)
    env.BuildSources(
        join("$BUILD_DIR", "FreeRTOSKernel"),
        kernel_dir,
        "-<*> +<croutine.c> +<event_groups.c> +<list.c> +<queue.c> +<stream_buffer.c> +<tasks.c> +<timers.c>"
        + heap_filter
    )
    env.BuildSources(join("$BUILD_DIR", "FreeRTOSPort"), port_dir, port_sources)
    # pico_async_context_freertos
    async_context_impls.add("freertos")

def build_async_context():
    # pico_async_context_base plus the implementations that are used (cyw43_arch, FreeRTOS)
    if not async_context_impls:
        return
    env.BuildSources(
        join("$BUILD_DIR", "PicoSDKAsyncContext"),
        join(FRAMEWORK_DIR, "src", "rp2_common", "pico_async_context"),
        "-<*> +<async_context_base.c> " + " ".join("+<async_context_%s.c>" % i for i in sorted(async_context_impls))
    )

def build_httpd_content():
    # Equivalent of pico_set_lwip_httpd_content(): board_build.picosdk.httpd_content = <folder> compiles all
    # files in that folder (relative to the project folder) into "pico_fsdata.inc" for lwIP's httpd,
    # used with #define HTTPD_FSDATA_FILE "pico_fsdata.inc" in lwipopts.h.
    content = board.get("build.picosdk.httpd_content", "")
    if not content:
        return
    content_dir = Path(env.subst("$PROJECT_DIR"), content)
    if not content_dir.is_dir():
        sys.stderr.write("board_build.picosdk.httpd_content: folder %s not found\n" % content_dir)
        env.Exit(-1)
    # makefsdata.py takes the content root from the first file, so list the top level files first
    files = sorted((f for f in content_dir.rglob("*") if f.is_file() and not f.name.startswith(".")),
                   key=lambda f: (len(f.relative_to(content_dir).parts), str(f)))
    if not files or len(files[0].relative_to(content_dir).parts) != 1:
        sys.stderr.write("board_build.picosdk.httpd_content: folder %s needs at least one file at its top level\n" % content_dir)
        env.Exit(-1)
    tool = join(FRAMEWORK_DIR, "src", "rp2_common", "pico_lwip", "tools", "makefsdata.py")
    out_dir = env.subst(join("$BUILD_DIR", "httpd_content"))
    env.Append(CPPPATH=[out_dir])
    return env.Command(
        join(out_dir, "pico_fsdata.inc"),
        [str(f) for f in files] + [tool],
        env.VerboseAction(
            '"$PYTHONEXE" "%s" -i %s -o "$TARGET"' % (tool, " ".join('"%s"' % f for f in files)),
            "Generating httpd content $TARGET")
    )

def build_cyw43_arch():
    # not needed for non-CYW43 boards
    if not is_cyw43_board:
        return
    # -D CYW43_LWIP=0 is what pico_cyw43_arch_none does: WiFi driver without lwIP (e.g. for BLE only)
    use_cyw43_lwip = get_define_value("CYW43_LWIP", "1") != "0"
    # BTstack with BLE (PIO_USE_BTSTACK_BLE), Bluetooth Classic (PIO_USE_BTSTACK_CLASSIC) and/or BNEP with lwIP
    # (PIO_USE_BTSTACK_BNEP_LWIP)
    use_bnep_lwip = "PIO_USE_BTSTACK_BNEP_LWIP" in cpp_defines
    use_btstack = any(f in cpp_defines for f in (
        "PIO_USE_BTSTACK_BLE", "PIO_USE_BTSTACK_CLASSIC", "PIO_USE_BTSTACK_BNEP_LWIP"))
    # lwIP for the WiFi driver, and/or for Bluetooth PAN (BNEP), also without WiFi (CYW43_LWIP=0, like
    # pico_btstack_bnep_lwip with pico_cyw43_arch_none / _threadsafe_background in CMake)
    use_lwip = use_cyw43_lwip or use_bnep_lwip
    env.Append(CPPPATH=[
        join(FRAMEWORK_DIR, "src", "rp2_common", "pico_cyw43_arch", "include"),
        join(FRAMEWORK_DIR, "src", "rp2_common", "pico_cyw43_driver", "include"),
        join(FRAMEWORK_DIR, "lib", "btstack", "src"),
        join(FRAMEWORK_DIR, "lib", "btstack", "platform", "embedded"),
        join(FRAMEWORK_DIR, "lib", "cyw43-driver", "src"),
        join(FRAMEWORK_DIR, "lib", "cyw43-driver", "firmware"),
        join(FRAMEWORK_DIR, "lib", "lwip", "src", "include"),
        # The project's include/ folder comes first, so that an lwipopts.h (and mbedtls_config.h) from the
        # project is used for the SDK / lwIP sources too, not only for the project's own sources.
        # PlatformIO itself only adds it to the environment that builds the project sources.
        "$PROJECT_INCLUDE_DIR",
        # fallback lwipopts.h if the project doesn't provide one
        join(FRAMEWORK_DIR, "lib", "btstack", "platform", "lwip", "port")
    ])
    # pico_cyw43_arch_(lwip_)threadsafe_background is the default. -D PICO_CYW43_ARCH_POLL=1 selects
    # pico_cyw43_arch_(lwip_)poll instead: no interrupts / background work, the program calls cyw43_arch_poll().
    # -D PICO_CYW43_ARCH_FREERTOS=1 selects pico_cyw43_arch_(lwip_)sys_freertos (needs FreeRTOS, see build_freertos()):
    # the driver and lwIP run in a FreeRTOS task, lwIP with NO_SYS=0 (set it in lwipopts.h).
    if get_define_value("PICO_CYW43_ARCH_POLL", "0") not in ("0", ""):
        arch_impl = "poll"
    elif get_define_value("PICO_CYW43_ARCH_FREERTOS", "0") not in ("0", ""):
        if not use_freertos:
            sys.stderr.write("PICO_CYW43_ARCH_FREERTOS needs FreeRTOS, set board_build.picosdk.freertos = yes\n")
            env.Exit(-1)
        arch_impl = "freertos"
        if use_cyw43_lwip:
            # like pico_cyw43_arch_lwip_sys_freertos: lwIP's errno values (sockets API with NO_SYS=0)
            env.Append(CPPDEFINES=[("LWIP_PROVIDE_ERRNO", 1)])
    else:
        arch_impl = "threadsafe_background"
        env.Append(CPPDEFINES=[("PICO_CYW43_ARCH_THREADSAFE_BACKGROUND", "1")])
    # build pico_cyw43_arch
    env.BuildSources(
        join("$BUILD_DIR", "PicoSDKCyw43Arch"),
        join(FRAMEWORK_DIR, "src", "rp2_common", "pico_cyw43_arch"),
        "-<*> +<cyw43_arch.c> +<cyw43_arch_%s.c>" % arch_impl
    )
    async_context_impls.add(arch_impl)
    # build pico_cyw43_driver, has .pio file
    comp_build_dir = join("$BUILD_DIR", "PicoSDKPicoCYW43Driver")
    comp_src_dir = join(FRAMEWORK_DIR, "src", "rp2_common", "pico_cyw43_driver")
    src_filter = "+<*.c> -<*.S> -<*.s>"
    if use_btstack:
        # cybt_shared_bus: the Bluetooth part of the WiFi chip's bus driver
        src_filter += " +<cybt_shared_bus/*.c>"
    else:
        # pico_btstack_cyw43 / pico_btstack_hci_transport_cyw43, only needed if btstack is on
        src_filter += " -<btstack_cyw43.c> -<btstack_hci_transport_cyw43.c> -<btstack_chipset_cyw43.c>"
    pio_headers = preprocess_pio_sources(comp_src_dir)
    c_nodes = env.BuildSources(comp_build_dir, comp_src_dir, src_filter)
    env.Depends(c_nodes, pio_headers)
    if use_btstack:
        build_btstack()

    # build lib/cyw43-driver, regularly.
    env.BuildSources(
        join("$BUILD_DIR", "Cyw43Driver"),
        join(FRAMEWORK_DIR, "lib", "cyw43-driver", "src"),
        "+<*> -<*.S> -<*.s> -<cyw43_spi.c>" # already provided by more specialized cyw43_bus_pio_spi.c
    )

    if not use_lwip:
        return

    # build rp2_common / pico_lwip: pico_lwip_nosys, or pico_lwip_freertos with lwIP's FreeRTOS sys_arch
    env.BuildSources(
        join("$BUILD_DIR", "PicoSDKLwip"),
        join(FRAMEWORK_DIR, "src", "rp2_common", "pico_lwip"),
        "-<*> +<lwip_freertos.c>" if arch_impl == "freertos" else "-<*> +<lwip_nosys.c>"
    )
    if arch_impl == "freertos":
        env.Append(CPPPATH=[join(FRAMEWORK_DIR, "lib", "lwip", "contrib", "ports", "freertos", "include")])
        env.BuildSources(
            join("$BUILD_DIR", "LwipContribFreeRTOS"),
            join(FRAMEWORK_DIR, "lib", "lwip", "contrib", "ports", "freertos"),
            "-<*> +<sys_arch.c>"
        )

    # build lib/lwip.
    lwip_src_filter = "-<*> +<api> +<core> +<port> +<netif/ethernet.c>"
    env.BuildSources(
        join("$BUILD_DIR", "Lwip"),
        join(FRAMEWORK_DIR, "lib", "lwip", "src"),
        lwip_src_filter
    )

    # The lwIP apps of pico_lwip_mqtt, _http, _sntp, _mdns, _netbios, _tftp, _smtp and _iperf. They go into
    # a library, so that only the apps the program actually uses get linked, as if linking that pico_lwip_<app>.
    # Each needs its options in lwipopts.h (e.g. LWIP_MDNS_RESPONDER, SNTP_SERVER_ADDRESS); an app that is
    # disabled in lwipopts.h compiles to nothing. The httpd content defaults to lwIP's example fsdata.c,
    # use -D HTTPD_FSDATA_FILE=\"my_fsdata.c\" (in the project's include/ folder) for your own.
    # (pico_lwip_snmp is not included; it needs more setup.)
    lwip_apps_filter = " ".join([
        "-<*>", "+<mqtt/mqtt.c>", "+<http/altcp_proxyconnect.c>", "+<http/fs.c>", "+<http/http_client.c>",
        "+<http/httpd.c>", "+<sntp/sntp.c>", "+<mdns/*.c>", "+<netbiosns/netbiosns.c>", "+<tftp/tftp.c>",
        "+<smtp/smtp.c>", "+<lwiperf/lwiperf.c>"])
    env.Append(CPPPATH=[join(FRAMEWORK_DIR, "lib", "lwip", "src", "apps", "http")])
    httpd_content = build_httpd_content()
    def build_lwip_apps():
        # altcp_proxyconnect.c (with LWIP_ALTCP) assigns a function pointer of the wrong type, which GCC >= 14 makes
        # an error. CMake only compiles it if the program links pico_lwip_http; here it's always built, so keep it a
        # warning. The library gets its own environment for that, cloned at the end, when all flags are set.
        apps_env = env.Clone()
        apps_env.Append(CFLAGS=["-Wno-error=incompatible-pointer-types"])
        lwip_apps = apps_env.BuildLibrary(
            join("$BUILD_DIR", "LwipApps"),
            join(FRAMEWORK_DIR, "lib", "lwip", "src", "apps"),
            lwip_apps_filter
        )
        if httpd_content:
            # fs.c includes it through the HTTPD_FSDATA_FILE macro, which SCons' include scanner can't follow
            env.Depends(lwip_apps[0].sources, httpd_content)
        env.Prepend(LIBS=[lwip_apps])
    deferred_builds.append(build_lwip_apps)


def build_mbedtls():
    # opt-in, like linking pico_mbedtls (and pico_lwip_mbedtls) in a CMake build.
    # The project has to provide a mbedtls_config.h, e.g. in its include/ folder.
    if "PIO_USE_MBEDTLS" not in cpp_defines:
        return
    mbedtls_dir = join(FRAMEWORK_DIR, "lib", "mbedtls")
    if isfile(join(FRAMEWORK_DIR, "src", "rp2_common", "pico_mbedtls", "include", "pico_mbedtls_config.h")):
        # SDK >= 2.0 with mbedtls 3.x: wrapper that includes the project's mbedtls_config.h
        mbedtls_config_file = "pico_mbedtls_config.h"
    else:
        mbedtls_config_file = "mbedtls_config.h"
    env.AppendUnique(CPPPATH=[
        "$PROJECT_INCLUDE_DIR",
        join(mbedtls_dir, "include"),
        join(mbedtls_dir, "library"),
        join(FRAMEWORK_DIR, "src", "rp2_common", "pico_mbedtls", "include"),
    ])
    env.Append(CPPDEFINES=[("MBEDTLS_CONFIG_FILE", "\\\"%s\\\"" % mbedtls_config_file)])
    # pico_mbedtls_crypto + pico_mbedtls_x509 + pico_mbedtls_tls: that's all of library/*.c
    env.BuildSources(
        join("$BUILD_DIR", "MbedTLS"),
        join(mbedtls_dir, "library"),
        "-<*> +<*.c>"
    )
    # pico_mbedtls: hardware entropy, time and (RP2350) SHA-256 acceleration glue
    env.BuildSources(
        join("$BUILD_DIR", "PicoSDKMbedTLS"),
        join(FRAMEWORK_DIR, "src", "rp2_common", "pico_mbedtls"),
        "-<*> +<pico_mbedtls.c>"
    )
    if not is_cyw43_board or get_define_value("CYW43_LWIP", "1") == "0":
        return
    # pico_lwip_mbedtls: TLS for lwIP's altcp API
    env.Append(CPPPATH=[join(FRAMEWORK_DIR, "lib", "lwip", "src", "apps", "altcp_tls")])
    env.BuildSources(
        join("$BUILD_DIR", "LwipAltcpTls"),
        join(FRAMEWORK_DIR, "lib", "lwip", "src", "apps", "altcp_tls"),
        "-<*> +<altcp_tls_mbedtls_mem.c>"
    )
    # lwIP's own altcp_tls_mbedtls.c doesn't support mbedtls 3.x, the SDK ships a patched one
    if isfile(join(FRAMEWORK_DIR, "src", "rp2_common", "pico_lwip", "altcp_tls_mbedtls.c")) \
            and isfile(join(mbedtls_dir, "library", "ssl_client.c")):
        env.BuildSources(
            join("$BUILD_DIR", "PicoSDKLwipMbedTLS"),
            join(FRAMEWORK_DIR, "src", "rp2_common", "pico_lwip"),
            "-<*> +<altcp_tls_mbedtls.c>"
        )
    else:
        env.BuildSources(
            join("$BUILD_DIR", "LwipAltcpTlsMbedTLS"),
            join(FRAMEWORK_DIR, "lib", "lwip", "src", "apps", "altcp_tls"),
            "-<*> +<altcp_tls_mbedtls.c>"
        )

configure_printf_impl()
use_freertos = str(board.get("build.picosdk.freertos", "no")).strip().lower() in ("yes", "true", "1", "on")
async_context_impls = set()
# libraries that need an own environment, built at the end, once all flags and defines are set
deferred_builds = []
build_freertos()
build_cyw43_arch()
build_async_context()
build_mbedtls()

# C++ options, like pico_cxx_options with the CMake variables PICO_CXX_ENABLE_EXCEPTIONS, PICO_CXX_ENABLE_RTTI
# and PICO_CXX_ENABLE_CXA_ATEXIT (all off by default), given as -D PICO_CXX_ENABLE_...=1 here.
def cxx_option(name):
    return get_define_value(name, "0") not in ("0", "")

cxx_exceptions = cxx_option("PICO_CXX_ENABLE_EXCEPTIONS")
cxx_off = []  # flags of _bare.py that an option turns off
if cxx_exceptions:
    cxx_off.append("-fno-exceptions")
    # newlib-nano's libstdc++ / libsupc++ are built without exception support (a throw ends in std::terminate()):
    # link the full newlib and libstdc++ instead, which is what a CMake build of the SDK always uses
    env.Replace(LINKFLAGS=[f for f in env.get("LINKFLAGS", []) if f != "--specs=nano.specs"])
    if is_riscv:
        # the .eh_frame unwind data doesn't end up in the image (with CMake builds of the SDK too): a throw hangs
        print("[WARN] C++ exceptions don't work on RISC-V with the Pico SDK (a throw hangs), only on Arm.")
else:
    env.Append(CXXFLAGS=["-fno-unwind-tables"])
    if get_define_value("PICO_CXX_ENABLE_EXCEPTIONS") is None:
        flags.append(("PICO_CXX_ENABLE_EXCEPTIONS", 0))
if cxx_option("PICO_CXX_ENABLE_RTTI"):
    cxx_off.append("-fno-rtti")
if not cxx_option("PICO_CXX_ENABLE_CXA_ATEXIT"):
    # static destructors aren't registered with __cxa_atexit (they never run on a device that doesn't exit)
    env.Append(CXXFLAGS=["-fno-use-cxa-atexit"])
env.Replace(CXXFLAGS=[f for f in env.get("CXXFLAGS", []) if f not in cxx_off])
env.Append(CPPDEFINES=flags)


def parse_size(expr, origin):
    # same format as the filesystem size: <number>[B|K|KB|M|MB], case-insensitive, e.g. 8388608, 8M, 0.5MB
    m = re.fullmatch(r"((?:[0-9]*[.])?[0-9]+)(b|k|kb|m|mb)?", str(expr).strip(), re.IGNORECASE)
    if not m:
        sys.stderr.write("Could not parse PSRAM size '%s' (from %s), expected e.g. 8388608, 8M or 8192K\n" % (expr, origin))
        env.Exit(-1)
    factor = {"": 1, "b": 1, "k": 1024, "kb": 1024, "m": 1024 * 1024, "mb": 1024 * 1024}[(m.group(2) or "").lower()]
    return int(float(m.group(1)) * factor)

def get_psram_region_size():
    # Size of the linker's PSRAM region (CMake: PICO_PSRAM_SIZE_BYTES, 0 = no region).
    # 1. -D PICO_PSRAM_SIZE_BYTES=<bytes>, like pico_override_psram_size() in CMake
    value = get_define_value("PICO_PSRAM_SIZE_BYTES")
    if value is not None:
        return parse_size(value, "PICO_PSRAM_SIZE_BYTES")
    # 2. the board's upload.psram_length (board JSON, or board_upload.psram_length in the platformio.ini).
    #    Only if the SDK board header tells the SDK how to start the PSRAM (chip select pin, or auto-detection);
    #    otherwise variables placed in PSRAM would fault on first access.
    size = parse_size(board.get("upload.psram_length", "0"), "upload.psram_length")
    if not size:
        return 0
    header = Path(join(FRAMEWORK_DIR, "src", "boards", "include", "boards", rp2_board_header)).read_text(errors="replace")
    if not re.search(r"\bPICO_PSRAM_CS_PIN\b|\bPICO_AUTO_DETECT_PSRAM\w*", header + " " + " ".join(str(d) for d in cpp_defines)):
        print("[WARN] board has %d kB PSRAM, but board header %s doesn't define PICO_PSRAM_CS_PIN; no PSRAM region. "
              "Add e.g. -D PICO_PSRAM_CS_PIN=47 to the build_flags to use it." % (size // 1024, rp2_board_header))
        return 0
    # PICO_PSRAM_SIZE_BYTES also tells the SDK the size (board headers only set it if not already defined)
    env.Append(CPPDEFINES=[("PICO_PSRAM_SIZE_BYTES", str(size))])
    return size

# configure linker script: memmap_<binary type>.ld, or the project's own board_build.ldscript
custom_ldscript = board.get("build.ldscript", "")
# this will want a file called pico_flash_region.ld:
flash_region = "FLASH(rx) : ORIGIN = 0x10000000, LENGTH = %s\n" % str(board.get("upload.maximum_size"))
Path(join(genned_dir, "pico_flash_region.ld")).write_text(flash_region)

# SDK >= 2.3.0 moved the linker scripts to src/<mcu>/pico_platform and split them into
# INCLUDE'd fragments, found via the linker search path. Older SDKs have a monolithic script in pico_crt0.
new_memmap = join(FRAMEWORK_DIR, "src", mcu, "pico_platform", "memmap_default.ld")
if isfile(new_memmap):
    # pico_standard_link generates this one too, sized by PICO_PSRAM_SIZE_BYTES (0 = no PSRAM region).
    psram_size = get_psram_region_size() if is_rp2350 else 0
    if psram_size:
        print("PSRAM region: %d kB" % (psram_size // 1024))
    Path(join(genned_dir, "pico_psram_region.ld")).write_text(
        "PSRAM(rwx) : ORIGIN = 0x11000000, LENGTH = %d\n" % psram_size)
    # Same search order as pico_standard_link: platform fragments first (they override the common ones),
    # then the common fragments, then the generated region files (already in LIBPATH).
    env.Prepend(LIBPATH=[
        join(FRAMEWORK_DIR, "src", mcu, "pico_platform", "script_include"),
        join(FRAMEWORK_DIR, "src", "rp2_common", "pico_standard_link", "script_include"),
    ])
    env.Prepend(LIBPATH=[join(FRAMEWORK_DIR, "src", mcu, "pico_platform")])
    if custom_ldscript:
        # The project's own script (CMake: pico_set_linker_script). To build on the SDK's fragments, it
        # starts with INCLUDE "default_locations.ld" and then e.g. INCLUDE "memmap_default.incl".
        print("Linker script: %s" % custom_ldscript)
    else:
        # CMake passes default_locations.ld as an extra --script before the memmap. PlatformIO always puts
        # -T <LDSCRIPT_PATH> first, so use a wrapper script that includes both in the right order.
        Path(join(genned_dir, "memmap_pio.ld")).write_text(
            "/* Generated by PlatformIO */\nINCLUDE \"default_locations.ld\"\nINCLUDE \"memmap_%s.ld\"\n" % binary_type
        )
        env.Replace(LDSCRIPT_PATH=join(genned_dir, "memmap_pio.ld"))
elif custom_ldscript:
    print("Linker script: %s" % custom_ldscript)
else:
    old_memmap = join(FRAMEWORK_DIR, "src", "rp2_common", "pico_crt0", mcu, "memmap_%s.ld" % binary_type)
    if not isfile(old_memmap):
        sys.stderr.write("Error: binary type %s is not supported by this SDK version\n" % binary_type)
        env.Exit(1)
    env.Replace(LDSCRIPT_PATH=old_memmap)

# build base files
# system_RP2040.c
# env.BuildSources(
#     join("$BUILD_DIR", "PicoSDK"),
#     join(FRAMEWORK_DIR, "src", "rp2_common", "cmsis", "stub", "CMSIS", "Device", "RP2040", "Source")
# )
def build_boot2():
    # boot2 (flash second stage bootloader), linked into flash binaries like bs2_default in CMake
    pad_script = join(FRAMEWORK_DIR, "src", mcu, "boot_stage2", "pad_checksum")
    pad_args = ["-s 0xffffffff"]
    if is_rp2350:
        if isfile(join(FRAMEWORK_DIR, "src", mcu, "boot_stage2", "pad")):
            # SDK >= 2.3.0: RP2350 boot2 is only padded, not checksummed; no seed or arch arguments.
            pad_script = join(FRAMEWORK_DIR, "src", mcu, "boot_stage2", "pad")
            pad_args = []
        else:
            pad_args.append("-a riscv" if is_riscv else "-a arm")
    # the RP2040 version of pad_checksum doesn't take an "-a" argument at all.

    # boot2 is standalone code (its own target in CMake): no RTOS adapter header for it. The defines are
    # expanded by SCons ($_CPPDEFFLAGS), so they're quoted for the shell like in every other compile command
    # (e.g. values with parentheses or quotes).
    boot2_env = env.Clone()
    boot2_env.Replace(CPPDEFINES=[
        x for x in env["CPPDEFINES"]
        if not (isinstance(x, (tuple, list)) and x[0] == "PICO_CONFIG_RTOS_ADAPTER_HEADER")
    ])
    gen_boot2_cmd = boot2_env.Command(
        join("$BUILD_DIR", "boot2.S"),  # $TARGET
        join(FRAMEWORK_DIR, "src", mcu, "boot_stage2", "compile_time_choice.S"),  # $SOURCE
        env.VerboseAction(" ".join([
            "$CC",
            "$ASPPFLAGS",
            #"$ASFLAGS",
            #"$CCFLAGS",
            "$_CPPDEFFLAGS",
        ] + [
            "-I\"%s\"" % join(FRAMEWORK_DIR, "src", mcu, "boot_stage2", "asminclude"),
            "-I\"%s\"" % join(FRAMEWORK_DIR, "src", mcu, "boot_stage2", "include"),
            "-I\"%s\"" % join(FRAMEWORK_DIR, "src", "common", "pico_base_headers", "include"),
            "-I\"%s\"" % join(FRAMEWORK_DIR, "generated"),
            "-I\"%s\"" % join("$PROJECT_BUILD_DIR", "$PIOENV", "generated"),
            "-I\"%s\"" % join(rp2_variant_dir, "pico_platform", "include"),
            "-I\"%s\"" % join(FRAMEWORK_DIR, "src", "rp2_common", "pico_platform_compiler", "include"),
            "-I\"%s\"" % join(FRAMEWORK_DIR, "src", "rp2_common", "hardware_hazard3", "include"),
            "-I\"%s\"" % join(rp2_variant_dir, "hardware_regs", "include"),
            "-I\"%s\"" % join(FRAMEWORK_DIR, "src", "rp2_common", "pico_platform_common", "include"),
            "-I\"%s\"" % join(FRAMEWORK_DIR, "src", "rp2_common", "pico_platform_sections", "include"),
            "-I\"%s\"" % join(FRAMEWORK_DIR, "src", "rp2_common", "pico_platform_panic", "include"),
            "-o",
            "\"%s\"" % join("$BUILD_DIR", "boot2.elf"),
            "-nostdlib",
            "--specs=nosys.specs",
            "-nostartfiles",
            "-Wl,-T,\"%s\"" % join(FRAMEWORK_DIR, "src", mcu, "boot_stage2", "boot_stage2.ld"),
            "$SOURCE"
        ] + [ " && "] + [
            "$OBJCOPY",
            "-Obinary",
            "\"%s\"" % join("$BUILD_DIR", "boot2.elf"),
            "\"%s\"" % join("$BUILD_DIR", "boot2.bin")
        ] + [ " && "] + [
            "$PYTHONEXE",
            "\"%s\"" % pad_script,
        ] + pad_args + [
            # (quoted: the project's path can contain spaces)
            "\"%s\"" % join("$BUILD_DIR", "boot2.bin"),
            "\"%s\"" % join("$BUILD_DIR", "boot2.S"),
        ]), "Generating boot2 $BUILD_DIR/boot2.S")
    )
    env.Depends("$BUILD_DIR/${PROGNAME}.elf", gen_boot2_cmd)
    env.Append(LINKFLAGS=["\"$BUILD_DIR/boot2.S\""])  # (quoted: the project's path can contain spaces)


if not is_no_flash:
    build_boot2()

# default compontents
default_common_rp2_components = [
    ("hardware_adc", "+<*>"),
    ("hardware_boot_lock", "+<*>"),
    ("hardware_clocks", "+<*>"),
    ("hardware_dma", "+<*>"),
    ("hardware_flash", "+<*>"),
    ("hardware_gpio", "+<*>"),
    ("hardware_i2c", "+<*>"),
    ("hardware_interp", "+<*>"),
    ("hardware_irq", "+<*>"),
    ("hardware_pio", "+<*>"),
    ("hardware_pll", "+<*>"),
    ("hardware_pwm", "+<*>"),
    ("hardware_rcp", "+<*>"),
    ("hardware_resets", "+<*>"),
    ("hardware_spi", "+<*>"),
    ("hardware_sync_spin_lock", "+<*>"),
    ("hardware_sync", "+<*>"),
    ("hardware_ticks", "+<*>"),
    ("hardware_timer", "+<*>"),
    ("hardware_uart", "+<*>"),
    ("hardware_vreg", "+<*>"),
    ("hardware_watchdog", "+<*>"),
    ("hardware_xip_cache", "+<*>"),
    ("hardware_xosc", "+<*>"),
    ("pico_aon_timer", "+<*>"),
    ("pico_atomic", "+<*>"),
    ("pico_bootrom", "+<*>"),
    ("pico_bootsel_via_double_reset", "+<*>"),
    # cxa_guard.c (thread-safe C++ static init) only exists in SDK >= 2.3.0; the filter ignores it otherwise
    ("pico_clib_interface", "-<*> +<newlib_interface.c> +<cxa_guard.c>"),
    ("pico_flash", "+<*>"),
    ("pico_i2c_slave", "+<*>"),
    ("pico_multicore", "+<*>"),
    ("pico_platform_panic", "+<*>"),
    ("pico_rand", "+<*>"),
    ("pico_runtime_init", "+<*>"),
    ("pico_runtime", "+<*>"),
    ("pico_status_led", "+<*>"),
    ("pico_stdio", "+<*>"),
    ("pico_stdlib", "+<*>"),
    ("pico_standard_binary_info", "+<*>"),
    ("pico_unique_id", "+<*>"),
]

if use_pico_malloc:
    default_common_rp2_components.append(("pico_malloc", "+<*>"))
    env.Append(LINKFLAGS=[
        "-Wl,--wrap=malloc",
        "-Wl,--wrap=calloc",
        "-Wl,--wrap=realloc",
        "-Wl,--wrap=free",
    ])

# ---- runtime support libraries, linked by pico_runtime in a CMake build ----
# Each has an implementation that can be chosen with -D PIO_DEFAULT_<LIB>_IMPL=<impl>, like PICO_DEFAULT_<LIB>_IMPL.
# "pico" (default) uses the SDK's optimized versions (RP2040 bootrom routines, RP2350 VFP / double coprocessor (DCP),
# Hazard3 assembly), "compiler" uses the compiler's libgcc / C library versions.
is_rp2040 = not is_rp2350

def wrap_functions(names):
    env.Append(LINKFLAGS=["-Wl,--wrap=%s" % n for n in names])

def select_impl(lib, allowed):
    impl = get_define_value("PIO_DEFAULT_%s_IMPL" % lib.upper(), "pico")
    if impl == "auto":
        impl = "pico"
    if impl not in allowed:
        sys.stderr.write("Unsupported PIO_DEFAULT_%s_IMPL '%s' for %s (supported: %s)\n" % (
            lib.upper(), impl, board.get("build.mcu"), ", ".join(allowed)))
        env.Exit(-1)
    return impl

def add_runtime_lib(name, src_filter, impl_define=None):
    default_common_rp2_components.append((name, src_filter))
    if impl_define:
        env.Append(CPPDEFINES=[(impl_define, 1)])

float_aeabi_arith = ["__aeabi_fadd", "__aeabi_fdiv", "__aeabi_fmul", "__aeabi_frsub", "__aeabi_fsub"]
float_aeabi_cmp = ["__aeabi_cfcmpeq", "__aeabi_cfrcmple", "__aeabi_cfcmple", "__aeabi_fcmpeq", "__aeabi_fcmplt",
                   "__aeabi_fcmple", "__aeabi_fcmpge", "__aeabi_fcmpgt", "__aeabi_fcmpun"]
float_aeabi_conv32 = ["__aeabi_i2f", "__aeabi_ui2f", "__aeabi_f2iz", "__aeabi_f2uiz"]
float_aeabi_conv64 = ["__aeabi_l2f", "__aeabi_ul2f", "__aeabi_f2lz", "__aeabi_f2ulz"]
float_aeabi_conv_double = ["__aeabi_f2d"]
float_sci = ["cosf", "sinf", "tanf", "atan2f", "expf", "logf", "sincosf"]
float_sci_extra = ["ldexpf", "copysignf", "truncf", "floorf", "ceilf", "roundf", "asinf", "acosf", "atanf", "sinhf",
                   "coshf", "tanhf", "asinhf", "acoshf", "atanhf", "exp2f", "log2f", "exp10f", "log10f", "powf",
                   "powintf", "hypotf", "cbrtf", "fmodf", "dremf", "remainderf", "remquof", "expm1f", "log1pf"]
float_all = (float_aeabi_arith + float_aeabi_cmp + float_aeabi_conv32 + float_aeabi_conv64 + float_aeabi_conv_double
             + ["sqrtf"] + float_sci + float_sci_extra + ["fmaf"])
double_all = [
    "__aeabi_dadd", "__aeabi_ddiv", "__aeabi_dmul", "__aeabi_drsub", "__aeabi_dsub",
    "__aeabi_cdcmpeq", "__aeabi_cdrcmple", "__aeabi_cdcmple", "__aeabi_dcmpeq", "__aeabi_dcmplt", "__aeabi_dcmple",
    "__aeabi_dcmpge", "__aeabi_dcmpgt", "__aeabi_dcmpun",
    "__aeabi_i2d", "__aeabi_ui2d", "__aeabi_d2iz", "__aeabi_d2uiz",
    "__aeabi_l2d", "__aeabi_ul2d", "__aeabi_d2lz", "__aeabi_d2ulz", "__aeabi_d2f",
    "sqrt", "cos", "sin", "tan", "atan2", "exp", "log", "sincos",
    "ldexp", "copysign", "trunc", "floor", "ceil", "round", "asin", "acos", "atan", "sinh", "cosh", "tanh", "asinh",
    "acosh", "atanh", "exp2", "log2", "exp10", "log10", "pow", "powint", "hypot", "cbrt", "fmod", "drem",
    "remainder", "remquo", "expm1", "log1p", "fma",
]

# pico_float
if is_riscv:
    float_impl = select_impl("float", ["pico", "compiler", "none"])
else:
    # no "none" on RP2350 Arm: the hard float ABI uses the FPU directly
    float_impl = select_impl("float", ["pico", "compiler"] + (["none"] if is_rp2040 else []))
if float_impl == "pico":
    if is_rp2040:
        add_runtime_lib("pico_float", "-<*> +<float_aeabi_rp2040.S> +<float_init_rom_rp2040.c> +<float_math.c> "
                        "+<float_v1_rom_shim_rp2040.S>", "LIB_PICO_FLOAT_PICO")
        wrap_functions(float_all)
    elif not is_riscv:
        # pico_float_pico_vfp: arithmetic, compares, 32-bit conversions, sqrtf and fmaf are VFP instructions
        add_runtime_lib("pico_float", "-<*> +<float_math.c> +<float_conv32_vfp.S> +<float_common_m33.S> "
                        "+<float_sci_m33_vfp.S>", "LIB_PICO_FLOAT_PICO")
        env.Append(CPPDEFINES=[("LIB_PICO_FLOAT_PICO_VFP", 1)], CCFLAGS=["-fno-math-errno"])
        wrap_functions(float_aeabi_conv64 + float_sci + float_sci_extra)
    else:
        # Hazard3: provides the libgcc soft float functions directly, no wrapping
        add_runtime_lib("pico_float", "-<*> +<float_single_hazard3.S>", "LIB_PICO_FLOAT_PICO")
elif float_impl == "none":
    add_runtime_lib("pico_float", "-<*> +<float_none.S>", "LIB_PICO_FLOAT_NONE")
    wrap_functions(float_all)
else:
    env.Append(CPPDEFINES=[("LIB_PICO_FLOAT", 1), ("LIB_PICO_FLOAT_COMPILER", 1)])

# pico_double (the SDK has no optimized double implementation for RISC-V, so "pico" means "compiler" there)
double_impl = select_impl("double", ["pico", "compiler", "none"])
if double_impl == "pico" and is_riscv:
    double_impl = "compiler"
if double_impl == "pico":
    if is_rp2040:
        add_runtime_lib("pico_double", "-<*> +<double_aeabi_rp2040.S> +<double_init_rom_rp2040.c> +<double_math.c> "
                        "+<double_v1_rom_shim_rp2040.S>", "LIB_PICO_DOUBLE_PICO")
    else:
        add_runtime_lib("pico_double", "-<*> +<double_math.c> +<double_aeabi_dcp.S> +<double_fma_dcp.S> "
                        "+<double_sci_m33.S> +<double_conv_m33.S>", "LIB_PICO_DOUBLE_PICO")
        env.Append(CPPDEFINES=[("LIB_PICO_DOUBLE_PICO_DCP", 1)])
    wrap_functions(double_all)
elif double_impl == "none":
    add_runtime_lib("pico_double", "-<*> +<double_none.S>", "LIB_PICO_DOUBLE_NONE")
    # printing floats/doubles won't work, so save the space
    env.Append(CPPDEFINES=[("PICO_PRINTF_SUPPORT_FLOAT", 0)])
    wrap_functions(double_all)
else:
    env.Append(CPPDEFINES=[("LIB_PICO_DOUBLE", 1), ("LIB_PICO_DOUBLE_COMPILER", 1)])

# pico_divider (+ hardware_divider): RP2040 has a memory-mapped hardware divider, RP2350 has divide instructions
divider_impl = select_impl("divider", ["pico", "hardware", "compiler"] if is_rp2040 else ["pico", "compiler"])
if is_rp2040:
    add_runtime_lib("hardware_divider", "-<*> +<divider.c>")
    default_common_rp2_components.append(("hardware_divider", "-<*> +<divider.S>", "_asm"))
if is_rp2040 and divider_impl in ("pico", "hardware"):
    add_runtime_lib("pico_divider", "-<*> +<divider_hardware.S>", "LIB_PICO_DIVIDER_HARDWARE")
    wrap_functions(["__aeabi_idiv", "__aeabi_idivmod", "__aeabi_ldivmod",
                    "__aeabi_uidiv", "__aeabi_uidivmod", "__aeabi_uldivmod"])
else:
    add_runtime_lib("pico_divider", "-<*> +<divider_compiler.c>", "LIB_PICO_DIVIDER_COMPILER")

# pico_int64_ops: RP2040 only
int64_ops_impl = select_impl("int64_ops", ["pico", "compiler"])
if is_rp2040 and int64_ops_impl == "pico":
    add_runtime_lib("pico_int64_ops", "-<*> +<pico_int64_ops_aeabi.S>", "LIB_PICO_INT64_OPS_PICO")
    wrap_functions(["__aeabi_lmul"])
else:
    env.Append(CPPDEFINES=[("LIB_PICO_INT64_OPS", 1), ("LIB_PICO_INT64_OPS_COMPILER", 1)])

# pico_bit_ops
bit_ops_impl = select_impl("bit_ops", ["pico", "compiler"])
if bit_ops_impl == "pico":
    add_runtime_lib("pico_bit_ops", "-<*> +<bit_ops_aeabi.S>", "LIB_PICO_BIT_OPS_PICO")
    if is_rp2040:
        wrap_functions(["__clzdi2", "__ctzsi2", "__popcountsi2", "__popcountdi2", "__clz", "__clzl", "__clzsi2",
                        "__clzll"])
    wrap_functions(["__ctzdi2"])
else:
    env.Append(CPPDEFINES=[("LIB_PICO_BIT_OPS", 1), ("LIB_PICO_BIT_OPS_COMPILER", 1)])

# pico_mem_ops: RP2040 only (bootrom memcpy/memset)
mem_ops_impl = select_impl("mem_ops", ["pico", "compiler"])
if is_rp2040 and mem_ops_impl == "pico":
    add_runtime_lib("pico_mem_ops", "-<*> +<mem_ops_aeabi.S>", "LIB_PICO_MEM_OPS_PICO")
    wrap_functions(["memcpy", "memset", "__aeabi_memcpy", "__aeabi_memset", "__aeabi_memcpy4", "__aeabi_memset4",
                    "__aeabi_memcpy8", "__aeabi_memset8"])
else:
    env.Append(CPPDEFINES=[("LIB_PICO_MEM_OPS", 1), ("LIB_PICO_MEM_OPS_COMPILER", 1)])

# pico_cxx_options: plain malloc/free based operator new/delete when C++ exceptions are off (see the C++ options
# above), and pico_platform_common (linked by pico_platform)
default_common_rp2_components.extend([
    ("pico_cxx_options", "-<*> +<new_delete.cpp>"),
    ("pico_platform_common", "+<*>"),
])

# Libraries that are not linked by default in CMake but were impossible to use here (sources never compiled).
# Compiling them is harmless: unused functions are removed by --gc-sections.
default_common_rp2_components.extend([
    ("hardware_rosc", "+<*>"),
    ("pico_low_power", "-<*> +<low_power.c>"),
])
if is_riscv:
    # hardware_exception replaces crt0's machine exception handler with its own table on RISC-V.
    # Only included when requested, as that's a global change.
    if "PIO_USE_HARDWARE_EXCEPTION" in cpp_defines:
        default_common_rp2_components.append(("hardware_exception", "+<*>"))
        env.Append(CPPDEFINES=[("PICO_CRT0_NO_ISR_RISCV_MACHINE_EXCEPTION", 1)])
else:
    default_common_rp2_components.append(("hardware_exception", "-<*> +<exception.c>"))
if is_rp2350:
    default_common_rp2_components.append(("hardware_psram", "+<*>"))

# printf implementation, like pico_printf / pico_stdio in a CMake build. Default "pico" (pico_printf_pico): the SDK's
# own printf with float support, output through pico_stdio. "compiler" keeps the C library's printf (newlib-nano, no %f).
if printf_impl == "pico":
    default_common_rp2_components.append(("pico_printf", "-<*> +<printf.c>"))
    env.Append(
        CPPDEFINES=[("LIB_PICO_PRINTF_PICO", 1)],
        LINKFLAGS=["-Wl,--wrap=%s" % f for f in (
            "sprintf", "snprintf", "vsnprintf",                   # pico_printf
            "printf", "vprintf", "puts", "putchar", "getchar",    # pico_stdio
        )]
    )
elif printf_impl == "compiler":
    env.Append(CPPDEFINES=[("LIB_PICO_PRINTF_COMPILER", 1)])
elif printf_impl == "none":
    # pico_printf_none: no printf code at all, calling a printf function panics. puts() etc. still work.
    default_common_rp2_components.append(("pico_printf", "-<*> +<printf_none.S>"))
    env.Append(
        CPPDEFINES=[("LIB_PICO_PRINTF_NONE", 1)],
        LINKFLAGS=["-Wl,--wrap=%s" % f for f in (
            "sprintf", "snprintf", "vsnprintf", "printf",         # pico_printf_none
            "vprintf", "puts", "putchar", "getchar",              # pico_stdio
        )]
    )
else:
    sys.stderr.write("Unsupported PIO_DEFAULT_PRINTF_IMPL '%s' (supported: pico, compiler, none)\n" % printf_impl)
    env.Exit(-1)

# SDK >= 2.3.0: pico_runtime links pico_thread_local (default implementation: per_thread)
if isdir(join(FRAMEWORK_DIR, "src", "rp2_common", "pico_thread_local")):
    default_common_rp2_components.append(("pico_thread_local", "+<*>"))
    if not any(str(d).startswith("PICO_THREAD_LOCAL_MODE_") for d in cpp_defines):
        env.Append(CPPDEFINES=[("PICO_THREAD_LOCAL_MODE_PER_THREAD", 1)])

# multiple stdio implementations can be on at the same time!
if "LIB_PICO_STDIO_USB" in flags:
    default_common_rp2_components.append(("pico_stdio_usb", "+<*>"))
    # SDK >= 2.3.0 moved the USB reset interface out of pico_stdio_usb
    if isdir(join(FRAMEWORK_DIR, "src", "rp2_common", "pico_usb_reset")):
        default_common_rp2_components.append(("pico_usb_reset", "+<*>"))
if "LIB_PICO_STDIO_UART" in flags:
    default_common_rp2_components.append(("pico_stdio_uart", "+<*>"))
if "LIB_PICO_STDIO_SEMIHOSTING" in flags:
    default_common_rp2_components.append(("pico_stdio_semihosting", "+<*>"))
if "LIB_PICO_STDIO_RTT" in flags:
    default_common_rp2_components.append(("pico_stdio_rtt", "+<*>"))

if is_rp2350:
    default_common_rp2_components.extend(
        [
            ("hardware_powman", "+<*>"),
            ("hardware_sha256", "+<*>"),
            ("pico_sha256", "+<*>"),
        ]
    )
    env.Append(
        CPPPATH=[
            join(FRAMEWORK_DIR, "src", "rp2_common", "hardware_powman", "include"),
            join(FRAMEWORK_DIR, "src", "rp2_common", "hardware_sha256", "include"),
            join(FRAMEWORK_DIR, "src", "rp2_common", "pico_sha256", "include"),
        
    ])
else:
    default_common_rp2_components.extend(
        [
            ("hardware_rtc", "+<*>"),
        ]
    )
    env.Append(
        CPPPATH=[
            join(FRAMEWORK_DIR, "src", "rp2_common", "hardware_rtc", "include"),        
    ])

default_common_components = [
    ("pico_time", "+<*>"),
    ("pico_util", "+<*>"),
    ("pico_sync", "+<*>"),
    ("hardware_claim", "+<*>"),
]

# Like pico_add_library() in a CMake build, every SDK library that is part of the build gets a global
# LIB_<LIBRARY>=1 define. The SDK uses these to detect which other libraries are present, e.g.
# LIB_PICO_MULTICORE makes flash_safe_execute() pause the other core and pico_malloc take a mutex.
# Libraries created with NOFLAG in CMake don't get one.
# LIB_TINYUSB_DEVICE / LIB_TINYUSB_HOST are only set if the program uses TinyUSB itself (see build_tinyusb()).
lib_defines_noflag = {"pico_thread_local"}
# components that don't exist in the installed SDK version (e.g. added in 2.3.0) are skipped
default_common_rp2_components = [
    e for e in default_common_rp2_components if isdir(join(FRAMEWORK_DIR, "src", "rp2_common", e[0]))
]
lib_defines = []
for e in default_common_rp2_components + default_common_components:
    if e[0] not in lib_defines_noflag and e[0] not in lib_defines:
        lib_defines.append(e[0])
if not use_multicore:
    # pico_multicore is still compiled (for API compatibility), but the SDK treats the build as single-core.
    lib_defines.remove("pico_multicore")
lib_flags = []
for lib in lib_defines:
    name = "LIB_" + lib.upper()
    # don't duplicate or override what's already defined (e.g. LIB_PICO_STDIO_USB, or user build_flags)
    if name not in cpp_defines and name not in flags:
        lib_flags.append((name, 1))
env.Append(CPPDEFINES=lib_flags)

env.BuildSources(
    join("$BUILD_DIR", "PicoSDKPlatform"),
    join(FRAMEWORK_DIR, "src", mcu, "pico_platform"),
    "-<*> +<*.c>"
)

# entries are (component, src_filter) or (component, src_filter, build_dir_suffix), the latter for components
# whose sources must go to separate build folders (e.g. divider.S and divider.c would both become divider.o)
for entry in default_common_rp2_components:
    component, src_filter = entry[0], entry[1]
    comp_src_dir = join(FRAMEWORK_DIR, "src", "rp2_common", component)
    comp_build_dir = join("$BUILD_DIR", "PicoSDK%s%s" % (component, entry[2] if len(entry) > 2 else ""))

    pio_headers = preprocess_pio_sources(comp_src_dir)
    c_nodes = env.BuildSources(comp_build_dir, comp_src_dir, src_filter)

    if pio_headers:
        env.Depends(c_nodes, pio_headers)

pico_crt0 = "crt0_riscv.S" if is_riscv else "crt0.S"
env.BuildSources(
    join("$BUILD_DIR", "PicoSDKCRT0"),
    join(FRAMEWORK_DIR, "src", "rp2_common", "pico_crt0"),
    "-<*> +<%s>" % pico_crt0
)

for component, src_filter in default_common_components:
    env.BuildSources(
        join("$BUILD_DIR", "PicoSDKCommon%s" % component),
        join(FRAMEWORK_DIR, "src", "common", component),
        src_filter
    )

# ---- picotool post-processing, like picotool_postprocess_binary() and pico_add_uf2_output() in CMake ----
#   board_build.picosdk.partition_table = <file>.json   pico_embed_pt_in_binary(): embed a partition table
#   board_build.picosdk.hash = yes                      pico_hash_binary(): add a SHA-256 hash of the image
#   board_build.picosdk.sign_key = <file>.pem           pico_sign_binary(): sign the image (secp256k1 key);
#                                                       writes <program>.otp.json with the key's hash for the OTP
#   board_build.picosdk.otp_file = <file>.json          pico_set_otp_key_output_file()
#   board_build.picosdk.version = <major>.<minor>       pico_set_binary_version() (with rollback: in the seal)
#   board_build.picosdk.rollback = <version> [<rows>]   rollback version (and OTP rows), needs a signed binary
#   board_build.picosdk.clear_sram = yes                pico_load_map_clear_sram()
#   board_build.picosdk.load_map = yes                  pico_ensure_load_map()
#   board_build.picosdk.uf2_family = <family>           pico_set_uf2_family()
#   board_build.picosdk.uf2_package_addr = <address>    pico_package_uf2_output()
#   board_build.picosdk.allow_example_keys = yes        PICO_ALLOW_EXAMPLE_KEYS
def picotool_postprocessing():
    def opt(name, default=""):
        return str(board.get("build.picosdk.%s" % name, default)).strip()

    def yes(name):
        return opt(name, "no").lower() in ("yes", "true", "1", "on")

    def project_file(name):
        value = opt(name)
        if not value:
            return ""
        path = value if Path(value).is_absolute() else join(env.subst("$PROJECT_DIR"), value)
        if not isfile(path):
            sys.stderr.write("Error: board_build.picosdk.%s: file %s not found\n" % (name, path))
            env.Exit(1)
        return path

    picotool = join(platform.get_package_dir("tool-picotool-rp2040-earlephilhower") or "", "picotool")
    pt_file = project_file("partition_table")
    sign_key = project_file("sign_key")
    otp_file = opt("otp_file")
    if otp_file and not Path(otp_file).is_absolute():
        otp_file = join(env.subst("$PROJECT_DIR"), otp_file)
    version, rollback = opt("version"), opt("rollback")
    seal_args = []
    if sign_key:
        seal_args.append("--sign")
        otp_file = otp_file or join(env.subst("$BUILD_DIR"), env.subst("${PROGNAME}.otp.json"))
    if yes("hash"):
        seal_args.append("--hash")
    if yes("clear_sram"):
        seal_args.append("--clear")
    if version:
        m = re.fullmatch(r"(\d+)(?:\.(\d+))?", version)
        if not m:
            sys.stderr.write("Error: board_build.picosdk.version must be <major>.<minor>, not %s\n" % version)
            env.Exit(1)
        major, minor = m.group(1), m.group(2) or "0"
        if rollback:
            seal_args += ["--major", major, "--minor", minor]
        else:
            # without a rollback version, the version just goes into crt0's image definition
            env.Append(CPPDEFINES=[("PICO_CRT0_VERSION_MAJOR", major), ("PICO_CRT0_VERSION_MINOR", minor)])
    if rollback:
        seal_args += ["--rollback"] + rollback.split()
    needs_seal = bool(seal_args) or yes("load_map")
    uf2_family, uf2_package_addr = opt("uf2_family"), opt("uf2_package_addr")

    if (pt_file or needs_seal or uf2_package_addr) and not is_rp2350:
        sys.stderr.write("Error: partition tables, hashing, signing, versions and UF2 packaging need an RP2350\n")
        env.Exit(1)
    if rollback and not sign_key:
        sys.stderr.write("Error: board_build.picosdk.rollback needs a signed binary (board_build.picosdk.sign_key)\n")
        env.Exit(1)
    if sign_key and not yes("allow_example_keys"):
        # like picotool_check_default_keys(): refuse the SDK's well-known example key
        example = join(FRAMEWORK_DIR, "tools", "example_keys", "private.pem")
        if isfile(example) and Path(example).read_bytes().strip() == Path(sign_key).read_bytes().strip():
            sys.stderr.write("Error: %s is the SDK's example signing key, which everybody has. Create your own "
                             "(openssl ecparam -name secp256k1 -genkey -out private.pem), or set "
                             "board_build.picosdk.allow_example_keys = yes for testing.\n" % sign_key)
            env.Exit(1)

    # The actions run on the ELF after linking; main.py adds them once the program's node exists (SCons drops post
    # actions added to a node before its builder is set), in this order, and before the UF2 conversion.
    elf = "$BUILD_DIR/${PROGNAME}.elf"
    post_actions = []
    if pt_file:
        env.Depends(elf, pt_file)
        post_actions.append(env.VerboseAction(
            '"%s" partition create --quiet "%s" "$TARGET" "$TARGET"' % (picotool, pt_file),
            "Embedding partition table %s" % Path(pt_file).name))
    if needs_seal:
        # the seal adds the end block itself
        env.Append(CPPDEFINES=[("PICO_CRT0_INCLUDE_PICOBIN_END_BLOCK", 0), ("PICO_PICOTOOL_SEALED", 1)])
        files = ['"%s"' % sign_key] if sign_key else []
        if otp_file:
            files.append('"%s"' % otp_file)
        if sign_key:
            env.Depends(elf, sign_key)
        post_actions.append(env.VerboseAction(
            '"%s" seal --quiet "$TARGET" "$TARGET" %s %s' % (picotool, " ".join(files), " ".join(seal_args)),
            "Sealing %s(%s)" % ("$TARGET ", " ".join(a for a in seal_args if a.startswith("--")) or "load map")))

    env.Replace(PICOSDK_POST_ACTIONS=post_actions)

    # UF2 conversion options, used by main.py
    uf2_flags = []
    if uf2_package_addr:
        uf2_flags += ["-o", uf2_package_addr]
    if uf2_family:
        uf2_flags += ["--family", uf2_family]
    if is_rp2350:
        # RP2350-E10 workaround for A2 chips, like CMake when PICO_RP2350_A2_SUPPORTED (default 1, board header)
        header = Path(join(FRAMEWORK_DIR, "src", "boards", "include", "boards", rp2_board_header)).read_text(
            errors="replace")
        a2 = get_define_value("PICO_RP2350_A2_SUPPORTED")
        if a2 is None:
            m = re.search(r"pico_board_cmake_set(?:_default)?\(\s*PICO_RP2350_A2_SUPPORTED\s*,\s*(\w+)\s*\)", header)
            a2 = m.group(1) if m else "1"
        if a2 not in ("0", "OFF", "off", "false", "FALSE"):
            uf2_flags.append("--abs-block")
    env.Replace(PICOSDK_UF2_FLAGS=uf2_flags)

build_program_info()
picotool_postprocessing()

for build in deferred_builds:
    build()
