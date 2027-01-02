# Native application programming

For the complete list of callable addresses, registers, flags and ROM profile requirements, see [ROM API reference](ROM-REFERENCE.md). For reserved memory, zero page and peripheral registers, see [Memory and I/O map](MEMORY-MAP.md).

## CPU and memory

Target W65C02 instructions, including BRA and STZ. Do not assume a 6502 NMOS target. P65 v2 programs execute in the bank window $8000–$BFFF (16 KiB per bank). Up to 32 banks exist on a 512 KiB EXRAM card; ROM, RAMDisk, shell and resident modules consume some resources.

| Address | SDK use |
|---|---|
| $0080–$00FF | application-private ZP; initialize, not preserved across modules |
| $0100–$01FF | CPU hardware stack; keep balanced |
| $1800–$5DFF | foreground scratch RAM; overlaps BASIC storage |
| $8000–$BFFF | selected EXRAM bank |
| $C000 | ACIA |
| $C010 | VIA (board-specific wiring) |
| $C080–$C09F | physical bank registers; use kernel calls instead of direct switching |
| $C0F0–$C0FF | PicoVGA |
| $FF00+ | stable ROM/kernel jump table |

*Do not switch the bank register from code executing in the bank window.* Your next instruction would come from the newly selected bank. Use `OS_MOD_CALL` for banked code, `OS_MOD_BANK` for translating logical to physical bank IDs, and EXRAM copy services for data.

## Assembly

```asm
.setcpu "65C02"
.include "p65.inc"
P65_HEADER
    OS_PRINTLN message
    RTS
.segment "RODATA"
message: .asciiz "HELLO"
```

The header is reserved by the source, then filled by the packer. Bank 0 begins at $8000, entry code at $8040. Additional banks start at $8000. Each bank is assembled independently and every non-final bank is padded to 16 KiB. At entry A is the module ID, X/Y are zero. Return via RTS.

`p65.json` lists ordered bank source files, name (1–8 ASCII letters/digits/underscore), minimum ABI (2 or 3) and supported hardware bitmask. EXRAM is always required. The SDK build command creates plain APP modules with entry bank 0/address $8040; advanced drivers, libraries and custom entry points can use `tools/p65pack.py --help`.

## C starter

`examples/hello_c` shows a freestanding C program. Use a single .c source in your manifest. The linker reserves ZP $80–$FF, BSS in $1800–$55FF, and a 2 KiB downward software stack $5600–$5DFF. CRT initializes the stack and clears BSS on every run. Initialized DATA is in writable module memory and changes persist between runs; explicitly reset mutable initialized globals if needed. Avoid recursion or large automatic arrays. There is no guard on stack overflow and no hosted stdio, heap, file wrappers or argv. Use `p65_puts`, `p65_putc`, `p65_getc`, `p65_scan` from p65.h; standard integer compiler runtime is linked through matching cc65 none.lib. Do not use library functions that assume a hosted machine, including exit. Return from main. Do not call another module while depending on private ZP or fixed scratch preservation.

`cc65` runtime symbols differ between versions; the builder selects the stack symbol from generated assembly. If the library cannot be found, set CC65_HOME to the matching complete installation directory. The image is limited to one bank.

## Files

`OS_VFS` takes X=operation, A/Y=request pointer. All request structures, paths and transfer buffers belong in fixed RAM, not banked memory. Always zero fields initially; test carry, preserve error code, and close the descriptor. `FILEREAD` demonstrates streaming:

```text
COPY EE0:/DEMO.TXT RAM:/DEMO
XRUN EE0:/FILEREAD.P65
```

Upload DEMO.TXT first. On V11 use SD: instead of EE0:. The reader prints the full file in chunks of 64 bytes; nonprintable bytes except CR/LF become dots.

## Deployment

- V12: upload files to EE0: via SHELL RECV / Studio Upload file. See [V12 setup](V12.md).
- Legacy V11 SD: use the actual unpadded .P65, not a flash-padded image. Copy to FAT storage; `XRUN SD:/NAME.P65` loads and runs. `XLOAD SD:/NAME.P65`, then `XRUN NAME`, keeps the two operations separate.
- Serial: Studio Serial hardware, correct COM port, 19200 baud 8N1 by default. Studio's Upload program initiates XLOAD SERIAL and XMODEM-CRC. With a separate terminal, type XLOAD SERIAL and send the file via XMODEM-CRC (128-byte blocks), not plain text.
- Emulator: current Studio uses the V11 machine model with EXRAM and an attached EE0 image for V12 ROM (see [V12 setup](V12.md)); legacy V11 SD tests use profile F and virtual PicoVGA SD. Emulator output is not proof of electrical timing on real hardware.
- New build: inspect with `python sdk.py inspect build/NAME.P65`; remove old module with XDEL NAME and reload. Duplicate names can make XRUN ambiguous. XMAP shows bank usage, XLIST resident modules, XINFO module metadata.

## Troubleshooting

| Problem | Check |
|---|---|
| No ca65/ld65/cc65 | PATH and matching cc65 library |
| Linker overflow | split assembly into additional logical banks or shrink code/data |
| ?EXRAM/P65 ERROR | correct ABI, hardware requirements and actual valid image |
| ?NO FREE SLOT / ?NOT ENOUGH BANKS | unload an unused module; preserve required drivers and shell |
| ?REQUIRES SHELL.P65 | load/run compatible shell or put it on the boot volume (EE0 on V12, SD on V11) and reboot |
| ?VFS 05 | path and file existence |
| Nothing on VGA | check PicoVGA hardware, video mode, and game input channel; ROM print uses serial |

See the [pinned upstream application ABI](https://github.com/BerretW/Project65/blob/149fce47e68dd018100cf3f3febfda46728f98de/docs/p65/P65_APPLICATION_ABI.md) and [VFS ABI](https://github.com/BerretW/Project65/blob/149fce47e68dd018100cf3f3febfda46728f98de/docs/p65/VFS_ABI.md) for precise register and error contracts.
