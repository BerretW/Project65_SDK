; STARHUNT: original turn-based sprite collection game.
; Default text/sprite mode, serial WASD to move, Q or ESC to leave.
.setcpu "65C02"
.include "p65.inc"

P65_HEADER
    JSR PICO_CLEAR
    BCC :+
    JMP no_video
:
    LDA PICO_CONTROL
    STA old_control
    AND #$F7            ; sprites are not drawn in native text80
    STA PICO_CONTROL
    LDA PICO_REG_COLOR
    STA old_color
    LDA #$07
    JSR PICO_COLOR
    JSR PICO_CLEAR
    STZ px
    STZ py
    STZ score
    LDA #1
    STA visible
    LDX #0
@upload_player:
    LDA player_packet,X
    STA PICO_DATA
    INX
    CPX #40
    BNE @upload_player
    LDX #0
@upload_target:
    LDA target_packet,X
    STA PICO_DATA
    INX
    CPX #40
    BNE @upload_target
    JSR draw_target
    OS_PRINTLN instructions
@turn:
    JSR ROM_GETC
    CMP #27
    BEQ quit
    AND #$DF
    CMP #'Q'
    BEQ quit
    CMP #'W'
    BNE @down
    LDA py
    BEQ @turn
    DEC py
    BRA @moved
@down:
    CMP #'S'
    BNE @left
    LDA py
    CMP #9
    BEQ @turn
    INC py
    BRA @moved
@left:
    CMP #'A'
    BNE @right
    LDA px
    BEQ @turn
    DEC px
    BRA @moved
@right:
    CMP #'D'
    BNE @turn
    LDA px
    CMP #15
    BEQ @turn
    INC px
@moved:
    JSR draw_player
    LDX score
    LDA px
    CMP target_x,X
    BNE @turn
    LDA py
    CMP target_y,X
    BNE @turn
    INC score
    OS_PRINTLN collected
    LDA score
    CMP #3
    BEQ won
    JSR draw_target
    BRA @turn
won:
    OS_PRINTLN win_msg
quit:
    ; Sprite clear is explicit; clearing the text screen does not hide them.
    STZ visible
    JSR draw_player
    LDA score         ; use a legal target index for hiding, including after win
    CMP #3
    BCC :+
    DEC score
:
    JSR draw_target
    LDA old_control
    STA PICO_CONTROL
    LDA old_color
    JSR PICO_COLOR
    JSR PICO_CLEAR
    LDA #1
    STA visible
    RTS
no_video:
    OS_PRINTLN missing
    RTS

draw_player:
    LDA px
    LDY py
    LDX #0
    BRA move_sprite
draw_target:
    LDX score
    LDA target_x,X
    LDY target_y,X
    LDX #1
move_sprite:
    ; A,Y are grid coordinates. Each cell is 16 logical pixels.
    ASL A
    ASL A
    ASL A
    ASL A
    STA sprite_x
    TYA
    ASL A
    ASL A
    ASL A
    ASL A
    CLC
    ADC #32
    STA sprite_y
    LDA #$1B
    STA PICO_DATA
    LDA #$02
    STA PICO_DATA
    STX PICO_DATA
    LDA sprite_x
    STA PICO_DATA
    STZ PICO_DATA
    LDA sprite_y
    STA PICO_DATA
    LDA visible
    STA PICO_DATA
    RTS
.segment "RODATA"
instructions: .asciiz "STARHUNT: WASD, collect 3 stars; Q quits."
collected: .asciiz "STAR COLLECTED"
win_msg: .asciiz "ALL STARS FOUND!"
missing: .asciiz "PICOVGA REQUIRED"
px: .byte 0
py: .byte 0
score: .byte 0
sprite_x: .byte 0
sprite_y: .byte 0
old_control: .byte 0
old_color: .byte 0
visible: .byte 1
target_x: .byte 3, 10, 5
target_y: .byte 2, 6, 8
; ESC, upload mono sprite, ID, X lo/hi, Y, palette index, 32 bytes, enabled.
player_packet:
    .byte $1B,$01,0,0,0,32,2
    .byte $00,$00,$01,$80,$03,$C0,$07,$E0
    .byte $0F,$F0,$1F,$F8,$3F,$FC,$7F,$FE
    .byte $7F,$FE,$3F,$FC,$1F,$F8,$0F,$F0
    .byte $07,$E0,$03,$C0,$01,$80,$00,$00
    .byte 1
target_packet:
    .byte $1B,$01,1,48,0,64,7
    .byte $01,$80,$01,$80,$03,$C0,$03,$C0
    .byte $FF,$FF,$7F,$FE,$3F,$FC,$1F,$F8
    .byte $0F,$F0,$1F,$F8,$3C,$3C,$70,$0E
    .byte $60,$06,$40,$02,$00,$00,$00,$00
    .byte 1
