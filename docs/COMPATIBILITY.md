# Compatibility and provenance

SDK 0.2 targets the V12 single AppartusOS kernel (ABI 3, P65 format v2) and also retains V11 ABI 2/3 examples. A P65 image requiring only EXRAM or EXRAM+PicoVGA can be shared when it uses compatible services. Select storage and joystick wiring explicitly; do not infer them from ABI 3.

| Capability | V12 | Legacy V11 |
|---|---|---|
| Assembly/C console, bank calls | EXRAM + APPARTUS_OS.bin | EXRAM AppartusOS |
| Native storage | EE0–EE4, VFS | SD or RAM, profile dependent |
| Terminal service | SHELL.P65 interface $21 v1 | profile F + SHELL.P65 |
| Joystick | CS3 $C030 | CS3 on 11.2.1; custom VIA option only when known safe |
| PicoVGA graphics | A4/A5/A6 card, probe features | same |
| Native 80-column text | RP2350 A6 + capability $C8 | same |
| Audio | optional six-voice PicoVGA packet library; actual audio hardware required | same |
| USB keyboard/gamepad | not supported by SDK | not supported |

V12 legacy SD ROM calls and BASIC_EXT are unsupported. V12 EE0 needs recovery provisioning on blank media. See [V12 migration](V12.md), [I/O helpers](IO.md) and [ROM reference](ROM-REFERENCE.md).

## Upstream pins

- Project65 V12: [73ceb1f](https://github.com/BerretW/Project65/commit/73ceb1f10133082c54184d0367513a4f93bf8967) — **byte-identical kernel_api.inc**, current ROM jump table, hardware schematic and native NOR documentation.
- Project65 historical V11 ROM reference: [24d3303](https://github.com/BerretW/Project65/commit/24d3303e19a6c418e2ee1eac0b860583f9c4123f). The existing linker configs, packer and build utilities retain their original [149fce4](https://github.com/BerretW/Project65/commit/149fce47e68dd018100cf3f3febfda46728f98de) provenance; P65 format remains v2.
- PicoVGA programming protocol: [bb24114](https://github.com/BerretW/PicoVGA/commit/bb24114a3a99bcc46715d482c5b4fa37e371f761), 1024-tile atlas. Latest reviewed [23daf16](https://github.com/BerretW/PicoVGA/commit/23daf1652575f89a635927ae8a73fb6dc51d68a2) adds interactive BOM, no protocol change. A6 is a family ID, not feature detection.
- Original graphics assets/examples: [1aa37e0](https://github.com/BerretW/PicoVGA/commit/1aa37e001545c45fd74dff0892d22d358f6538a5).

CI compiles all examples and checks API/documentation, P65 packaging, and I/O helpers with a CPU-level mock. The scheduled upstream check reports ABI header drift; it does not automatically copy unreviewed changes. To check upstream manually: `python tools/check_upstream.py` (network required).

The optional legacy V11 Studio smoke test is retained; V12 emulation is not a physical board test. Hardware acceptance remains pending.
