# Project65 SDK

**Build software and games for a real 65C02 homebrew computer.**

A standalone starter kit for [Project65](https://github.com/BerretW/Project65), AppartusOS and [PicoVGA](https://github.com/BerretW/PicoVGA). Build native banked P65 applications without rebuilding the operating system. Start in assembly, C or AppartusBASIC.

[Český rychlý start](docs/START-CZ.md) · [Programming guide](docs/PROGRAMMING.md) · [Programmer’s sheet](docs/PROGRAMMER-SHEET.md) · [ROM API reference](docs/ROM-REFERENCE.md) · [Memory and I/O map](docs/MEMORY-MAP.md) · [Game development](docs/GAMES.md) · [Asset Editor workflow](docs/ASSETS.md) · [Compatibility](docs/COMPATIBILITY.md)

## 1. Install

- Python 3.9 or newer (no Python packages required for the SDK build).
- [cc65](https://cc65.github.io/): `ca65`, `ld65`, `cc65` and the matching `none.lib` runtime. Put the cc65 bin directory on PATH.
- Project65 Studio (from the [Project65 repository](https://github.com/BerretW/Project65)) for emulation or serial upload, or real Project65 hardware with AppartusOS EXRAM and the external shell. PicoVGA is optional for console applications.

Linux (Debian/Ubuntu): `sudo apt install python3 cc65 git`. On Windows install Python and cc65, then open a fresh PowerShell.

```sh
git clone https://github.com/BerretW/Project65_SDK.git
cd Project65_SDK
python sdk.py check
python sdk.py build hello
```

On Linux use `python3` if `python` is unavailable. Windows shortcut: `.\build.bat hello`.

## 2. Run on P65

On V12, upload `build/HELLO.P65` to `EE0:/HELLO.P65` using Studio's file upload / SHELL `RECV` (see [V12 provisioning](docs/V12.md)). At the AppartusOS shell:

```text
XRUN EE0:/HELLO.P65
HELLO FROM P65
EXRAM OK
```

For V11 profile F, copy to the PicoVGA SD card and use `XRUN SD:/HELLO.P65` instead. Or send the .P65 file using Studio's Upload program command (XMODEM-CRC, default 19200 baud, 8N1), then type `XRUN HELLO`. See [deployment and troubleshooting](docs/PROGRAMMING.md#deployment).

## 3. Build your first project

```sh
python sdk.py new MYAPP projects/myapp
python sdk.py build projects/myapp
python sdk.py inspect build/MYAPP.P65
```

Edit `projects/myapp/main.asm`, rebuild, and unload the old resident module with `XDEL MYAPP` before loading a fresh image. Add a second source to `p65.json` for another logical bank.

## Learn by example

| Example | What it teaches | Requirements |
|---|---|---|
| [hello](examples/hello/main.asm) | First assembly program, ROM serial output | EXRAM |
| [hello_c](examples/hello_c/main.c) | C starter, cc65 startup and ROM bridge | EXRAM |
| [bankdemo](examples/bankdemo/main.asm) | Two logical banks and a cross-bank call | EXRAM, ABI 3 |
| [fileread](examples/fileread/main.asm) | VFS file reading, error handling | EXRAM, VFS |
| [starhunt](examples/starhunt/main.asm) | Original two-sprite collection game; serial WASD | EXRAM, PicoVGA |
| [assetdemo](examples/assetdemo/main.asm) | 4bpp sprite and RGB333 palette exported from Asset Editor | EXRAM, PicoVGA A4+ |
| [joyread](examples/joyread/main.asm) | CS3 joystick input, active-low mask | EXRAM, joystick |
| [audiotest](examples/audiotest/main.asm) | Six-voice packet API, isolated hardware test tone | EXRAM, audio-capable PicoVGA |
| [ioprobe_c](examples/ioprobe_c/main.c) | C joystick helper and optional audio test | EXRAM, optional audio PicoVGA |
| [basic](examples/basic/guess.bas) | Interpreted number guessing game | P65 BASIC |

```sh
python sdk.py build all
```

Each native example generates an unpadded `.P65` executable and per-bank linker maps under `build/`. BASIC is source code, not a P65 image. Load BASIC.P65 as described in the main Project65 repository and use `LOAD "EE0:/GUESS.BAS"` (V11: `SD:/GUESS.BAS`), then `RUN`.

## ROM and hardware reference

- [V12 boot, storage, and migration](docs/V12.md) · [Joystick and audio helpers](docs/IO.md).

- [ROM API reference](docs/ROM-REFERENCE.md): complete public jump table, registers, results, errors, profile/capability checks and VFS request layout.
- [PicoVGA programming reference](docs/PICOVGA.md): registers, command packets, memory layout, 1024-tile atlas, sprites, palette, audio and SD.
- [Programmer’s sheet](docs/PROGRAMMER-SHEET.md): condensed CPU/ROM and graphics tables for daily use.
- [Memory and I/O map](docs/MEMORY-MAP.md): safe RAM, zero-page arguments, EXRAM, ROM vectors and peripheral registers.

## Directory layout

- `include/`: kernel ABI snapshot, assembly convenience macros, minimal C bridge.
- `linker/`: bank layouts and C startup.
- `examples/`, `templates/`: runnable learning projects and a new-project template.
- `tools/`: official P65 v2 packer/validator, build provenance and asset importer.
- `docs/`: hardware and OS contracts, learning path and asset workflow.
- `tests/`: automated image/build tests and an optional Studio emulator smoke test.

## Scope

SDK 0.2 targets V12 AppartusOS ABI 3, P65 format v2, and the PicoVGA A6 family; legacy V11 EXRAM builds remain supported where services match. The C starter supports one bank and a very small freestanding API; full hosted C, games framework, USB input and multibank C are not implemented. Hardware-specific details and current limitations are in [compatibility](docs/COMPATIBILITY.md).

Upstream Project65 and PicoVGA remain the source of truth for hardware, firmware and Studio. See [provenance](docs/COMPATIBILITY.md#upstream-pins) before updating the SDK ABI snapshot. No new license has been assigned to upstream code or artwork; see [asset notes](docs/ASSETS.md).
