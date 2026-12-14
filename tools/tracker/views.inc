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
    clc
    adc #3
    sta footer_page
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
    cpy #$40                       ; Shift+L
    jeq mark_range
    cpy #$1c
    jeq clear_range
    cpy #$7a                       ; Shift+D
    jeq clone_position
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
    lda marked
    jne copy_block
    sta clip_width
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
    jmp paste_block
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
    ldy #1
@position:
    lda #0
    cpx heard_pos
    bne :+
    lda playing
    cmp #1
    beq @playing
    lda #0
    beq :+
@playing:
    lda #$be
:
    sta (screen_ptr),y
    iny
    lda #0
    cpx position
    bne :+
    lda #$80
:
    sta highlight
    lda hundreds+1,x
    jsr put_digit
    lda tens+1,x
    jsr put_digit
    lda units+1,x
    jsr put_digit
    iny
    iny
    iny
    cpx PROJECT+5
    bcs @blank
    stx tile
    lda ORDER,x
    tax
    jsr pattern_high
    jsr put_digit
    jsr pattern_low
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
    bit highlight
    bpl :+
    stx step_index
    tax
    lda selection,x
    ldx step_index
:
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
    jsr field_color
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
    jsr field_color
    ldy #9
    sta (screen_ptr),y
    inc tile
    jsr field_highlight
    ldx pitch
    lda pitch_sign,x
    jsr field_color
    ldy #14
    sta (screen_ptr),y
    iny
    lda pitch_tens,x
    jsr field_color
    sta (screen_ptr),y
    iny
    lda pitch_units,x
    jsr field_color
    sta (screen_ptr),y
    ; Render one of eight two-character-wide envelope columns per pass.
    ; Both pitch and level selections light up the matching bar.
    lda field
    ora #1
    cmp tile
    bne :+
    lda #$80
    sta highlight
:
    lda tile
    sec
    sbc #5
    tax
    lda control
    asl a
    asl a
    asl a
    tay
.repeat 8, line
    lda envelope+line,y
    ora highlight
    sta INST_SCR+40*(6+line)+21,x
    sta INST_SCR+40*(6+line)+22,x
.endrepeat
    rts

field_color:
    bit highlight
    bpl :+
    stx step_index
    tax
    lda selection,x
    ldx step_index
:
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

; IDs stop at $9f. Compute the two digits in the UI to save 320 bytes
; of lookup tables. The low digit consumes X.
pattern_high:
    txa
    lsr a
    lsr a
    lsr a
    lsr a
    ora #16
    rts
pattern_low:
    txa
    and #15
    tax
    lda hex_codes,x
    rts

header:
    lda #0
    sta draw_row
    ldx pat
    jsr pattern_high
    ora #$80
    sta SCR+45
    jsr pattern_low
    ora #$80
    sta SCR+46
    jsr patch_number
    lda hex_codes,y
    ora #$80
    sta SCR+54
    ldx volume
    lda hex_codes,x
    ora #$80
    sta SCR+61
    ldx octave
    lda note_octaves-24,x
    ora #$80
    sta SCR+68
    lda advance
    ora #16
    ora #$80
    sta SCR+76
    ldx BPM
    bne @bpm
    ldx PROJECT+4
    lda #20                     ; TCK
    sta SCR+100
    lda #35
    sta SCR+101
    lda #43
    bne @tempo
@bpm:
    lda #34                     ; BPM
    sta SCR+100
    lda #48
    sta SCR+101
    lda #45
@tempo:
    sta SCR+102
    lda hundreds,x
    ora #$80
    sta SCR+103
    lda tens,x
    ora #$80
    sta SCR+104
    lda units,x
    ora #$80
    sta SCR+105
    lda SWING
    ora #16
    ora #$80
    sta SCR+111
    lda slot
    cmp #10
    bcc :+
    lda #$8d
    bne @slot
:
    ora #16
    ora #$80
@slot:
    sta SCR+116
    lda dirty
    beq :+
    lda #$8a
:
    sta SCR+117
    lda link
    beq :+
    lda #$ac
:
    sta SCR+78
    lda follow
    beq :+
    lda #$a6
:
    sta SCR+79
    ; The file field occupies the final 15 columns of the status strip.
    ldx #0
@filename:
    lda filename,x
    cmp #$9b
    beq @pad
    sec
    sbc #32
    sta SCR+945,x
    inx
    bne @filename
@pad:
    lda #0
@space:
    cpx #15
    bcs @meters
    sta SCR+945,x
    inx
    bne @space
@meters:
    lda file_mode
    bne @status
    ; Two character rows hold six 16-level VU meters. The footer follows
    ; the view except on Help, where the space is used for the key legend.
    lda view
    cmp #3
    beq @status
    lda #0
    sta screen_ptr
    lda footer_page
    sta screen_ptr+1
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
    lda #0
    beq @show
@off:
    lda #$8d
@show:
    sta SCR+120,y
    lda vu_offset,x
    clc
    adc #<(SCR+840)
    tay
    stx tile
    lda meter,x
    tax
    lda vu_high,x
    sta (screen_ptr),y
    tya
    clc
    adc #40
    tay
    lda vu_low,x
    sta (screen_ptr),y
    ldx tile
    dex
    bpl @mute
@status:
    ldx playing
    lda transport_icon,x
    sta SCR+921
    ldy status
    bne :+
    ldy marked
    beq @transport
    ldy #25
    bne :+
@transport:
    ldy loop_in
    beq @normal_status
    ldy #2
    bne :+
@normal_status:
    ldy playing
:
    tya
    asl a
    tay
    lda status_messages,y
    sta screen_ptr
    lda status_messages+1,y
    sta screen_ptr+1
    ldy #0
    ldx #0
@text:
    lda (screen_ptr),y
    beq @clear
    sec
    sbc #32
    sta SCR+923,x
    iny
    inx
    bne @text
@clear:
    lda #0
@fill:
    sta SCR+923,x
    inx
    cpx #14
    bcc @fill
    ldx position
    lda view
    cmp #1
    beq :+
    lda playing
    cmp #1
    bne :+
    ldx heard_pos
:
    lda hundreds+1,x
    ora #$80
    sta SCR+85
    lda tens+1,x
    ora #$80
    sta SCR+86
    lda units+1,x
    ora #$80
    sta SCR+87
    ldx PROJECT+5
    lda hundreds,x
    sta SCR+89
    lda tens,x
    sta SCR+90
    lda units,x
    sta SCR+91
    lda #13
    ldx playing
    beq :+
    ldx heard_pat
    jsr pattern_high
    sta SCR+97
    jsr pattern_low
    jmp @low
:
    sta SCR+97
@low:
    sta SCR+98
    lda undo_count
    ora #16
    sta SCR+939
    lda redo_count
    ora #16
    sta SCR+942
    jsr show_dimensions
    jmp show_range

transport_icon: .byte $c6,$be,$c7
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
