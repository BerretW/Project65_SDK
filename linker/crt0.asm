.setcpu "65C02"
.include "kernel_api.inc"
.export __STARTUP__ : absolute = 1
.export _p65_putc, _p65_puts, _p65_getc, _p65_scan
.import _main, zerobss
.ifdef SDK_LEGACY_SP
    .importzp sp
    c_sp = sp
.else
    .importzp c_sp
.endif
.segment "HEADER"
    .res 64, 0
.segment "STARTUP"
    ; Fixed RAM $5600-$5DFF is reserved for the software stack.
    LDA #<$5E00
    STA c_sp
    LDA #>$5E00
    STA c_sp+1
    JSR zerobss
    JSR _main
    RTS
.segment "CODE"
_p65_putc:
    JMP ROM_PUTC
_p65_puts:
    JMP ROM_PUTS
_p65_getc:
    JMP ROM_GETC
_p65_scan:
    JMP ROM_SCAN
