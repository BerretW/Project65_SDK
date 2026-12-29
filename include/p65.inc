; Project65 SDK convenience macros, ca65 / 65C02.
.include "kernel_api.inc"
.macro P65_HEADER
    .segment "HEADER"
    .res 64, 0
    .segment "CODE"
.endmacro

; Call a routine in another logical bank of this module.
.macro P65_CALL_BANK bank, address
    JSR OS_MOD_CALL
    .byte 0, bank
    .addr address
.endmacro

; Fixed RAM VFS request (must not be inside EXRAM).
.macro P65_VFS op, request
    LDX #op
    LDA #<request
    LDY #>request
    JSR OS_VFS
.endmacro

; Terminal service from SHELL.P65. Parameters A/Y as documented for op.
.macro P65_TERM op
    LDX #op
    JSR OS_IFACE_CALL
    .byte IFACE_TERMINAL, TERM_VERSION
.endmacro
