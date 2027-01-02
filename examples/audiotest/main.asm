.setcpu "65C02"
.include "p65.inc"
.include "p65_audio.inc"
P65_HEADER
    LDA PICO_BASE+15
    CMP #$A6
    BEQ supported
    RTS
supported:
    OS_PRINTLN message
    P65_AUDIO_ALL_OFF
    P65_AUDIO_MASTER 1
    P65_AUDIO_VOICE 0, 440, $33, P65_AUDIO_TONE
    JSR ROM_GETC
    P65_AUDIO_ALL_OFF
    P65_AUDIO_MASTER 0
done:
    RTS
.segment "RODATA"
message: .asciiz "AUDIO TEST: PRESS ANY SERIAL KEY TO STOP"
