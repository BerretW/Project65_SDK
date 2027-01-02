# Project65 + PicoVGA — programmer's sheet

65C02 / AppartusOS ABI 3 / RP2350 A7-1024Tiles. Hex values have prefix $.
Keep this sheet beside your assembler. Detailed contracts:
[ROM](ROM-REFERENCE.md) · [Memory](MEMORY-MAP.md) · [PicoVGA](PICOVGA.md).

## 65C02 address map / calling conventions

| Region | Purpose |
|---|---|
| $0000–$007F | OS ZP, reserved; $40–$53 public arguments |
| $0080–$00FF | Application ZP (volatile across calls to other modules) |
| $0100–$01FF | Hardware stack |
| $0200–$17FF | Kernel / shell |
| $1800–$5DFF | Foreground scratch |
| $5E00–$7FFF | Reserved / RAMDisk |
| $8000–$BFFF | EXRAM bank 16 KiB, bank 0 header $8000–$803F |
| $C000–$C003 | ACIA |
| $C010–$C01F | VIA |
| $C020 | IRQ status |
| $C080–$C09F | EXRAM select by address |
| $C0F0–$C0FF | PicoVGA |
| $C100–$FFFF | ROM incl. ABI and vectors |

A/X or A/Y pointer = low/high; little-endian words; JSR public API, RTS from
program. C=1 generally error, exceptions EXRAM_INFO and ROM_SCAN.
Do not switch banks directly from code in EXRAM. Use the V12 production ROM, or legacy V11 profile F for full SDK. See [V12](V12.md) for unavailable legacy SD calls and [I/O helpers](IO.md) for joystick/audio.

| ROM | Function | Call |
|---|---|---|
| $FF09 | Serial character | A |
| $FF0C | Serial NUL string | A/X |
| $FF0F / $FF12 | Serial wait / poll | A returned |
| $FF15 / $FF18 | CRLF / string + CRLF | — / A/X |
| $FF1B | Hex byte | A |
| $FF60 / $FF63 | VGA byte / clear | A / — |
| $FF66 / $FF69 | VGA color / cursor | A / X,Y |
| $FF6C | 100 Hz tick | A/X result |
| $FF87 | Probe EXRAM | C=1 present, A=count |
| $FF8A / $FF8D | Bank alloc / free | A=owner / X=bank,A=owner |
| $FF96 | Copy between banks | A=owner,X/Y=banks,ZP offsets/length |
| $FF99 | Module bank call | inline module,bank,.addr target |
| $FFA5 / $FFA8 | Find/call interface | A=id,Y=ver / inline id,ver |
| $FFB4 | VFS (check $FFB7=1, opcode $4C) | X=op,A/Y=req |

## PicoVGA registers

| Hex / decimal | R/W | Function |
|---|---|---|
| $C0F0 / 49392 | W/R | DATA/STATUS: bit7 READY, bit0 VBLANK |
| $C0F1 / 49393 | R/W | text address LO |
| $C0F2 / 49394 | R/W | address HI, bit7 CRAM |
| $C0F3 / 49395 | R/W | text memory access, increments |
| $C0F4 / 49396 | R/W | cursor X |
| $C0F5 / 49397 | R/W | cursor Y |
| $C0F6 / 49398 | R/W | color = BG×16+FG |
| $C0F7 / 49399 | R/W | cursor=1, inverse=2, autoLF=4, text80=8, clear=$80 |
| $C0F8 / 49400 | R/W | sprite ID |
| $C0F9 / 49401 | R/W | sprite X LO |
| $C0FA / 49402 | R/W | sprite X HI |
| $C0FB / 49403 | R/W | sprite Y |
| $C0FC / 49404 | R/W | visible |
| $C0FD / 49405 | W/R | commit=1 / status |
| $C0FE / 49406 | W/R | response bank / response |
| $C0FF / 49407 | W/R | palette or fence / API ID or echo |

Banks 0 sprite max ID, 1 graphics status, 2 read byte, 3 renderer,
4–6 SD, 7 audio, 8 FIFO stalls, 9 $53 transform capability, 10 transform
status, 11 collision, 12 $C8 text80 capability.

