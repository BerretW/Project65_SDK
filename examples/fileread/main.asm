.setcpu "65C02"
.include "p65.inc"

; VFS structures and buffers must live outside the bank window.
req = $1800
path = $1810
buffer = $1880
index = $18C0
error_code = $18C1

P65_HEADER
    LDX #VFS_REQ_SIZE-1
@zero:
    STZ req,X
    DEX
    BPL @zero
    LDX #0
@path:
    LDA filename,X
    STA path,X
    INX
    CMP #0
    BNE @path
    LDA #<path
    STA req+VFS_REQ_PATH
    LDA #>path
    STA req+VFS_REQ_PATH+1
    LDA #VFS_OPEN_READ
    STA req+VFS_REQ_FLAGS
    P65_VFS VFS_OP_OPEN, req
    BCS failed
@read:
    LDA #<buffer
    STA req+VFS_REQ_BUFFER
    LDA #>buffer
    STA req+VFS_REQ_BUFFER+1
    LDA #64
    STA req+VFS_REQ_COUNT
    STZ req+VFS_REQ_COUNT+1
    P65_VFS VFS_OP_READ, req
    BCS @read_failed
    LDA req+VFS_REQ_DONE
    BEQ @close
    STZ index
@print:
    LDX index
    LDA buffer,X
    CMP #13
    BEQ @put
    CMP #10
    BEQ @put
    CMP #32
    BCC @replace
    CMP #127
    BCC @put
@replace:
    LDA #'.'
@put:
    JSR ROM_PUTC
    INC index
    LDA index
    CMP req+VFS_REQ_DONE
    BCC @print
    BRA @read
@close:
    P65_VFS VFS_OP_CLOSE, req
    BCS failed
    JSR ROM_PUTNL
    OS_PRINTLN done_msg
    RTS
@read_failed:
    STA error_code
    P65_VFS VFS_OP_CLOSE, req
    LDA error_code
failed:
    PHA
    OS_PRINT error_msg
    PLA
    JSR ROM_PRTBYTE
    JSR ROM_PUTNL
    RTS
.segment "RODATA"
filename: .asciiz "RAM:/DEMO"
done_msg: .asciiz "FILE READ OK"
error_msg: .asciiz "VFS ERROR "
