; PicoVGA optional six-voice synthesizer / ca65.
; Include after p65.inc or kernel_api.inc. All helpers clobber A, flags,
; preserve X/Y, do not change IRQ state. Complete packets must not interleave.
; P65_AUDIO_BEGIN is for runtime payloads; supply exactly N bytes yourself.
.ifndef P65_AUDIO_INC
P65_AUDIO_INC = 1
P65_AUDIO_TONE = 1
P65_AUDIO_NOISE = 2
P65_AUDIO_ENVELOPE = 4
.macro P65_AUDIO_BEGIN opcode, count
    LDA #$1B
    STA PICO_DATA
    LDA #$09
    STA PICO_DATA
    LDA #opcode
    STA PICO_DATA
    LDA #count
    STA PICO_DATA
.endmacro
.macro P65_AUDIO_BYTE val
    LDA #val
    STA PICO_DATA
.endmacro
.macro P65_AUDIO_ALL_OFF
    P65_AUDIO_BEGIN 0, 0
.endmacro
.macro P65_AUDIO_MASTER enabled
    P65_AUDIO_BEGIN 5, 1
    P65_AUDIO_BYTE enabled
.endmacro
.macro P65_AUDIO_VOICE voice, hz, stereo, flags
    .assert (voice) >= 0 .and (voice) < 6, error, "voice out of range"
    .assert (hz) >= 0 .and (hz) <= 16000, error, "frequency out of range"
    P65_AUDIO_BEGIN 1, 5
    P65_AUDIO_BYTE voice
    P65_AUDIO_BYTE <(hz)
    P65_AUDIO_BYTE >(hz)
    P65_AUDIO_BYTE stereo
    P65_AUDIO_BYTE flags
.endmacro
.macro P65_AUDIO_NOISE_FREQ group, hz
    P65_AUDIO_BEGIN 2, 3
    P65_AUDIO_BYTE group
    P65_AUDIO_BYTE <(hz)
    P65_AUDIO_BYTE >(hz)
.endmacro
.macro P65_AUDIO_ENV group, shape, step
    P65_AUDIO_BEGIN 3, 4
    P65_AUDIO_BYTE group
    P65_AUDIO_BYTE shape
    P65_AUDIO_BYTE <(step)
    P65_AUDIO_BYTE >(step)
.endmacro
.macro P65_AUDIO_RETRIGGER group
    P65_AUDIO_BEGIN 4, 1
    P65_AUDIO_BYTE group
.endmacro
.endif
