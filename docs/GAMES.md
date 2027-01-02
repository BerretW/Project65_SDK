# Game development on Project65

PicoVGA renders graphics independently of the 65C02. Send commands and asset data rather than copying an entire frame over the slow CPU bus every tick.

## First game: STARHUNT

`python sdk.py build starhunt`, upload STARHUNT.P65 to EE0 on V12 and run `XRUN EE0:/STARHUNT.P65` (V11: SD:). Use WASD over serial to move a green diamond; collect the three white stars. Q or ESC quits. This is a turn-based example with no timing assumptions. It works in the default 40-column text/sprite mode and temporarily disables native text80. It uses two IDs (0/1) and explicitly hides them at exit. Start after a fresh PicoVGA reset or in the default text/sprite mode; the example does not preserve prior sprites or graphics layers.

Study `draw_player`, `draw_target`, `move_sprite`, the collision check and asset packets. Move one cell per keypress, compare logical positions, update the score, then move the target. For a real-time game, poll ROM_SCAN instead of blocking, pace updates with the display frame or a measured timer, and budget CPU/bus work. Do not tie physics to the raw CPU busy loop.

Use the [PicoVGA programming reference](PICOVGA.md) and [programmer’s sheet](PROGRAMMER-SHEET.md) for the current 1024-tile atlas protocol.

## Graphics contracts

- Normal graphics coordinates 320×240 logical pixels, displayed by VGA. Sprite position is its upper-left corner.
- 16×16 sprites: 32 bytes monochrome or 128 bytes 4bpp, high nibble = left pixel; 0 transparent for 4bpp.
- Upload mono: ESC,$01,ID,Xlo,Xhi,Y,color,32 pixel bytes,enable.
- Upload color: ESC,$03,ID,Xlo,Xhi,Y,128 pixel bytes,enable.
- Move/hide: ESC,$02,ID,Xlo,Xhi,Y,enable.
- Palette item: ESC,$06,palette,index,LO,HI with LO=G*16+B, HI=R, 0–7 each.
- Sprite palette selection: ESC,$07,ID,palette.
- Write all packet bytes to PICO_DATA ($C0F0) without interleaving text; avoid interrupt output during packet transmission. Clear text does not hide sprites.
- Tilemaps, layer controls, bitmap modes, transformations and collision queries are documented in the firmware source manual. Read the correct board variant; RP2040 does not implement all RP2350 features.

Native RP2350 80×25 text is a separate text mode (CONTROL bit 3) with 2,000 character bytes and 2,000 attributes. It intentionally does not overlay sprites and graphics layers. Let SHELL.P65 negotiate the mode via the terminal service; for direct access check the A6 bank-12 capability and fence protocol first.

Keyboard input in these examples comes from ACIA/serial. V11.2.1 and V12 use the active-low CS3 joystick port ($C030), with R/D/L/U/A/B on bits 7/6/5/4/3/2; older/custom machines may use VIA PORTB. Use the [I/O library](IO.md) and never access VIA PORTB for input on V12. USB-HID is not supported. The current kernel rejects keyboard/audio/joystick requirement bits despite reserving them in the image format.

## Next steps

- Load individual and meta-assets in [Asset Editor](ASSETS.md).
- Keep levels, sprites and maps in separate banks; start with BANKDEMO for the calling convention.
- Implement menu, pause, input abstraction, fixed-step loop and target hardware tests.
- See [PicoVGA programming manual (Czech)](https://github.com/BerretW/PicoVGA/blob/bb24114a3a99bcc46715d482c5b4fa37e371f761/docs/PicoVGA-dokumentace.md), [TEXT80](https://github.com/BerretW/PicoVGA/blob/bb24114a3a99bcc46715d482c5b4fa37e371f761/docs/TEXT80.md) and [terminal service](https://github.com/BerretW/Project65/blob/149fce47e68dd018100cf3f3febfda46728f98de/docs/p65/TERMINAL_ABI.md).
