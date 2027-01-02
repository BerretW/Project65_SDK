# Joystick and PicoVGA audio helpers

## Joystick

BigBoard 11.2.1 and 12-1-1 use read-only CS3 ($C030–$C03F), active-low. The pin mapping (JP1 pin 2=bit0 … pin 9=bit7, pin 1=+5V, pin 10=GND) is checked against the V12 EAGLE schematic. The hardware-confirmed Project65 standard is right=$80, down=$40, left=$20, up=$10, A=$08, B=$04. Idle raw=$FF; single-press raw values are $7F/$BF/$DF/$EF/$F7/$FB respectively. Ignore bits 0/1. This mapping is mandatory for standard V11.2.1 and V12 hardware. Only explicitly nonstandard builds may override P65_JOY_*.

[Canonical hardware pinout](https://github.com/BerretW/Project65/blob/master/hardware/systemy/JOYSTICK.md). The firmware joystick.inc65 and SDK p65_joystick.inc are maintained byte-identically; the upstream drift workflow checks both.

Assembly: include p65_joystick.inc, call P65_JOY_READ (A pressed mask, X/Y preserved). C: include p65_joystick.h, call p65_joy_read(). No VIA writes, no automatic probing. If a custom legacy machine uses VIA PORTB, explicitly override P65_JOY_PORT to $C010 and arrange the hardware as inputs without affecting other owners. Never do this on V12/SPI-equipped machines. For edge detection: pressed_now AND NOT pressed_before once per tick.

## Audio

Optional PicoVGA RP2350 synthesizer with 6 voices, 2 noise/envelope groups. Use p65_audio.inc (after p65.inc) or p65_audio.h (cc65). Master initially off; start on explicitly selected audio-capable hardware, all-off before starting and on exit. This is exclusive global hardware state; not a mixer shared with other apps. No IRQ or text writers may interleave packet bytes.

| Helper (ASM / C equivalent) | Meaning |
|---|---|
| P65_AUDIO_ALL_OFF / p65_audio_all_off | Reset all voices |
| P65_AUDIO_MASTER / p65_audio_master | 0 off, 1 on |
| P65_AUDIO_VOICE / p65_audio_voice | voice 0–5, 16-bit Hz (0 silent), packed stereo, flags |
| P65_AUDIO_NOISE_FREQ / p65_audio_noise_freq | group 0/1, noise Hz |
| P65_AUDIO_ENV / p65_audio_env | group, shape, step16 |
| P65_AUDIO_RETRIGGER / p65_audio_retrigger | retrigger group |

Stereo = L+(R*16), each 0–15. Flags: 1 tone, 2 noise, 4 envelope. Use valid arguments per [protocol](PICOVGA.md#audio-group-09-optional) and upstream audio docs. Assembly constant helpers clobber A/flags; P65_AUDIO_BEGIN op,N plus exactly N stores to PICO_DATA permits runtime payloads. Audio A6 family ID is not a guarantee of audio support; use explicit hardware configuration. Tests validate packet bytes, not real DAC output, timing, or board presence.

Build `joyread` for current CS3 input (Q via serial exits); shows normalized pressed mask and explicit R/D/L/U/A/B labels. `audiotest` emits one isolated test tone and waits for serial input to stop. Use only on a known audio-capable board with no other audio owner. `ioprobe_c` polls joystick and optionally emits a short manually controlled test tone when T is typed, S stops; Q exits. No audio write until explicit T, and only if A6 family detected.
