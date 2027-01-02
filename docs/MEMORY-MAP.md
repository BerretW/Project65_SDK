# Project65 memory and I/O map

V11/V12, 65C02, kernel ABI 3 (V12 single production kernel). Addresses are hexadecimal ($ prefix).
For callable firmware services see [ROM reference](ROM-REFERENCE.md).
This is a CPU address map, not the physical flash or PicoVGA memory map.

## CPU address space

| Address | Size | Owner / usage |
|---|---:|---|
| $0000–$007F | 128 B | Kernel/cc65/monitor zero page; reserved (only documented arguments below). |
| $0080–$00FF | 128 B | Application ZP; initialize, volatile across runs and module calls. |
| $0100–$01FF | 256 B | CPU stack (grows down); includes return addresses and interrupt frames. |
| $0200–$0FFF | 3.5 KiB | Kernel data/buffers; do not allocate. |
| $1000–$17FF | 2 KiB | Reserved; exclusive shell workspace on profile F, kernel area on other profiles. |
| $1800–$5DFF | 17.5 KiB | Foreground application working RAM; overlaps BASIC program/data. |
| $5E00–$5FFF | 512 B | Reserved; kernel software stack area. |
| $6000–$7FFF | 8 KiB | RAMDisk / profile-dependent reserved RAM; do not use as portable application scratch. |
| $8000–$BFFF | 16 KiB | Selected EXRAM bank / MMU window. |
| $C000–$C0FF | 256 B | Memory-mapped I/O, not RAM or executable ROM. |
| $C100–$FEFF | 15.5 KiB | Private ROM code/data (actual contents depend on build). |
| $FF00–$FFF9 | 250 B | ROM ABI region, optional services and non-ABI bytes. |
| $FFFA–$FFFF | 6 B | CPU NMI, RESET, IRQ/BRK vectors. |

The SDK foreground allocation is deliberately conservative across ROM profiles.
In EXRAM builds with a card, file data lives in allocated banks, while the
directory remains in fixed RAM. Do not assume the additional free-looking
range is yours. Fixed RAM and ZP are shared scratch, not resident module
storage. Keep persistent state in module-owned banks; reinitialize shared
scratch on every entry and do not assume other modules preserve it.

P65 format v2 bank 0 starts at $8000 with a 64-byte header; the SDK entry
point is $8040. Additional logical banks can use all $8000–$BFFF. The SDK
C starter further divides foreground RAM into BSS $1800–$55FF and a
2 KiB software stack $5600–$5DFF. Hardware stack remains page 1.
There is no memory protection.

## Zero page

Use named constants from [kernel_api.inc](../include/kernel_api.inc).
These are the public argument slots, not application storage. They may change
during other calls; words use low byte first.

| Address | SDK symbol | Role |
|---|---|---|
| $40 | OS_ZP_ARG0 | Generic argument 0; RAMDisk load address low |
| $41 | OS_ZP_ARG1 | Generic argument 1; RAMDisk load address high |
| $42–$43 | OS_ZP_OSPTR | Generic pointer, filename, EXRAM address, SD path |
| $44–$45 | OS_ZP_RDPTR | RAMDisk entry pointer, returned by find |
| $46 | OS_ZP_RDIDX | RAMDisk directory slot 0–15 |
| $47 | OS_ZP_RDTMP | RAMDisk flags for save |
| $48 | — | Private shell parse index; do not use |
| $49–$4A | OS_ZP_RDSRC | Copy source address or bank offset |
| $4B–$4C | OS_ZP_RDDST | Copy destination address or bank offset |
| $4D | OS_ZP_SIZELO | Length low byte |
| $4E | OS_ZP_SIZEHI | Length high byte |
| $4F | OS_ZP_FDTMP | Internal FD scratch (read-only for applications) |
| $50–$51 | OS_ZP_FIOPTR | Internal FD pointer |
| $52–$53 | OS_ZP_IOBUF | Internal read pointer |
| $54–$7F | — | Reserved, no public allocation guarantee |
| $80–$FF | — | Application ZP, not preserved by other modules |

## EXRAM

A card provides 8 (128 KiB) or 32 (512 KiB) banks of 16 KiB.
A write to $C080 + physical bank selects the bank (data ignored).
Read back is open bus, not the bank number; use OS_EXRAM_BANK.
On hardware reset the selector returns to zero, but SRAM need not be erased.

Use kernel allocation and copy services rather than writing directly to bank
selectors. Direct selection bypasses the software bank mirror and is unsafe
from banked code. P65 logical bank numbers are not physical bank numbers.

