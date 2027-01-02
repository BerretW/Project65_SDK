.setcpu "65C02"
.include "p65.inc"
.include "p65_joystick.inc"
P65_HEADER
    OS_PRINTLN message
    LDA #$FF
    STA $1800
loop:
    P65_JOY_READ
    CMP $1800
    BEQ scan
    STA $1800
    JSR ROM_PRTBYTE
    JSR ROM_PUTNL
scan:
    JSR ROM_SCAN
    BCS loop
    AND #$DF
    CMP #'Q'
    BNE loop
    RTS
.segment "RODATA"
message: .asciiz "CS3 JOYSTICK (Q QUITS)"
