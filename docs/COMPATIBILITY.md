# Compatibility and provenance

SDK initial target: 65C02, AppartusOS 2.1 with EXRAM and kernel ABI 3, format P65 v2. A plain hello can target ABI 2. Use the profile F external shell configuration for SD/VFS and terminal service. Old plain ROM profiles cannot load these P65 examples.

| Capability | Expected target |
|---|---|
| Assembly & C console | EXRAM, identifiable current AppartusOS |
| VFS file read | ABI 3 profile with VFS, provider/media mounted |
| PicoVGA sprites | A4/A5/A6, 40-column default text/sprite mode |
| Native 80-column text | RP2350 A6 firmware with bank-12 capability $C8 |
| Terminal interface | SHELL.P65 provides interface $21 version 1 |
| USB keyboard/gamepad | Not part of this SDK version |
| Audio | Hardware-dependent; no SDK audio wrapper or required flag support yet |

The public ABI constants are a snapshot. Some historical comments in the upstream header describe the 40-column mode; consult TEXT80 and terminal ABI for the optional native RP2350 mode. Data and pointers must follow the kernel contract, and never assume external modules preserve application scratch RAM.

For a per-profile breakdown and runtime capability checks, see [ROM reference](ROM-REFERENCE.md).

## Upstream pins

- Project65: [149fce47e68dd018100cf3f3febfda46728f98de](https://github.com/BerretW/Project65/commit/149fce47e68dd018100cf3f3febfda46728f98de): kernel_api.inc, p65_bank0.cfg, p65_bank.cfg, p65_format.py, p65pack.py, build_identity.py, test_p65_format.py, hello/bankdemo examples.
- ROM and memory reference: [24d3303e19a6c418e2ee1eac0b860583f9c4123f](https://github.com/BerretW/Project65/commit/24d3303e19a6c418e2ee1eac0b860583f9c4123f). The SDK kernel_api.inc is byte-identical to this firmware revision.
- PicoVGA programming reference: [bb24114a3a99bcc46715d482c5b4fa37e371f761](https://github.com/BerretW/PicoVGA/commit/bb24114a3a99bcc46715d482c5b4fa37e371f761), merged 1024-tile atlas. Same A6 family ID, so probe atlas capacity (see [PicoVGA reference](PICOVGA.md)).
- Original SDK PicoVGA asset/example pin: [1aa37e001545c45fd74dff0892d22d358f6538a5](https://github.com/BerretW/PicoVGA/commit/1aa37e001545c45fd74dff0892d22d358f6538a5): graphics and native text80 protocol reference.

The SDK does not duplicate firmware ROMs, emulator builds, SDK toolchain binaries or graphic libraries from unrelated projects. When updating ABI snapshots, use a specific upstream commit, compare the kernel jump table, rebuild all sample images and repeat the emulator smoke test. Verify against actual hardware before claiming hardware compatibility for a new build.

To run the SDK image and build tests:

```sh
python -m unittest discover -s tools -p 'test_*.py'
python -m unittest discover -s tests -p 'test_*.py'
python sdk.py build all --no-provenance
```

Functional test with separately built Project65 Studio CLI, profile-F ROM and SHELL.P65:

```sh
python tests/smoke_emulator.py --cli /path/p65studio-cli --rom /path/APPARTUS_OS_EXRAM_EXTERNAL_SHELL.bin --shell /path/SHELL.P65
```

The optional smoke test needs a working Studio CLI with virtual SD support. It is not the same as a physical VGA monitor test.