Fence: after packet/bank selection → write alternating $F0/$F1 to $C0FF,
wait bounded for echo → read selected response. $F2 restores API ID.
No packet replay on timeout. All packet bytes go to $C0F0, no interleaving.

## Packet quick reference (all values hex unless field)

| Packet bytes | Meaning |
|---|---|
| 1B 01 ID X16 Y C mono[32] EN | Upload mono sprite |
| 1B 02 ID X16 Y EN | Move/show/hide |
| 1B 03 ID X16 Y pixels[128] EN | Upload 4bpp sprite |
| 1B 04 char glyph[8] | Redefine font glyph |
| 1B 05 char | Restore glyph |
| 1B 06 P I LO HI | RGB333 palette entry |
| 1B 07 ID P | Sprite palette |
| 1B 0B ID W H F | Scale 8/16/32, F flip X=1/Y=2 |
| 1B 0C ID1 ID2 | Collision |
| 1B 0D reg val | Upper register write |
| 1B 0E reg | Upper register read via MEM_DATA |
| 1B 08 op N payload | Graphics |
| 1B 09 op N payload | Audio |
| 1B 0A op N payload | SD |

X16 = lo,hi; EN 0 hides; 4bpp high nibble left, index0 transparent.
RGB333 LO=16G+B, HI=R; RGB332 packed RRRGGGBB. R,G,B channels 0–7
(except RGB332 B=0–3). Text uses one 16-color palette.

## Graphics target memory and commands

| Target | Bytes | Offset |
|---|---:|---|
| 0 bitmap | 153600 | 640*y+2*x lowres / 640*y+x hires |
| 1 BG0 | 8192 | 2*(64*y+x) |
| 2 BG1 | 8192 | 2*(64*y+x) |
| 3 atlas | 32768 | 32*tileID |

Modes: 0 text, 1 320×240 RGB333, 2 640×480 RGB332.
Layer mask: 01 bitmap, 02 BG0, 04 BG1, 08 sprites 0–127, 10 sprites
128–255, 20 HUD, 3F all. Scroll 0–511.

| $08 op | N | Data |
|---:|---:|---|
| 0 | 3 | mode,mask,transparentHUD |
| 1 | 5 | BG,X16,Y16 |
| 2 | 0 | commit |
| 3 | 4 | target,offset24 |
| 4 | 1–128 | write bytes |
| 5 | 0 | read byte to bank 2 |
| 6 | 6/5 | X16,Y16,color |
| 7 | 10/9 | X16,Y16,W16,H16,color |

16-bit map entries (two little-endian bytes):

```text
High byte                    Low byte
  7 6 | 5 4 | 3 2 1 0        7 6 5 4 3 2 1 0
  0 0 | ID9:8 | palette      tile ID bits 7:0
```

ID 0–1023; palette 0–15; bits 6–7 of high byte zero.
ID=1023,P=15 → FF 3F; ID=256,P=3 → 00 13.
Tile data: 8×8, 32 bytes, high nibble left, color index0 transparent.
Tile ID0 valid. SEEK $7FFF on target3 OK, $8000 invalid on 1024-tile firmware.
Map writes even offset/even length. Bank1: 0 OK,1 fill busy,2 error.
Commit updates configuration; not double-buffered graphics memory.

### Useful byte sequences

```text
1B 06 00 01 00 07          palette 0 index 1 red
1B 08 03 04 03 E0 7F 00    seek tile 1023
1B 08 04 20 [32 bytes]     upload tile 1023
1B 08 03 04 01 00 00 00    seek BG0 cell 0
1B 08 04 02 FF 03          tile 255, palette 3
1B 08 03 04 01 00 00 00    seek BG0 cell 0 again
1B 08 04 02 FF 33          tile 1023, palette 3
1B 08 00 03 01 02 00       prepare lowres BG0 only
1B 08 02 00                commit
1B 08 00 03 00 00 00       prepare terminal
1B 08 02 00                commit
```

See [PicoVGA reference](PICOVGA.md) for audio & SD operation tables and
capability checks. Firmware and emulator versions can differ; test on the
target board and do not assume all A6 images have identical capabilities.
