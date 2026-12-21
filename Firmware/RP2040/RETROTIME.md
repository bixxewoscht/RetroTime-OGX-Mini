# RetroTime Xbox test build 01

Base commit 8818dc99d62bbb49c3068520f6713984c5fc11a2. Use a fresh checkout with
the upstream toolchain, Arm GNU 13.3.Rel1 and CMake 3.31.6. From the repo root:

```sh
git submodule update --init --recursive Firmware/external
git clone --branch 2.1.0 --depth 1 https://github.com/raspberrypi/pico-sdk.git Firmware/external/pico-sdk
git -C Firmware/external/pico-sdk submodule update --init lib/cyw43-driver
cmake -S Firmware/RP2040 -B build-rt -G Ninja -DOGXM_BOARD=RETROTIME_XBOX -DCMAKE_BUILD_TYPE=Release
cmake --build build-rt
python3 Firmware/RP2040/verify_retrotime.py build-rt/*.uf2
python3 .github/scripts/check_firmware_rules.py
```

The upstream configure step patches dependencies in place. Do not commit the
resulting submodule changes. This build uses the Pico 2 W radio and LED path,
one Bluetooth gamepad, fixed Xbox OG XID and BLE configuration. No PIO USB host.
BOOTSEL at power-up remains the ROM recovery button. No OTA code or LED redesign yet.

| Flash offset (inclusive) | Allocation |
|---|---|
| 000000–1F8FFF | Application space, linker guarded |
| 1F9000–1F9FFF | picotool E10 compatibility block sector |
| 1FA000–1FBFFF | Bluetooth TLV banks |
| 1FC000–1FFFFF | OGX settings |

Keep the original working UF2 and record mappings before flashing. No settings
migration is implemented. Re-pair if necessary. Hold BOOTSEL while connecting
the Xbox plug to a PC through the USB adapter, then copy the test UF2.
Check Xbox input, analog triggers, Black/White, rumble, disabled platform combos,
and cold reconnect. With the controller off, save a mapping over BLE, power cycle
and check both the mapping and pairing survive. Restore the original UF2 via
BOOTSEL if needed. Reflashing code does not necessarily restore saved data.
This is a hardware evaluation build. Review dependency licenses before distribution.