| Owner byte | Meaning |
|---|---|
| $00 | Free |
| $01 | Kernel |
| $02 | Foreground scratch, released on XRUN return / soft reset |
| $03 | Reserved for BankBASIC |
| $04 | RAMDisk |
| $08–$0F | Resident modules 1–8 |
| $10–$FF | Application-defined explicit allocation; free when finished |

Other owner bytes are reserved. Eight module slots do not mean eight banks:
each module can occupy several banks. XMAP shows ownership, XLIST modules,
XINFO module details. Never run destructive XTEST against in-use data.

### RAMDisk layouts

| Profile | Fixed RAM metadata | File storage |
|---|---|---|
| A | $6000–$600F header, $6010–$610F directory | $6110–$7FFF |
| B/C/D/R | $7EF0–$7EFF header, $7F00–$7FFF directory | Owned EXRAM banks, or $6000–$7EEF without a card |
| E/F (AP3) | $7E70–$7EEF name suffix table, same header and directory | Owned EXRAM banks, or $6000–$7E6F without a card |

16 directory slots of 16 bytes each. In banked mode the storage field is
a logical disk page, not a CPU address. Never hardcode directory addresses
for cross-profile software. Use VFS or OS_RD_FIND and related calls.
RAMDisk is volatile; do not treat it as persistent storage.

## V12 I/O decoding (12-1-1 schematic)

| Address | Device |
|---|---|
| $C000–$C00F | ACIA |
| $C010–$C01F | VIA: PORTA keyboard, PORTB SPI, T1 system tick |
| $C020–$C02F | IRQ status |
| $C030–$C03F | CS3 read-only active-low joystick buffer (JP1), bit7..2 R/D/L/U/A/B |
| $C080–$C09F | Integrated EXRAM bank selector (32 banks) |
| $C0C0–$C0CF | CS12 seven-segment latch on write; also slot CS12 |
| $C0D0–$C0FF | CS13–CS15 expansion; PicoVGA at CS15 |

V12 schematic routes CS12–CS15 to all four expansion connectors; verify card-specific decoding and do not assume the V11 CS4 display latch. The firmware README still lists the V11 display address; this table follows the pinned V12 schematic. Do not write to joystick registers. PORTB: PB0 MOSI, PB1 SCK, PB2–PB6 EE0–EE4 active-low chip selects, PB7 MISO. Never reconfigure PORTB on V12. V12 RAMDisk uses the AP3 layout below. See [V12](V12.md) and [joystick library](IO.md).

## Historical V11 I/O decoding

| Address | Device / select |
|---|---|
| $C000–$C00F | R6551 ACIA (four registers, use $C000–$C003) |
| $C010–$C01F | W65C22 VIA, parallel port, IRQ1 and system timer |
| $C020–$C02F | IRQ status latch (read at $C020) |
| $C030–$C03F | CS3, joystick input on 11-2-1 (board-specific) |
| $C040–$C04F | CS4, seven-segment display write on 11-2-1 (board-specific) |
| $C050–$C07F | CS5–CS7, unconnected on referenced schematic |
| $C080–$C09F | CS8/9, EXRAM physical bank selection when installed |
| $C0A0–$C0EF | CS10–CS14 expansion; device-specific |
| $C0F0–$C0FF | CS15, PicoVGA when installed |

These are decoder windows, not guarantees that a peripheral exists. Expansion
cards may claim different slots; verify actual hardware before direct access.
Do not blindly scan I/O registers: reads and writes can have side effects.

### ACIA (R6551)

| Address | Register | Meaning |
|---|---|---|
| $C000 | ACIA_DATA | Receive / transmit byte |
| $C001 | ACIA_STATUS | Status on read; programmed reset on write |
| $C002 | ACIA_COMMAND | IRQ, parity and handshake control |
| $C003 | ACIA_CONTROL | Baud rate, word length, stop bits |

Default firmware initializes 19200 baud, 8N1. Status bit 4 = TX data register
empty; bit 3 = RX data register full; bit 7 = IRQ, bit 6 DSR, bit 5 DCD,
bit 2 overrun, bit 1 framing error, bit 0 parity error. Use ROM_PUTC,
ROM_SCAN and ROM_GETC instead of competing with the console driver.
The target is R6551, not a WDC65C51 with different transmit behavior.

### VIA (W65C22)

| Address | Register |
|---|---|
| $C010 | ORB / IRB (port B) |
| $C011 | ORA / IRA (port A) |
| $C012 | DDRB |
| $C013 | DDRA |
| $C014 | T1 counter low |
| $C015 | T1 counter high |
| $C016 | T1 latch low |
| $C017 | T1 latch high |
| $C018 | T2 counter low |
| $C019 | T2 counter high |
| $C01A | Shift register |
| $C01B | ACR |
| $C01C | PCR |
| $C01D | IFR |
| $C01E | IER |
| $C01F | ORA / IRA without handshake |

