; Read-only joystick helpers. Project65 standard: CS3 on BigBoard V11.2.1 / V12.
; Standard bit order (active-low): R,D,L,U,A,B,unused,unused.
; Alternate non-standard hardware: define P65_JOY_PORT/masks before including.
; Legacy VIA is opt-in (P65_JOY_PORT=$C010) only on machines without SPI;
; caller must configure inputs/latch separately. This header NEVER writes VIA.
.ifndef P65_JOYSTICK_INC
P65_JOYSTICK_INC = 1
.ifndef P65_JOY_PORT
P65_JOY_PORT = $C030
.endif
.ifndef P65_JOY_RIGHT
P65_JOY_RIGHT = $80
.endif
.ifndef P65_JOY_DOWN
P65_JOY_DOWN = $40
.endif
.ifndef P65_JOY_LEFT
P65_JOY_LEFT = $20
.endif
.ifndef P65_JOY_UP
P65_JOY_UP = $10
.endif
.ifndef P65_JOY_A
P65_JOY_A = $08
.endif
.ifndef P65_JOY_B
P65_JOY_B = $04
.endif
P65_JOY_MASK = P65_JOY_RIGHT | P65_JOY_DOWN | P65_JOY_LEFT | P65_JOY_UP | P65_JOY_A | P65_JOY_B
; A=pressed bits (active high), X/Y unchanged.
.macro P65_JOY_READ
    LDA P65_JOY_PORT
    EOR #$FF
    AND #P65_JOY_MASK
.endmacro
.endif
