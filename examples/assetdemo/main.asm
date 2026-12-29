.setcpu "65C02"
.include "p65.inc"

P65_HEADER
    JSR PICO_CLEAR
    BCC :+
    RTS
:
    LDA PICO_CONTROL
    STA old_control
    AND #$F7
    STA PICO_CONTROL
    ; Reserve palette 15 for this demo; upload all 16 RGB333 entries.
    LDX #0
    LDY #0
@palette:
    LDA #$1B
    STA PICO_DATA
    LDA #$06
    STA PICO_DATA
    LDA #15
    STA PICO_DATA
    STX PICO_DATA
    LDA sdk_asset_palette,Y
    STA PICO_DATA
    INY
    LDA sdk_asset_palette,Y
    STA PICO_DATA
    INY
    INX
    CPX #16
    BNE @palette
    ; Assign palette 15 to sprite 0.
    LDA #$1B
    STA PICO_DATA
    LDA #$07
    STA PICO_DATA
    STZ PICO_DATA
    LDA #15
    STA PICO_DATA
    ; Upload a multicolor sprite at (144, 112).
    LDX #0
@header:
    LDA upload_header,X
    STA PICO_DATA
    INX
    CPX #6
    BNE @header
    LDX #0
@pixels:
    LDA sdk_asset_pixels,X
    STA PICO_DATA
    INX
    CPX #128
    BNE @pixels
    LDA #1
    STA PICO_DATA
    OS_PRINTLN message
    JSR ROM_GETC
    LDX #0
@hide:
    LDA hide_packet,X
    STA PICO_DATA
    INX
    CPX #7
    BNE @hide
    LDA #$1B
    STA PICO_DATA
    LDA #$07
    STA PICO_DATA
    STZ PICO_DATA
    STZ PICO_DATA
    LDA old_control
    STA PICO_CONTROL
    RTS
.segment "RODATA"
old_control: .byte 0
message: .asciiz "ASSET EDITOR SPRITE - press a key to exit"
upload_header: .byte $1B,$03,0,144,0,112
hide_packet: .byte $1B,$02,0,144,0,112,0
.include "asset.inc65"
