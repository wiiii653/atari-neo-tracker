; The four screens share the transport and settings rows via ANTIC LMS.
song_view:
    lda #1
    bne switch_view
instrument_view:
    lda #2
    bne switch_view
pattern_view:
    lda #0
switch_view:
    sta view
    tax
    lda screen_pages,x
    sta title_page
    sta body_page
    lda #0
    sta draw_row
    rts

new_song:
    lda #1
    sta new_pending
    lda #10
    sta status
    rts

example_song:
    lda #2
    sta new_pending
    lda #11
    sta status
    rts

confirm_new:
    lda new_pending
    cmp #3
    jeq load_confirmed
    jsr stop
    jsr defaults
    lda new_pending
    cmp #2
    bne @commit
    lda #4
    sta STAGING+5
    lda #0
    sta STAGING+ORDER-PROJECT+2
    lda #2
    sta STAGING+ORDER-PROJECT+3
    ldx #0
@copy:
.repeat 3, pattern
    lda example_data+192*pattern,x
    sta STAGING+6+192*pattern,x
.endrepeat
    inx
    cpx #192
    bne @copy
@commit:
    jsr commit
    lda #0
    sta new_pending
    sta link
    lda #9
    sta dirty
    sta status
    jmp pattern_view

prev_bank:
    lda #16
    bne previous
prev_pattern:
    lda #1
previous:
    sta delta
    lda pat
    sec
    sbc delta
    bcs set_pattern
    adc max_patterns
    jmp set_pattern
next_bank:
    lda #16
    bne forward
next_pattern:
    lda #1
forward:
    clc
    adc pat
    cmp max_patterns
    bcc set_pattern
    sbc max_patterns
set_pattern:
    sta pat
    rts

toggle_tempo:
    jsr remember_order
    lda BPM
    beq :+
    lda #0
    beq @write
:
    lda #128
@write:
    sta BPM
    rts
cycle_swing:
    jsr remember_order
    inc SWING
    lda SWING
    cmp #7
    bcc :+
    lda #0
    sta SWING
:
    rts

; Song position and pattern number are independent.
song_key:
    cpy #$21
    jeq song
    cpy #$2d
    jeq faster
    cpy #$2b
    jeq slower
    cpy #$15
    jeq toggle_tempo
    cpy #$3e
    jeq cycle_swing
    cpy #$36
    beq @back
    cpy #$37
    beq @forward
    cpy #$8e
    beq @up
    cpy #$8f
    beq @down
    cpy #$86
    beq @prev
    cpy #$87
    beq @next
    cpy #$0c
    jeq @edit
    cpy #$00
    jeq @end
    cpy #$7f                       ; Shift+A assigns the open pattern
    jeq @current
    cpy #$3f
    jeq repeat_position
    cpy #$34
    jeq remove_position
    tya
    ldx #9
@digits:
    cmp digits,x
    jeq select_slot
    dex
    bpl @digits
    rts
@back:
    lda #16
    bne @sub
@up:
    lda #1
@sub:
    sta delta
    lda position
    sec
    sbc delta
    bcs @move
    adc #192
    jmp @move
@forward:
    lda #16
    bne @add
@down:
    lda #1
@add:
    clc
    adc position
    cmp #192
    bcc @move
    sbc #192
@move:
    sta position
    rts
@current:
    jsr remember_order
    ldx position
    lda pat
    jmp @assign
@prev:
    jsr remember_order
    ldx position
    lda ORDER,x
    bne :+
    lda max_patterns
:
    sec
    sbc #1
    jmp @assign
@next:
    jsr remember_order
    ldx position
    lda ORDER,x
    clc
    adc #1
    cmp max_patterns
    bcc @assign
    lda #0
@assign:
    sta ORDER,x
    cmp #32
    bcc :+
    lda #160
    sta CAPACITY
:
    cpx PROJECT+5
    bcc @done
    bcs @extend
@end:
    jsr remember_order
@extend:
    lda position
    clc
    adc #1
    sta PROJECT+5
@done:
    rts
@edit:
    ldx position
    lda ORDER,x
    sta pat
    jmp pattern_view

select_slot:
    stx slot
    txa
    beq @default
    ora #$30
    sta suffix
    lda #1
@default:
    tay
    ldx #0
@copy:
    lda extension,x
    sta suffix,y
    iny
    inx
    cpx #5
    bne @copy
    rts

repeat_position:
    ldx PROJECT+5
    cpx #192
    beq @done
    cpx position
    bcc @done
    beq @done
    jsr remember_order
    ldx PROJECT+5
@shift:
    lda ORDER-1,x
    sta ORDER,x
    dex
    cpx position
    bne @shift
    inc position
    inc PROJECT+5
@done:
    rts

remove_position:
    lda PROJECT+5
    cmp #1
    beq @done
    ldx position
    cpx PROJECT+5
    bcs @done
    jsr remember_order
    ldx position
    dec PROJECT+5
@shift:
    cpx PROJECT+5
    bcs @last
    lda ORDER+1,x
    sta ORDER,x
    inx
    bne @shift
@last:
    cpx position
    bne @done
    dec position
