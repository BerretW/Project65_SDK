# AppartusOS ROM and kernel reference

Developer reference for the V12 production kernel / 65C02, sourced from Project65
[73ceb1f](https://github.com/BerretW/Project65/tree/73ceb1f10133082c54184d0367513a4f93bf8967).
The historical V11 profile tables below are retained for existing installations; see the V12 overrides before using them.
Use [kernel_api.inc](../include/kernel_api.inc) from this SDK instead of
hardcoding addresses. See [memory and I/O](MEMORY-MAP.md) for RAM allocation and hardware registers.

## Find the right service

| I want to… | Use |
|---|---|
| Print/read serial text | ROM_PUTC, ROM_PUTS, ROM_GETC, ROM_SCAN |
| Draw text on VGA | PICO_PUTC, PICO_CLEAR, PICO_COLOR, PICO_CURSOR |
| Draw sprites, tiles or bitmaps | PicoVGA hardware protocol, [game guide](GAMES.md) (not a ROM graphics engine) |
| Measure elapsed time | OS_TICK_READ |
| Read or write files | OS_VFS; OS_FOPEN/FGETC for legacy byte streams |
| Allocate expanded RAM | OS_BANK_ALLOC, OS_BANK_FREE, OS_BANK_COPY |
| Call another logical bank or driver | OS_MOD_CALL, OS_IFACE_CALL |
| Load a P65 module | OS_P65_LOAD; OS_MOD_CONTROL on profile F |
| Work with IRQ expansion devices | OS_IRQ_BIND / OS_IRQ_BIND_ACK on E/F |
| Use the full-screen serial terminal | SHELL.P65 interface $21, not a ROM routine |

## V12 production kernel (current)

Build `build_appartus.bat` for `APPARTUS_OS.bin` (4 MHz default), or `build_appartus.bat 2` / `8` for another clock. There are no A–F/R variants in V12. Minimal ROM is separate and cannot run P65 applications. EXRAM and native SPI NOR EE0 are expected; SHELL.P65 and BASIC.P65 are external modules. See [V12 storage and migration](V12.md).

All documented jump-table addresses below are unchanged. V12 supplies ABI 3, VFS ABI 1, provider/IRQ/shell signatures VFSP/IRQD/IRQA/SHLL version 1. **The following legacy availability notes are superseded on V12:**

- OS_SD_COMMAND, OS_SD_OPEN, OS_SD_IO and all SD write calls return C=1, A=10 (unsupported); OS_SD_WRITE_ABI reads 0. OS_BASIC_EXT also returns C=1, A=10 and BASIC_EXT modules are rejected.
- EXRAM, RAMDisk maintenance, VFS including provider registration, IRQ binding/ACK, and shell control are present in the production ROM. Backend operation restrictions still apply.
- Native storage paths EE0:/ through EE4:/ use P65F1, root only. Only one native EE descriptor ($FE) can be open at a time; don't assume all descriptors are 3–5. See [V12](V12.md) for mode restrictions.
- OS_MOD_CONTROL adds X=7 STORAGE_QUERY (A=1 native SPI Flash; old ROM refuses), 8 IRQ_CLEAR (shell owner only), 9 HEADER (A=module ID, A/Y points to volatile header copy). Test C before using results. No ABI version bump.

## Historical V11 ROM profiles

All images are 16 KiB for one selected ROM bank; the CPU sees firmware
at $C100–$FFFF. The first 256 image bytes are padding, overlapped by I/O.
Named profiles are selected in the upstream repository with
`build_appartus.bat A` (replace A with the desired letter).
SDK-native P65 applications need an EXRAM build and a detected card.

| Profile | EXRAM / P65 | BASIC | Shell | VFS | ROM image |
|---|---|---|---|---|---|
| Minimal | No P65 loader | No | Bootloader | No | MIN_ROM.bin |
| A | No | ROM | ROM | Read | APPARTUS_OS.bin |
| B | Yes | ROM | ROM | No | APPARTUS_OS_EXRAM_COMPACT.bin |
| C/D | Yes | ROM | ROM | Read | APPARTUS_OS_EXRAM.bin |
| E | Yes | BASIC.P65 | ROM | Read/write, providers | APPARTUS_OS_EXRAM_EXTERNAL_BASIC.bin |
| F (recommended) | Yes | BASIC.P65 | SHELL.P65 + recovery monitor | Read/write, providers, extended operations | APPARTUS_OS_EXRAM_EXTERNAL_SHELL.bin |
| R | Yes | ROM | ROM | No | APPARTUS_OS_EXRAM_RDPACK.bin |

D is an alias of C. PACK is a ROM command in A; E/F/R support RDPACK.P65
through the maintenance ABI. The IRQ extensions are E/F only.
FDC.P65, FAT12.P65, BASIC.P65 and SHELL.P65 are separate modules, not built-in
ROM routines. Load compatible modules and check interfaces at runtime.

**Do not jump into an unsupported ROM region.** The same address can contain
unrelated code or data in another build. Select the correct ROM before loading
the application; an ABI version in a P65 header is not a guarantee of VFS,
SD, terminal or optional modules.

### Calling convention

- Call the documented jump-table entry using `JSR`; return from an application
  with balanced stack and `RTS`. Two non-returning entries are explicitly
  marked below; never JSR expecting them to return.
- A, X, Y are 8-bit CPU registers; C is carry. A/X pointers have low byte in A,
  high in X. A/Y pointers have low in A, high in Y. Words in RAM are little-endian.
- Most status-returning services use C=0 success, C=1 refusal/error. Read the
  individual entry: notably EXRAM_INFO reports C=1 **detected**, and ROM_SCAN
  reports C=1 **no input**. Serial printing does not return an error status.
- Treat A/X/Y, flags and OS scratch as volatile unless the contract explicitly
  preserves them. Always save results before invoking another service.
- Use binary arithmetic (CLD). Do not invoke general OS functions from IRQ/NMI,
  or call a provider recursively. Native code is not sandboxed.
- For SDK modules use OS_MOD_CALL instead of changing the selected bank; do not
  leave the current bank switched away while executing in $8000–$BFFF.

## Base ROM ($FF00–$FF35)

Available in Minimal and all AppartusOS profiles. These are **serial** functions,
not VGA output. Serial routines use the R6551 ACIA.

| Address | SDK symbol | Inputs → outputs / notes |
|---|---|---|
| $FF00 | ROM_RST | Restart main/bootloader; JMP, no return. Not a hardware reset. |
| $FF03 | ROM_INTEN | CLI; enables CPU IRQ, not device sources. |
| $FF06 | ROM_INTDI | SEI; masks CPU IRQ, not NMI. |
| $FF09 | ROM_PUTC | A=byte; blocks until TX ready; A/X/Y kept. |
| $FF0C | ROM_PUTS | A/X=NUL-terminated string; X/Y kept; A=0 at end; uses kernel ptr1. |
| $FF0F | ROM_GETC | Blocking receive; A=byte, C=0; X/Y kept. |
| $FF12 | ROM_SCAN | Nonblocking; C=0 A=byte, C=1 A=0 if empty; X/Y kept. NUL is a valid received byte. |
| $FF15 | ROM_PUTNL | Send CR+LF, A/X/Y kept. |
| $FF18 | ROM_PRINTNL / ROM_PRINTLN | A/X=NUL string, then CR+LF; X/Y kept. |
| $FF1B | ROM_PRTBYTE | A=byte; print two hexadecimal digits; A/flags change. |
| $FF1E | ROM_PRINTHEX | A=byte; print dollar sign and two hex digits; A/flags change. |
| $FF21 | ROM_INSCAN | Alias of ROM_SCAN. |
| $FF24 | ROM_GETINP | Alias of ROM_GETC. |
| $FF27 | ROM_DELAY | Software busy wait; A restored, not calibrated; do not use as a millisecond delay. |
| $FF2A | ROM_ACIA_INIT | Initialize serial 19200 baud, 8N1; A kept. |
| $FF2D | ROM_IRQ_INIT | Disable VIA IRQ sources, clear VIA flags; A changed. Kernel/boot use. |
| $FF30 | ROM_NMI_INIT | Compatibility no-op on V11. |
| $FF33 | ROM_INIT_VEC | Restore default kernel IRQ/NMI vectors; kernel/boot use only. |

## AppartusOS base services ($FF36–$FF77)

A/B/C/D/E/F/R only. The FD functions require VFS; on B/R they are stubs
(FIO_INIT returns, other FD calls fail with carry set).

| Address | SDK symbol | Inputs → outputs / notes |
|---|---|---|
| $FF36 | OS_SHELL | Enter shell/recovery; JMP, no return. |
| $FF39 | OS_RD_INIT | Format RAMDisk, destructive; releases RAMDisk-owned EXRAM banks. |
| $FF3C | OS_RD_LIST | Print RAMDisk directory via ACIA. |
| $FF3F | OS_RD_FIND | OS_ZP_OSPTR=name → C=0, OS_ZP_RDIDX and OS_ZP_RDPTR; C=1 not found. |
| $FF42 | OS_RD_SAVE | OSPTR=name, RDSRC=source, SIZELO/HI=length, ARG0/1=load address, RDTMP=RDF_RUN or 0; C=0 saved/replaced, C=1 refused. |
| $FF45 | OS_RD_DEL | RDIDX=slot; C=0 deleted, C=1 missing/open/corrupt. |
| $FF48 | OS_RD_RUN | RDIDX=slot; copy and run executable file; C=0 returned, C=1 not started. |
| $FF4B | OS_RD_FREE | Print free RAMDisk space via ACIA (six hex digits for banked disk). |
| $FF4E | OS_RD_CPY | RDSRC/RDDST=addresses, SIZELO/HI=length; overlap-safe copy, size kept; X volatile. |
| $FF51 | OS_FIO_INIT | Reset FD table, preopen CON as FD 0/1/2. Boot use; closes other sessions. |
| $FF54 | OS_FOPEN | A/X=NUL filename/device → A=FD 3–5, C=0; C=1 A=$FF failure. |
| $FF57 | OS_FCLOSE | X=FD; C=1 invalid/protected/error. |
| $FF5A | OS_FGETC | X=FD → A=byte, C=0; C=1 EOF/error. |
| $FF5D | OS_FPUTC | X=FD, A=byte; C=0 written, C=1 error. Legacy file FDs are read-only; use VFS WRITE. |
| $FF60 | PICO_PUTC | A=character/control byte. |
| $FF63 | PICO_CLEAR | Clear VGA display; A modified. |
| $FF66 | PICO_COLOR | A=foreground + 16 × background. |
| $FF69 | PICO_CURSOR | X=column, Y=row (40×25 default). |
| $FF6C | OS_TICK_READ | A=low, X=high of 16-bit 100 Hz tick; Y and interrupt state kept. |
| $FF6F | OS_SD_COMMAND | A=opcode, X=length 0–130, OSPTR=payload; C=0 A=0, C=1 A=error. |
| $FF72 | OS_SD_OPEN | A=34 file / 43 directory, X=path length, OSPTR=absolute path; C=0 session opened. |
| $FF75 | OS_SD_IO | A=0 read: X=count 0–128, OSPTR=buffer, X=0 EOF; A=1 close; C=1 error. |

For the RAMDisk arguments see [zero page](MEMORY-MAP.md#zero-page).
Legacy filenames are up to 8 characters; AP3 (E/F) supports 12.3 names,
up to 16 characters including dot. Do not edit the directory directly.
The legacy FD devices are CON, NULL, VIA (port A) and PICO (write-only).
FD 0/1/2 are stdin/stdout/stderr, FD 3–5 shared with VFS.
PICO calls return C=0 on success or C=1 if no A4/A5/A6 card responds; X/Y
preserved, no write pacing. A6 optional 80-column mode has a separate hardware
protocol and must be detected; ROM_CURSOR does not detect geometry.

The timer wraps every 655.36 seconds. Subtract successive 16-bit values
modulo 65536; use ticks for timing rather than ROM_DELAY. Tick progress depends
on IRQ operation.

SD calls are exclusive and not reentrant. Error A: 1 unavailable, 2 invalid
argument, 3 wrong state/busy, 4 timeout, 5 SD error, 6 rejected packet.
OS_SD_COMMAND leaves terminal result pending until ACK (opcode 0); fence
register reads via $C0FF as required by the hardware protocol. A timeout does
not cancel an operation. OS_SD_OPEN/IO manage a read session; the returned
buffer stays valid only until the next SD call. Close owned sessions, including
after errors. Prefer VFS for normal file I/O.

## EXRAM and module services ($FF78–$FFB3)

B/C/D/E/F/R only. A and Minimal do not contain this table. EXRAM supports
8 or 32 physical banks, 16 KiB each. Logical bank numbers are per module.

| Address | SDK symbol | Inputs → outputs / notes |
|---|---|---|
| $FF78 | OS_EXRAM_SELECT | A=physical bank; C=1 invalid; X clobbered. Never call from banked code to switch its own bank. |
| $FF7B | OS_EXRAM_BANK | A=software bank mirror, not a hardware read. |
| $FF7E | OS_BANK_CALL | A=physical bank, OSPTR=target $8000–$BFFF; target RTS; caller bank restored; A/X/Y volatile. |
| $FF81 | OS_EXRAM_READ | X=physical bank, OSPTR=window address → A=byte; C=1 invalid; X/Y clobbered; caller bank kept. |
| $FF84 | OS_EXRAM_WRITE | X=physical bank, OSPTR=window address, A=byte; C=1 invalid; X/Y clobbered; bank kept. |
| $FF87 | OS_EXRAM_INFO | Reprobe; C=1 detected, A=8 or 32; A=0 on failure; X=$40 pages/bank. |
| $FF8A | OS_BANK_ALLOC | A=owner → A=highest free bank; C=1 refused; X/Y volatile. |
| $FF8D | OS_BANK_FREE | X=bank, A=owner; C=1 refused; A/X/Y kept. |
| $FF90 | OS_BANK_CLAIM | X=bank, A=owner; C=1 refused; A/X kept, Y volatile. |
| $FF93 | OS_BANK_COUNT | A=owner (0=free) → A=count; X/Y volatile; C=1 invalid owner. |
| $FF96 | OS_BANK_COPY | A=destination owner, X=source bank, Y=destination bank; RDSRC/RDDST=offsets 0–$3FFF, SIZE=0–$4000; C=0 A=0 or C=1 A=BANK_ERR_*. |
| $FF99 | OS_MOD_CALL | JSR followed by .byte module (0=current), logical bank; .addr target. Registers/flags passed to and from target; bank restored; OSPTR clobbered, D cleared on return. |
| $FF9C | OS_MOD_BANK | X=module (0=current), A=logical bank → A=physical, X=owner; Y kept; C=1 A=MOD_ERR_*. |
| $FF9F | OS_P65_LOAD | A/X=source table (flags, open, read, close) → A=module ID or C=1 A=P65_ERR_*. |
| $FFA2 | OS_MOD_CURRENT | A=running module ID, 0=none. |
| $FFA5 | OS_IFACE_FIND | A=interface ID, Y=minimum version → X=provider module, A=version; C=1 A=MOD_ERR_IFACE. |
| $FFA8 | OS_IFACE_CALL | JSR + .byte interface ID, minimum version; calls current provider, bank restored. |
| $FFAB | OS_MOD_UNLOAD | X=module ID → C=0 removed or C=1 A=MOD_ERR_*. |
| $FFAE | OS_BASIC_EXT | X=BX_* operation, A/Y=params/results; interpreter service for running BASIC extension (ROM BASIC builds only; E/F return C=1 and reject BASIC_EXT modules). |
| $FFB1 | OS_RD_MAINT | E/F/R only: A=CHECK/BANK/COMMIT (0/1/2), X=logical disk bank for BANK. C=1 refused. B/C/D stub, not a service. |

See the SDK header and upstream [EXRAM API](https://github.com/BerretW/Project65/blob/24d3303e19a6c418e2ee1eac0b860583f9c4123f/docs/p65/EXRAM_KERNEL_API.md),
[application ABI](https://github.com/BerretW/Project65/blob/24d3303e19a6c418e2ee1eac0b860583f9c4123f/docs/p65/P65_APPLICATION_ABI.md),
[module guide](https://github.com/BerretW/Project65/blob/24d3303e19a6c418e2ee1eac0b860583f9c4123f/docs/p65/P65_MODULE_GUIDE.md)
and [BASIC extension ABI](https://github.com/BerretW/Project65/blob/24d3303e19a6c418e2ee1eac0b860583f9c4123f/docs/p65/BASIC_EXTENSION_ABI.md)
for full contracts, inline arguments, loader callbacks and error constants.
The BANK_COPY ranges must fit inside each bank; destination must be owned;
source can belong to another owner. On error nothing changes. Never use kernel,
RAMDisk or module owner IDs for application allocation. Use $02 (foreground
scratch, freed on return) or $10–$FF (explicitly free).
Ownership is cooperative, not hardware protection.

## VFS gateway ($FFB4–$FFB7)

| Address | SDK symbol | Purpose |
|---|---|---|
| $FFB4 | OS_VFS | X=operation, A/Y=request pointer; C=0 A=0, C=1 A=VFS_ERR_*. |
| $FFB7 | OS_VFS_ABI_BYTE | Data byte, not callable. 1=VFS ABI 1, 0=disabled. |

All AppartusOS named profiles have the gateway; A/C/D/E/F enable it.
Check opcode $4C at OS_VFS and version 1 at OS_VFS_ABI_BYTE before calling.
The disabled service returns unsupported. Request, path and buffer must be
in fixed RAM (use your own $1800–$5DFF allocation), not module bank memory.
Exception: provider registration record is in the caller's bank, as defined
in the provider ABI.

### Request record (16 bytes, initialize to zero)

| Offset | Symbol | Size | Meaning |
|---|---|---|---|
| 0 | VFS_REQ_FD | 1 | Descriptor |
| 1 | VFS_REQ_FLAGS | 1 | Open mode |
| 2 | VFS_REQ_PATH | 2 | NUL-terminated path |
| 4 | VFS_REQ_BUFFER | 2 | Fixed RAM transfer buffer |
| 6 | VFS_REQ_COUNT | 2 | Requested bytes |
| 8 | VFS_REQ_DONE | 2 | Confirmed transferred bytes |
| 10 | VFS_REQ_OFFSET | 4 | Absolute unsigned offset (SEEK) |
| 14 | VFS_REQ_UNIT | 1 | Provider scratch only; zero for application |
| 15 | VFS_REQ_RESERVED | 1 | Zero |

Paths use e.g. SD:/DEMO.TXT, RAM:/DEMO and registered volumes (e.g. FD0:/FILE.TXT
if registered), maximum 95 bytes excluding NUL. OPEN flags READ=1, WRITE=2,
CREATE=4, TRUNCATE=8. Only supported flag combinations may be used.

| X | Operation | Availability / fields |
|---|---|---|
| 0 | OPEN | Path, flags → fd |
| 1 | CLOSE | fd |
| 2 | READ | fd, buffer, count → done; done=0 at EOF |
| 3 | WRITE | E/F; fd, buffer, count → done |
| 4 | SEEK | F only; absolute read offset, backend-dependent |
| 5 | OPENDIR | E/F; path → fd; backend-dependent |
| 6 | READDIR | E/F; fd, buffer, count ≥102 → done |
| 7 | STAT | F; path, flags=0, 102-byte dirent buffer |
| 8 | DELETE | E/F; path, flags=0 |
| 9 | RENAME | F; path, buffer=second path, count including NUL, flags=0 |
| 10–11 | Reserved (mount/unmount planned) | Do not call |
| 12 | ABORT | A/C/D: same as CLOSE on reads; E/F: also abort write descriptor |
| 13 | REGISTER | E/F, provider only; A/Y=registration record |
| 14 | UNREGISTER | E/F, owner only; same registration record |
| 15 | WORKSPACE | Provider only; A/Y returns volatile 522-byte workspace |
| 16 | MKDIR | F; path, flags=0, backend-dependent |
| 17 | RMDIR | F; path, flags=0, empty directory, backend-dependent |

Check the [VFS ABI](https://github.com/BerretW/Project65/blob/24d3303e19a6c418e2ee1eac0b860583f9c4123f/docs/p65/VFS_ABI.md)
for exact backend and mode restrictions. ABI 1 alone does not imply every
operation: unsupported returns error 10. Directory record: attribute byte at
0, name length at 1, four-byte length at 2, name at 6 (total 102 bytes).
Error codes: 1 invalid, 2 volume, 3 media, 4 busy, 5 not found, 6 exists,
7 read-only, 8 full, 9 I/O, 10 unsupported, 11 bad FD, 12 corrupt.
Always close/abort owned descriptors; no nested VFS calls from providers.

## Optional ROM tail ($FFB8–$FFF9)

**These bytes are not a general jump table.** Older or other profiles may
use the same region for other purposes. Test the complete signature/version
before calling a feature. Do not use the vector bytes as application storage.

| Address | SDK symbol | Profile / contract |
|---|---|---|
| $FFB8 | OS_SD_WRITE_ABI | E/F: byte 1; also check OS_SD_CREATE opcode $4C. |
| $FFB9 | OS_SD_CREATE | E/F: OSPTR=fixed RAM absolute path, X=length; C=1/A=8 already exists, choose replace/cancel. |
| $FFBC | OS_SD_REPLACE | E/F: after existing-file result, path unchanged; replace. Destructive. |
| $FFBF | OS_SD_PUTC | E/F: A=byte, X/Y kept; buffers output, latches errors. |
| $FFC2 | OS_SD_FINISH | E/F: flush, sync, close; C=1 failure. |
| $FFC5 | OS_SD_CANCEL | E/F: cancel after CREATE returned exists, close without writing. |
| $FFC8 | OS_VFS_PROVIDER_SIG | E/F: five bytes VFSP followed by 1. |
| $FFCD | OS_IRQ_SIG | E/F: five bytes IRQD followed by 1. |
| $FFD2 | OS_IRQ_BIND | E/F: A=low I/O port, X=IRQ2–6, Y=AND mask to disable source; C=1 refusal. |
| $FFD5 | OS_IRQ_UNBIND | E/F: X=line; masks source/releases ownership, C=1 refusal. |
| $FFD8 | OS_IRQ_TAKE | E/F: X=line → A=0 or 1 coalesced pending event, cleared on read; C=1 not owned. |
| $FFDB | OS_IRQ_ACK_SIG | E/F: five bytes IRQA followed by 1. |
| $FFE0 | OS_IRQ_BIND_ACK | E/F: X=line, A/Y=32-byte position-independent ACK code in current EXRAM bank; C=1 refusal. |
| $FFE3 | OS_IRQ_FAULT | E/F: A=0 no fault, 1–8 IRQ0–7. |
| $FFE6 | OS_SHELL_SIG | F: five bytes SHLL followed by 1. |
| $FFEB | OS_SHELL_EXEC | F: A/Y=uppercase NUL command ≤63 bytes; C=0 dispatched (not command success), C=1 invalid/nested. |
| $FFEE | OS_SHELL_GETLINE | F: A/Y=64-byte fixed RAM buffer → Y=length, C=1 overflow. |
| $FFF1 | OS_MOD_CONTROL | F: X=operation, A/Y=params; see below. |

$FFF4–$FFF9 have no public ABI. $FFFA–$FFFF contain CPU vectors, not
callable services (see [memory map](MEMORY-MAP.md)).

OS_MOD_CONTROL operations: 0 LOAD_PATH (A/Y fixed RAM path → A=module ID;
C=1 A=P65_ERR_*, Y=VFS error, X=retained FD if cleanup failed);
1 RUN_ID (A=ID); 2 SHELL_ENTER; 3 SHELL_LEAVE; 4 BANK_OWNER (A=bank →
A=owner); 5 RD_REPLY (A=opaque RAMDisk error token); 6 BOOT_QUERY (shell owner only).
Claim shell workspace before using it or calling SHELL_EXEC/GETLINE; release
before return. Application developers normally do not need these shell internals.
See [external shell guide](https://github.com/BerretW/Project65/blob/24d3303e19a6c418e2ee1eac0b860583f9c4123f/docs/p65/EXTERNAL_SHELL.md).

IRQ ACK code is restricted: bounded, position-independent, no OS calls,
no bank changes or CLI, no shared ZP; see module guide for exact callback ABI.
Bind before enabling sources; a driver handles events in foreground and rearms.
The IRQ handler preserves foreground registers/bank; a persistent source can
quarantine CPU IRQ. Do not replace kernel vectors for a normal driver.

## Example: serial output and optional VGA

```asm
.setcpu "65C02"
.include "p65.inc"
P65_HEADER
    OS_PRINTLN message       ; serial, available on all target ROMs
    LDA #'A'
    JSR PICO_PUTC            ; AppartusOS only; C=1 if PicoVGA missing
    BCC done
    OS_PRINTLN no_vga
done:
    RTS
.segment "RODATA"
message: .asciiz "ROM API READY"
no_vga:  .asciiz "NO VGA"
```

See [hello](../examples/hello/main.asm), [fileread](../examples/fileread/main.asm),
[bankdemo](../examples/bankdemo/main.asm) for buildable examples. C programs use
[p65.h](../include/p65.h); it wraps only serial functions today. For other ROM
calls write an assembly bridge following the cc65 calling convention (do not
cast fixed ROM addresses to ordinary C function pointers).

## Source and maintenance

The historical tables originate from the V11 firmware below. The V12 overrides were checked against [current jump table](https://github.com/BerretW/Project65/blob/73ceb1f10133082c54184d0367513a4f93bf8967/Firmware/src/os/appartus_jmptbl_ext.asm) and [public header](https://github.com/BerretW/Project65/blob/73ceb1f10133082c54184d0367513a4f93bf8967/Firmware/src/kernel_api.inc). Historical sources:
[jump table](https://github.com/BerretW/Project65/blob/24d3303e19a6c418e2ee1eac0b860583f9c4123f/Firmware/src/jumptable.asm),
[extended table](https://github.com/BerretW/Project65/blob/24d3303e19a6c418e2ee1eac0b860583f9c4123f/Firmware/src/os/appartus_jmptbl_ext.asm)
and [public header](https://github.com/BerretW/Project65/blob/24d3303e19a6c418e2ee1eac0b860583f9c4123f/Firmware/src/kernel_api.inc).
See also [firmware build profiles](https://github.com/BerretW/Project65/blob/24d3303e19a6c418e2ee1eac0b860583f9c4123f/Firmware/README.md).
Private symbols/linker map addresses are not public ABI. When updating this
reference, compare the source and header, verify profile availability and
run SDK tests. Do not infer new entry points from unoccupied ROM addresses.