DDR bits: 0 input, 1 output. Do not blindly overwrite DDR or read-modify-write
port registers when other pins are in use. AppartusOS uses T1 for its 100 Hz
tick; changing T1/ACR/IRQ configuration may break timekeeping. Use OS_TICK_READ.
Project65 standard joystick mapping is R/D/L/U/A/B on bits 7..2, active low. V11.2.1 and V12 expose a dedicated read-only CS3 joystick buffer (see above); older/custom VIA-connected controllers are not interchangeable with the V12 SPI bus.

### IRQ

Priority on V11: IRQ0 ACIA, IRQ1 VIA, IRQ2–6 expansion, IRQ7 button;
NMI is a separate external input. Use the deferred IRQ driver ABI in profiles
E/F, not raw vector replacement. CPU vectors are fixed ROM words:

| Address | Contents |
|---|---|
| $FFFA–$FFFB | NMI handler address |
| $FFFC–$FFFD | Reset entry address |
| $FFFE–$FFFF | IRQ/BRK handler address |

The vector targets are internal implementation details. ROM_INIT_VEC resets
kernel dispatch state, not the physical ROM bytes.

### PicoVGA

| Address | Register | Purpose |
|---|---|---|
| $C0F0 | PICO_DATA | Write text/control/ESC packets; read READY/VBLANK status |
| $C0F1 | PICO_ADDR_LO | VRAM/CRAM address low |
| $C0F2 | PICO_ADDR_HI | Address high, memory selection |
| $C0F3 | PICO_MEMORY | Auto-increment memory access |
| $C0F4 | PICO_X | Cursor column |
| $C0F5 | PICO_Y | Cursor row |
| $C0F6 | PICO_REG_COLOR | Packed text/background indices |
| $C0F7 | PICO_CONTROL | Cursor, inverse, auto-LF, mode-dependent flags, clear |
| $C0F8–$C0FD | Sprite registers | ID, Xlo, Xhi, Y, visible, commit/status (RP2350) |
| $C0FE | Response bank | Select response bank / read data |
| $C0FF | API ID / palette / fence | A4/A5/A6 ID on read in normal mode; writes have protocol-specific effect |

ROM functions expose text only. Graphics commands, tile/sprite/bitmap memory,
palette and SD access belong to the separate PicoVGA firmware. A6 is a family
ID, not proof of support for every A6 extension (such as the 1024-tile atlas).
For packet tables and tilemaps see the [PicoVGA reference](PICOVGA.md). For exact hardware variants, register layouts and fencing see the
[SDK graphics guide](GAMES.md), [PicoVGA protocol](https://github.com/BerretW/PicoVGA/blob/bb24114a3a99bcc46715d482c5b4fa37e371f761/docs/PicoVGA-dokumentace.md)
and [SD/fence protocol](https://github.com/BerretW/PicoVGA/blob/bb24114a3a99bcc46715d482c5b4fa37e371f761/docs/PGA2350-SD.md).
Do not issue writes from multiple sources into one unfinished packet.

## V12 sources

[V12 schematic](https://github.com/BerretW/Project65/blob/73ceb1f10133082c54184d0367513a4f93bf8967/hardware/Eagle/V12/W65C02_BigBoard_v12-1-1.sch), [V12 hardware overview](https://github.com/BerretW/Project65/blob/73ceb1f10133082c54184d0367513a4f93bf8967/hardware/systemy/V12.md), [V12 firmware](https://github.com/BerretW/Project65/blob/73ceb1f10133082c54184d0367513a4f93bf8967/Firmware/README.md).

## Historical V11 sources

Based on the pinned [V11 hardware map](https://github.com/BerretW/Project65/blob/24d3303e19a6c418e2ee1eac0b860583f9c4123f/Firmware/README.md#v11-hardware-map),
[ROM linker configuration](https://github.com/BerretW/Project65/blob/24d3303e19a6c418e2ee1eac0b860583f9c4123f/Firmware/config/appartus_os.cfg),
[I/O constants](https://github.com/BerretW/Project65/blob/24d3303e19a6c418e2ee1eac0b860583f9c4123f/Firmware/src/io.inc65)
and [memory rules](https://github.com/BerretW/Project65/blob/24d3303e19a6c418e2ee1eac0b860583f9c4123f/docs/p65/P65_APPLICATION_ABI.md#memory-rules).
For exact board wiring see the upstream schematics and [hardware README](https://github.com/BerretW/Project65/blob/24d3303e19a6c418e2ee1eac0b860583f9c4123f/hardware/README.md).