@done:
    rts

prev_instrument:
    lda instrument
    sec
    sbc #16
    sta instrument
    rts

prev_field:
    dec field
    bpl @done
    lda #19
    sta field
@done:
    rts
next_field:
    inc field
    lda field
    cmp #20
    bcc @done
    lda #0
    sta field
@done:
    rts

decrease:
    lda #$ff
    bne change_field
increase:
    lda #1
change_field:
    sta delta
    jsr remember_patch
    ldx field
    cpx #4
    bcs @shape
    jsr patch_number
    txa
    asl a
    asl a
    asl a
    asl a
    ora patch
    tay
    lda WAVES,y
    jsr adjust
    sta WAVES,y
    rts
@shape:
    lda shape_order-4,x
    ora instrument
    tay
    lda SHAPES,y
    jsr adjust
    sta SHAPES,y
    rts

adjust:
    clc
    adc delta
    bmi @wrap
    cmp field_limits,x
    bcc @done
    lda #0
    rts
@wrap:
    lda field_limits,x
    sec
    sbc #1
@done:
    rts

patch_number:
    lda instrument
    lsr a
    lsr a
    lsr a
    lsr a
    sta patch
    tay
    rts

; Independent clipboards let a composer move both a phrase and a patch.
copy:
    lda view
    cmp #1
    beq @done
    cmp #2
    beq @patch
    lda pat
    ldx #0
    jsr row_address
    ldy #0
@pattern:
    lda (data_ptr),y
    sta PAT_COPY,y
    iny
    cpy #192
    bne @pattern
    sty has_pattern
    jmp @copied
@patch:
    jsr patch_number
.repeat 4, param
    lda WAVES+16*param,y
    sta INS_COPY+16+param
.endrepeat
    ldy instrument
    ldx #0
@shape:
    lda SHAPES,y
    sta INS_COPY,x
    iny
    inx
    cpx #16
    bne @shape
    stx has_sound
@copied:
    lda #7
    sta status
@done:
    rts

paste:
    lda view
    cmp #1
    beq @done
    cmp #2
    beq @patch
    lda has_pattern
    beq @done
    jsr remember_pattern
    lda pat
    ldx #0
    jsr row_address
    ldy #0
@pattern:
    lda PAT_COPY,y
    sta (data_ptr),y
    iny
    cpy #192
    bne @pattern
    jmp @pasted
@patch:
    lda has_sound
    beq @done
    jsr remember_patch
    jsr patch_number
.repeat 4, param
    lda INS_COPY+16+param
    sta WAVES+16*param,y
.endrepeat
    ldy instrument
    ldx #0
@shape:
    lda INS_COPY,x
    sta SHAPES,y
    iny
    inx
    cpx #16
    bne @shape
@pasted:
    lda #8
    sta status
@done:
    rts

; Draw three positions per pass, one in each column.
draw_order:
    lda screen_lo,x
    sta screen_ptr
    lda screen_hi,x
    clc
    adc #>(SONG_SCR-SCR)
    sta screen_ptr+1
    lda #0
    sta page_base
    lda position
@page:
    cmp #48
    bcc @start
    sbc #48
    pha
    lda page_base
    clc
    adc #48
    sta page_base
    pla
    jmp @page
@start:
    txa
    clc
    adc page_base
    tax
    ldy #0
@position:
    lda #0
    cpx play_pos
    bne :+
    lda playing
    cmp #1
    beq @playing
    lda #0
    beq :+
@playing:
    lda #30
:
    sta (screen_ptr),y
    iny
    lda #0
    cpx position
    bne :+
    lda #$80
:
    sta highlight
    iny
    lda hundreds+1,x
    jsr put_digit
    lda tens+1,x
    jsr put_digit
    lda units+1,x
    jsr put_digit
    iny
    iny
    cpx PROJECT+5
    bcs @blank
    stx tile
    lda ORDER,x
    tax
    lda hex_hi,x
    jsr put_digit
    lda hex_lo,x
    ldx tile
    jmp @write
@blank:
    lda #13
    jsr put_digit
    lda #13
@write:
    jsr put_digit
    tya
    clc
    adc #4
    tay
    txa
    clc
    adc #16
    tax
    cpy #39
    bcc @position
    inc draw_row
    rts
put_digit:
    ora highlight
    sta (screen_ptr),y
    iny
    rts

draw_patch:
    inc draw_row
    cpx #4
    bcc draw_parameter
    cpx #12
    bcc draw_step
    rts

draw_parameter:
    jsr patch_number
    lda #0
    cpx field
    bne :+
    lda #$80
:
    sta highlight
    txa
    asl a
    asl a
    asl a
    asl a
    ora patch
    tay
    lda WAVES,y
    clc
    adc parameter_text,x
    asl a
    asl a
    asl a
    tay
    lda parameter_row,x
    tax
    lda #8
    sta tile
@label:
    lda values,y
    sec
    sbc #32
    ora highlight
    sta INST_SCR+3*40+9,x
    iny
    inx
    dec tile
    bne @label
    rts

