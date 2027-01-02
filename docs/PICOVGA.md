# PicoVGA programming reference

Target: Project65 V11/V12 at $C0F0, RP2350 PGA2350 / Olimex V2, firmware
A7-1024Tiles (API byte still **$A6**). RP2040 and older firmware have
different limits. Firmware source: [bb24114](https://github.com/BerretW/PicoVGA/tree/bb24114a3a99bcc46715d482c5b4fa37e371f761),
the merge of the hardware-confirmed atlas branch into main.

[Programmer's sheet](PROGRAMMER-SHEET.md) · [ROM API](ROM-REFERENCE.md) ·
[Game development](GAMES.md)

PicoVGA is a command-driven coprocessor, not a VERA-compatible device.
The CPU writes command bytes through an I/O register. Graphics storage lives
inside PicoVGA, not in the 65C02 EXRAM address space. These are independent
address spaces; the graphics SEEK target selects which storage to access.

## Capabilities

| Feature | RP2350 current firmware | RP2040/older notes |
|---|---|---|
| Physical VGA | 640×480 | Check board/firmware |
| Text | 40×25 or native 80×25 | 40×25; no text80 on RP2040 |
| Bitmap | 320×240 RGB333 or 640×480 RGB332 | RP2040 lowres, 8 physical colors |
| Tile atlas | 1024 × 8×8, 4-bit pixels | Older firmware 256; check SEEK |
| BG0 / BG1 | Two 64×64 maps, independent 9-bit pixel scroll | Check firmware |
| Sprites | 256, 16×16 source, optional scale/mirror | 16 on older boards/profiles; query bank 0 |
| Palettes | 16 × 16 RGB333 entries, 512 possible colors | 8 physical colors on RP2040 |
| Audio | 6 tone/noise/envelope voices, stereo | Board/firmware-dependent |
| SD | FAT16/FAT32 + raw sectors | Board/firmware-dependent |

The CPU-visible API ID identifies a family, not every extension. A6 may have
only a 256-entry atlas or lack text80. On known 16-register boards read $C0FF
first; $A4/$A5/$A6 identify the expected family. For upper registers on an
8-register board use ESC-window commands below. Never probe an unknown slot
by writing arbitrary values.

## I/O register sheet

R=read, W=write. Byte accesses; normally all addresses $C0F0–$C0FF are
decoded on RP2350. Decimal base 49392.

| Address | Offset | Register | W | R |
|---|---:|---|---|---|
| $C0F0 | 0 | DATA/STATUS | Text, controls, ESC packets | bit 7 READY, bit 0 VBLANK |
| $C0F1 | 1 | ADDR_LO | Text memory address bits 0–7 | Address low |
| $C0F2 | 2 | ADDR_HI | bits 0–1 (40-col) or 0–2 (80-col) high address; bit 7 CRAM select | Address high/select |
| $C0F3 | 3 | MEM_DATA | Text cell/attribute, auto-increment | Selected byte, auto-increment |
| $C0F4 | 4 | CURSOR_X | 0–39 or 0–79 | X |
| $C0F5 | 5 | CURSOR_Y | 0–24 | Y |
| $C0F6 | 6 | COLOR | foreground low nibble, background high | Attribute |
| $C0F7 | 7 | CONTROL | bit 0 cursor, 1 inverse, 2 auto-LF, 3 text80, 7 clear | Control bits; clear bit reads 0 |
| $C0F8 | 8 | SPR_ID | select sprite / load working registers | ID |
| $C0F9 | 9 | SPR_X_LO | staged X low | staged X low |
| $C0FA | 10 | SPR_X_HI | staged X high (0/1) | staged X high |
| $C0FB | 11 | SPR_Y | staged Y | staged Y |
| $C0FC | 12 | SPR_VISIBLE | 0 hidden, otherwise visible | 0/1 |
| $C0FD | 13 | SPR_APPLY | 1 commit staged X/Y/visibility | 0 OK, 1 invalid ID, 2 invalid position |
| $C0FE | 14 | RESPONSE_BANK | select bank | bank data |
| $C0FF | 15 | PALETTE/API/FENCE | 0–15 text palette; $F0/$F1 fence; $F2 exit fence | API ID / fence echo |

On eight-register layouts: write upper register with
ESC,$0D,reg,value; read with ESC,$0E,reg then read $C0F3. This window
stays open until ADDR_LO/HI is written or reset. Reading while open does not
advance the text pointer. Writing $C0F3 still writes text memory.

### Response banks

| Bank | Read value |
|---:|---|
| 0 | Maximum sprite ID (255 on RP2350; 15 on 16-sprite profile) |
| 1 | Graphics status: 0 OK, 1 fill busy, 2 invalid |
| 2 | Last graphics read byte (op 5) |
| 3 | Renderer timing diagnostic, see firmware manual |
| 4 | SD status: bits 0–1 phase, 2–3 owner, bit 7 rejected |
| 5 | SD error code |
| 6 | Selected SD result or metadata byte |
| 7 | Audio late-block diagnostic |
| 8 | RX FIFO stall diagnostic |
| 9 | Sprite transform capability $53 |
| 10 | Last sprite transform status |
| 11 | Sprite collision result |
| 12 | Native text80 capability $C8 on supported RP2350 |

Select bank 0 first before probing a new bank: unsupported bank selection can
leave the previous response unchanged. Restore bank 0 on exit.

## Bus protocol and ordered reads

Every packet byte goes to the **same address $C0F0**. ESC=$1B. No interrupt,
terminal output or second producer may interleave packet bytes. ESC in binary
payload is just data; a second ESC cannot recover a partially sent packet.
Complete the packet or reset the card if the parser state is unknown.

Groups $08 (graphics), $09 (audio) and $0A (SD) use ESC,group,op,N,payload[N].
N counts payload bytes only. All multi-byte integers are little-endian.

On RP2350, DATA writes/response selection and reads are asynchronous across
PIO FIFO and cache. Use this sequence for dependent readback:

1. Finish packet, select response bank.
2. Write $F0 to $C0FF for the first fence; alternate $F0/$F1 on later fences.
3. Poll $C0FF until it echoes exactly that token, with bounded timeout.
4. Read $C0FE. For another bank selection or packet repeat with opposite token.
5. Exit fence mode by writing $F2 and wait for $A6, restore bank 0.

A fence acknowledges captured bus writes and the response cache, not SD I/O
completion or video frame commit. Timeout/reset: stop and reinitialize, do not
blindly replay a command, especially a storage write. Old firmware may not
echo fences at all. For ROM PICO_* presence checks return to normal API mode.
The bus itself still needs reliable electrical timing.

## Text and colors

Text addressing: offset = row × width + column; 1000 bytes each VRAM/CRAM
in 40-column mode, 2000 each in native 80-column mode. Set ADDR_LO/HI
then write/read MEM_DATA; increments through the selected region. VRAM write
also assigns current COLOR attribute; to upload image attributes write VRAM
first, then CRAM. Writing a control byte directly to VRAM does not execute it.

CONTROL bit 7 alone ($80) clears and preserves control bits. Other values
with bit 7 set clear and set bits 0–6. CR=$0D, LF=$0A, FF=$0C clear,
ESC=$1B graphics prefix; for all terminal codes consult upstream manual.
Default text palette indices 0–7 black/red/green/yellow/blue/magenta/cyan/white;
8–15 grayscale. Text80 requires API $A6 and bank 12=$C8. Bit 3 enables it,
transition clears target text field. Use mode 0 (terminal); text80 does not
overlay bitmap/tile/sprite layers.

All 16 palettes are shared by text, tiles and sprites, with 16 entries each.
Color is a 9-bit RGB333 value transmitted as two bytes:
LO=(G×16)+B, HI=R, 0–7 per component; reserved bits zero.
White=$77,$07; red=$00,$07; blue=$07,$00.
Set one entry: ESC,$06,palette,index,LO,HI.
Text COLOR = background×16+foreground. Select text palette by $C0FF
(0–15); sprite palette via ESC,$07,ID,palette; tile palette per map cell.
Color index 0 is transparent for 4bpp sprites and tile pixels, not text or
direct bitmap. Text and sprite palette edits take effect with renderer updates.

## Sprites and glyph packets

Sprite source 16×16, X=0–319, Y=0–239, X16 little endian. Offscreen parts clip.
Enable zero hides, nonzero shows. Higher ID wins overlap within its layer.
Mono bitmap 32 bytes (two bytes/row, high bit left); 4bpp bitmap 128 bytes
(eight bytes/row, high nibble left, index 0 transparent).

| Opcode after ESC | Payload | Total bytes with ESC |
|---|---|---:|
| $01 | ID,X16,Y,color,mono[32],enable | 40 |
| $02 | ID,X16,Y,enable | 7 |
| $03 | ID,X16,Y,pixels[128],enable | 135 |
| $04 | char,glyph[8] (8×8 1bpp) | 11 |
| $05 | char (reset original glyph) | 3 |
| $06 | palette,index,colorLO,colorHI | 6 |
| $07 | ID,palette | 4 |
| $0B | ID,width,height,flags | 6 |
| $0C | ID_A,ID_B | 4 |
| $0D | register,value | 4 |
| $0E | register (read window) | 3 |

Transform width and height independently 8/16/32, flags 1=mirror X,
2=mirror Y. Check bank 9=$53 before transform/collision use; no arbitrary
rotation. Collision tests opaque pixels of visible sprites, bank 11;
same ID returns 0. Clear text does not clear sprites. Hide explicitly.
Move sprite 255 to (300,96): $1B,$02,$FF,$2C,$01,$60,$01.
Or select SPR_ID, stage coordinate registers, commit SPR_APPLY=1.

## Six-layer graphics and memory

Mode 0 terminal; 1 lowres 320×240 RGB333; 2 hires 640×480 RGB332.
Only bitmap L0 changes resolution; other layers are 320×240 logical.
Mode and scroll are staged then committed; renderer adopts them at
frame boundary. No second framebuffer; live data writes can tear.

| Mask | Layer (bottom to top) |
|---:|---|
| $01 | L0 bitmap |
| $02 | L1 BG0 |
| $04 | L2 BG1 |
| $08 | L3 sprite IDs 0–127 |
| $10 | L4 sprite IDs 128–255 |
| $20 | L5 text HUD |
| $3F | All six |

| SEEK target | Graphics address range | Capacity / format |
|---:|---|---|
| 0 | $000000–$0257FF | 153600 bytes = 150 KiB; shared bitmap, 640 bytes/row |
| 1 | $0000–$1FFF | BG0: 64×64 × 2 bytes = 8 KiB |
| 2 | $0000–$1FFF | BG1: same |
| 3 | $0000–$7FFF | 1024 tiles × 32 bytes = 32 KiB |

Bitmap lowres offset = 640*y + 2*x; pixel color as RGB333 palette format.
Hires offset = 640*y + x; byte RRRGGGBB, R/G 0–7, B 0–3.
No palette/alpha for L0. BG scroll wraps modulo 512, positive X scroll
moves image left. HUD mode flag 1 means transparent background.

### Graphics packet group $08

| op | N | Payload |
|---:|---:|---|
| 0 | 3 | mode,layerMask,transparentHUD (0/1) |
| 1 | 5 | BG (0/1),scrollX16,scrollY16 (0–511) |
| 2 | 0 | commit configuration |
| 3 | 4 | target,address24 |
| 4 | 1–128 | data block; advances cursor |
| 5 | 0 | read one byte → bank 2; advances cursor |
| 6 | 6/5 | x16,y16,color (RGB333 2 bytes / RGB332 1 byte) |
| 7 | 10/9 | x16,y16,width16,height16,color (fill rectangle) |

RGB333 bitmap/map writes require even start and even length. Out-of-range
requests and invalid map attributes are refused; no wrap. Check bank 1 after
each transfer if validating. Fill is asynchronous: poll bank 1 until 0 or 2;
other graphics packets are ignored while busy. Commit does not commit pixel
data. Return to terminal with $1B,$08,$00,$03,$00,$00,$00 followed by
$1B,$08,$02,$00. Initialize storage before use; reset does not promise to clear
bitmap, atlas or maps.

### 1024-tile atlas and map attributes

Tile ID 0–1023, byte offset = 32×ID. Each tile 8 rows × 4 bytes, two
4-bit pixels per byte (high nibble left). ID 0 is an ordinary drawable tile;
only pixel index 0 is transparent. The atlas is shared between BG0/BG1.

Each map cell is 2 bytes. Offset = 2×(64*y+x), x/y=0–63.

| Cell byte | Bits 7–6 | Bits 5–4 | Bits 3–0 |
|---|---|---|---|
| byte 0 | tile ID 7–6 | tile ID 5–4 | tile ID 3–0 |
| byte 1 | reserved, zero | tile ID 9–8 | palette 0–15 |

Encode: byte0=ID & $FF, byte1=palette | ((ID >> 8) << 4).
Decode: ID=byte0 | ((byte1 & $30) << 4), palette=byte1 & $0F.
Example ID 1023, palette 15 → $FF,$3F.
Example ID 256, palette 3 → $00,$13.
Tile 1023 starts at $7FE0, final byte $7FFF.
For a non-destructive capacity probe SEEK target 3/address $7FFF and check
bank 1=0 after ordered fence; then $8000 must be rejected (status 2).
Do not write while probing. This distinguishes older 256-tile A6 builds;
use the [hardware-confirmed BASIC fixture](https://github.com/BerretW/PicoVGA/blob/bb24114a3a99bcc46715d482c5b4fa37e371f761/examples/tile-atlas-test.bas)
for comprehensive visual validation.

Example for BG0 cell (20,10), ID 1023, palette 3:
offset $0500; packets (hex):
```text
1B 08 03 04 01 00 05 00
1B 08 04 02 FF 33
```
Upload the tile bitmap before displaying. To enable BG0 only, commit
mode 1, mask $02, HUD=0: `1B 08 00 03 01 02 00; 1B 08 02 00`.

## Audio group $09 (optional)

SDK assembly and C packet helpers are described in [I/O helpers](IO.md). Hardware audio is optional; do not infer audio support from the $A6 ID or a late-block diagnostic.

Six square-wave voices, groups 0 (voices 0–2) and 1 (3–5), shared noise and
envelope per group. No PCM streaming. Stereo level byte = L+16×R, 0–15 each.
Frequency 0–16000 Hz; 0 disables voice. Voice flags: 1 tone, 2 noise,
4 envelope modulation, combine bits. Master initially off.

| op | N | Payload |
|---:|---:|---|
| 0 | 0 | ALL_OFF |
| 1 | 5 | voice,frequency16,stereo,flags |
| 2 | 3 | group,noiseFrequency16 |
| 3 | 4 | group,shape,step16 |
| 4 | 1 | group (retrigger envelope) |
| 5 | 1 | master 0/1 |

See upstream [audio manual](https://github.com/BerretW/PicoVGA/blob/bb24114a3a99bcc46715d482c5b4fa37e371f761/docs/PicoVGA-dokumentace.md#syntezátor-hlasy-a-stereo)
for envelope shapes, timing, board availability and diagnostics.

## SD group $0A (optional)

On V12, the ROM has no SD backend: use EE0–EE4 via VFS for files. The raw protocol below is retained for dedicated PicoVGA drivers / legacy V11.
Do not mix raw and file ownership; one owner at a time. Sectors 512 bytes.
Bank 4 phase bits: 0 IDLE, 1 BUSY, 2 DONE, 3 ERROR. Owner field (& $0C):
0 none, 4 raw, 8 file. Bit 7 means rejection. Bank 5 error, bank 6 result.
After terminal result read needed metadata/data, then ACK op 0.
A fence is not completion; poll phase with timeout. No automatic replay.
File path payload ASCII absolute /path without NUL, up to 96 bytes (12.3
on current firmware; older variants 8.3). Rename has two paths separated by NUL.

| op (decimal) | Payload | Action |
|---:|---|---|
| 0 | empty | ACK |
| 1 | offset16 | Select result byte |
| 2 | empty | Next result byte |
| 3 | index | Metadata select |
| 16 | empty | Probe |
| 17/18 | empty | Claim/release raw |
| 19/20 | LBA32 | Read/write raw sector |
| 24 | empty | Begin fresh upload |
| 25 | offset16, data[1..128] | Upload to 512-byte buffer |
| 32/33 | empty | Mount/unmount FAT16/32 |
| 34/35/36 | path | Open read/create new/append |
| 37/38 | length16 | Read/write 1–512 bytes |
| 39 | offset32 | Seek |
| 40/41 | empty | Sync/close |
| 42/43 | path | Stat/open directory |
| 44/45 | empty | Next/end directory |
| 46 | path | Remove file |
| 47 | oldPath,NUL,newPath | Rename file |
| 48/49 | path | Make/remove empty directory |

META 0–1=result length, 2–3=actual transferred count, 4=EOF/dir-end bits,
5=FatFs error, 6=transport diagnosis. For writing, BEGIN and upload every
requested byte before WRITE, then check actual count and sync/close/unmount.
RAW_WRITE can destroy the filesystem. Use a disposable test card for raw
write tests. Later SD operations may be unavailable on older A6 images.

Full [SD protocol, errors and recovery](https://github.com/BerretW/PicoVGA/blob/bb24114a3a99bcc46715d482c5b4fa37e371f761/docs/PGA2350-SD.md).
The [full PicoVGA manual (CZ)](https://github.com/BerretW/PicoVGA/blob/bb24114a3a99bcc46715d482c5b4fa37e371f761/docs/PicoVGA-dokumentace.md)
and [TEXT80](https://github.com/BerretW/PicoVGA/blob/bb24114a3a99bcc46715d482c5b4fa37e371f761/docs/TEXT80.md)
remain authoritative for details. Hardware confirmation of the atlas is not a
claim that every possible audio, SD, graphics timing or emulator behavior was
tested on hardware.
