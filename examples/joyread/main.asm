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
    LDA #' '
    JSR ROM_PUTC
    LDX #0
@labels:
    LDA $1800
    AND masks,X
    BEQ @skip
    LDA labels,X
    JSR ROM_PUTC
@skip:
    INX
    CPX #6
    BNE @labels
    JSR ROM_PUTNL
scan:
    JSR ROM_SCAN
    BCS loop
    AND #$DF
    CMP #'Q'
    BNE loop
    RTS
.segment "RODATA"
message: .asciiz "CS3 JOYSTICK: PRESSED MASK + RDLUAB (Q QUITS)"
masks: .byte P65_JOY_RIGHT,P65_JOY_DOWN,P65_JOY_LEFT,P65_JOY_UP,P65_JOY_A,P65_JOY_B
labels: .byte "RDLUAB"