draw_step:
    ; Draw level, signed pitch and meter for one envelope step.
    txa
    sec
    sbc #4
    pha
    asl a
    clc
    adc #4
    sta tile
    pla
    ora instrument
    tay
    lda SHAPES,y
    sta control
    lda SHAPES+8,y
    sta pitch
    lda screen_lo+1,x
    sta screen_ptr
    lda screen_hi+1,x
    clc
    adc #>(INST_SCR-SCR)
    sta screen_ptr+1
    jsr field_highlight
    ldx control
    lda hex_codes,x
    ora highlight
    ldy #9
    sta (screen_ptr),y
    inc tile
    jsr field_highlight
    ldx pitch
    lda pitch_sign,x
    ora highlight
    ldy #14
    sta (screen_ptr),y
    iny
    lda pitch_tens,x
    ora highlight
    sta (screen_ptr),y
    iny
    lda pitch_units,x
    ora highlight
    sta (screen_ptr),y
    ldy #21
    ldx #0
@meter:
    lda #14
    cpx control
    bcs :+
    lda #$80
:
    sta (screen_ptr),y
    iny
    inx
    cpx #15
    bne @meter
    rts

field_highlight:
    lda #0
    ldx tile
    cpx field
    bne :+
    lda #$80
:
    sta highlight
    rts

header:
    lda #0
    sta draw_row
    ldx pat
    lda hex_hi,x
    sta SCR+41
    lda hex_lo,x
    sta SCR+42
    jsr patch_number
    lda hex_codes,y
    sta SCR+45
    ldx volume
    lda hex_codes,x
    sta SCR+48
    ldx octave
    lda note_octaves-24,x
    sta SCR+51
    lda advance
    ora #16
    sta SCR+54
    ldx BPM
    bne @bpm
    ldx PROJECT+4
    lda #20
    bne @tempo
@bpm:
    lda #34
@tempo:
    sta SCR+57
    lda hundreds,x
    sta SCR+58
    lda tens,x
    sta SCR+59
    lda units,x
    sta SCR+60
    lda SWING
    ora #16
    sta SCR+63
    lda slot
    ora #16
    sta SCR+66
    lda dirty
    beq :+
    lda #10
:
    sta SCR+67
    lda link
    beq :+
    lda #$ac
:
    sta SCR+69
    lda follow
    beq :+
    lda #$a6
:
    sta SCR+70
    ldx max_patterns
    lda hex_hi-1,x
    sta SCR+78
    lda hex_lo-1,x
    sta SCR+79
    ldx #5
@mute:
    ldy header_offset,x
    lda solo
    beq @normal
    cmp voice_bit,x
    bne @off
    lda #$8b
    bne @show
@normal:
    lda mute,x
    bne @off
    lda meter,x
    beq @show
    ora #$60
    bne @show
@off:
    lda #$8d
@show:
    sta SCR+120,y
    dex
    bpl @mute
    ldy status
    bne :+
    ldy playing
:
    lda status_offsets,y
    tay
    ldx #0
@text:
    lda status_text,y
    beq @clear
    sec
    sbc #32
    sta SCR+80,x
    iny
    inx
    bne @text
@clear:
    lda #0
@fill:
    sta SCR+80,x
    inx
    cpx #16
    bcc @fill
    ldx position
    lda view
    cmp #1
    beq :+
    lda playing
    cmp #1
    bne :+
    ldx play_pos
:
    lda hundreds+1,x
    sta SCR+100
    lda tens+1,x
    sta SCR+101
    lda units+1,x
    sta SCR+102
    ldx PROJECT+5
    lda hundreds,x
    sta SCR+104
    lda tens,x
    sta SCR+105
    lda units,x
    sta SCR+106
    lda #13
    ldx playing
    beq :+
    ldx play_pat
    lda hex_hi,x
    sta SCR+111
    lda hex_lo,x
    jmp @low
:
    sta SCR+111
@low:
    sta SCR+112
    lda undo_count
    ora #16
    sta SCR+115
    lda redo_count
    ora #16
    sta SCR+118
    rts

screen_pages: .byte >SCR, >SONG_SCR, >INST_SCR, >HELP_SCR
field_limits: .byte 8,3,4,2
.repeat 8
    .byte 16,25
.endrepeat
shape_order:
.repeat 8, index
    .byte index,index+8
.endrepeat
parameter_row: .byte 0,40,80,120
parameter_text: .byte 0,8,11,15
values:
    .byte "A PURE  ","8 NOISE ","C BASS  ","2 POLY  "
    .byte "4 POLY  ","6 POLY  ","E TONE  ","0 NOISE "
    .byte "OFF     ","SLOW    ","FAST    "
    .byte "1       ","2       ","4       ","8       "
    .byte "HOLD    ","LOOP    "
pitch_sign:
.repeat 12
    .byte 13
.endrepeat
.repeat 13
    .byte 11
.endrepeat
pitch_tens: .byte 17,17,17,16,16,16,16,16,16,16,16,16,16,16,16,16,16,16,16,16,16,16,17,17,17
pitch_units: .byte 18,17,16,25,24,23,22,21,20,19,18,17,16,17,18,19,20,21,22,23,24,25,16,17,18
