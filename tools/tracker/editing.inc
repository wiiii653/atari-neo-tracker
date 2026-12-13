; History pages contain one affected pattern, order or instrument.
; Swap the saved bytes in place so the same page also serves as redo.
remember_pattern:
    jsr restore_port
    lda pat
    jsr remember                 ; snapshot the old capacity before promotion
    lda pat
    cmp #32
    bcc :+
    lda #160
    sta CAPACITY
:
    rts
remember_order:
    lda #$ff
    bne remember
remember_patch:
    jsr patch_number
    ora #$c0
remember:
    sta edit_id
    lda #0
    sta redo_count
    sta swap_mode
    lda #1
    sta dirty
    jsr history_page
    ldy #255
    lda edit_id
    sta (history_ptr),y
    dey
    lda row
    sta (history_ptr),y
    dey
    lda column
    sta (history_ptr),y
    dey
    lda position
    sta (history_ptr),y
    jsr copy_history
    jsr restore_port
    jsr freeze_edit
    lda undo_count
    cmp #8
    bcs advance_history
    inc undo_count
advance_history:
    inc history_head
    lda history_head
    and #7
    sta history_head
    rts
history_page:
    lda #0
    sta history_ptr
    lda history_head
    clc
    adc #>HISTORY
    sta history_ptr+1
    rts

undo:
    lda undo_count
    beq empty_history
    dec undo_count
    inc redo_count
    dec history_head
    lda history_head
    and #7
    sta history_head
    lda #12
    bne recall
empty_history:
    lda #14
    sta status
    rts
redo:
    lda redo_count
    beq empty_history
    dec redo_count
    inc undo_count
    lda #13
recall:
    sta status
    sta swap_mode
    sta dirty
    jsr history_page
    ldy #255
    lda (history_ptr),y
    sta edit_id
    dey
    lda (history_ptr),y
    sta row
    dey
    lda (history_ptr),y
    sta column
    dey
    lda (history_ptr),y
    sta position
    lda edit_id
    cmp #$ff
    beq @song
    cmp #$c0
    bcs @patch
    sta pat
    jsr pattern_view
    jmp @apply
@patch:
    asl a
    asl a
    asl a
    asl a
    sta instrument
    jsr instrument_view
    jmp @apply
@song:
    jsr song_view
@apply:
    ; Swapping overwrites the undo page. Take a separate before-image
    ; first, using the same packed layout as a normal history record.
    lda audio_on
    beq @swap
    lda #<UNDO_IMAGE
    sta history_ptr
    lda #>UNDO_IMAGE
    sta history_ptr+1
    lda #0
    sta swap_mode
    jsr copy_history
    jsr restore_port
    jsr freeze_edit
    jsr history_page
    lda status
    sta swap_mode
@swap:
    jsr copy_history
    lda status
    cmp #13
    jeq advance_history
    rts

; The audio ISR reads this page instead of half-written cells, order
; entries or instrument parameters until main publishes with one store.
freeze_edit:
    lda history_ptr
    sta snapshot
    lda history_ptr+1
    sta snapshot+1
    lda edit_id
    sta shadow
    rts

.macro history_byte addr
    lda addr
    ldx swap_mode
    beq :+
    pha
    lda (history_ptr),y
    sta addr
    pla
:
    sta (history_ptr),y
    iny
.endmacro

copy_history:
    ; The first edit above $1f can promote either the pattern or order.
    ; Swap capacity with the same record before mapping an XE bank.
    ldy #196
    history_byte CAPACITY
    lda edit_id
    cmp #$ff
    beq @order
    cmp #$c0
    jcs history_patch
    ldx #0
    jsr row_address
    jmp copy_region
@order:
    ldy #192
    history_byte PROJECT+4
    history_byte PROJECT+5
    history_byte BPM
    history_byte SWING
    lda #<ORDER
    sta data_ptr
    lda #>ORDER
    sta data_ptr+1
copy_region:
    ldy #0
    lda swap_mode
    bne @swap
@save:
    lda (data_ptr),y
    sta (history_ptr),y
    iny
    cpy #192
    bne @save
    rts
@swap:
    lda (data_ptr),y
    tax
    lda (history_ptr),y
    sta (data_ptr),y
    txa
    sta (history_ptr),y
    iny
    cpy #192
    bne @swap
    rts

history_patch:
    jsr patch_number
    ldy #0
    ldx patch
.repeat 4, param
    lda WAVES+16*param,x
    pha
    lda swap_mode
    beq :+
    lda (history_ptr),y
    sta WAVES+16*param,x
:
    pla
    sta (history_ptr),y
    iny
.endrepeat
    ldx instrument
@shape:
    lda SHAPES,x
    pha
    lda swap_mode
    beq :+
    lda (history_ptr),y
    sta SHAPES,x
:
    pla
    sta (history_ptr),y
    inx
    iny
    cpy #20
    bne @shape
    rts

help:
    lda view
    cmp #3
    beq close_help
    sta previous_view
    lda #3
    jmp switch_view
close_help:
    lda previous_view
    jmp switch_view

play_from_here:
    ldx position
    cpx PROJECT+5
    bcs @done
    lda #0
    sta audio_on
    stx play_pos
    lda #1
    sta playing
    jmp restart_transport
@done:
    rts

toggle_follow:
    lda follow
    eor #1
    sta follow
    rts
toggle_solo:
    ldx column
    lda voice_bit,x
    cmp solo
    bne :+
    lda #0
:
    sta solo
    rts

next_advance:
    lda advance
    beq @one
    asl a
    cmp #9
    bcc @set
    lda #0
    beq @set
@one:
    lda #1
@set:
    sta advance
    rts

lane_start:
    ldx #0
    lda pat
    jsr row_address
    lda column
    asl a
    tay
    ldx #0
    rts
copy_lane:
    jsr lane_start
@read:
    lda (data_ptr),y
    sta LANE_COPY,x
    iny
    inx
    lda (data_ptr),y
    sta LANE_COPY,x
    tya
    clc
    adc #11
    tay
    inx
    cpx #32
    bne @read
    stx has_lane
    lda #7
    sta status
    rts
paste_lane:
    lda has_lane
    beq @done
    jsr remember_pattern
    jsr lane_start
@write:
    lda LANE_COPY,x
    sta (data_ptr),y
    iny
    inx
    lda LANE_COPY,x
    sta (data_ptr),y
    tya
    clc
    adc #11
    tay
    inx
    cpx #32
    bne @write
    lda #8
    sta status
@done:
    rts

insert_cell:
    lda #12
    bne shift_lane
remove_cell:
    lda #244
shift_lane:
    sta delta
    jsr remember_pattern
    jsr lane_start
    tya
    clc
    ldx row
    adc row_offset,x
    sta lane_value
    lda delta
    bmi @remove
    tya
    clc
    adc #180
    tay
    jmp @move
@remove:
    tya
    clc
    adc #180
    ldy lane_value
    sta lane_value
@move:
    cpy lane_value
    beq @clear
    sty tile
    tya
    sec
    sbc delta
    tay
    lda (data_ptr),y
    pha
    iny
    lda (data_ptr),y
    dey
    sty step_index
    ldy tile
    iny
    sta (data_ptr),y
    dey
    pla
    sta (data_ptr),y
    ldy step_index
    jmp @move
@clear:
    lda #0
    sta (data_ptr),y
    iny
    sta (data_ptr),y
    rts

transpose_up:
    lda #1
    bne transpose
transpose_down:
    lda #$ff
transpose:
    sta delta
    jsr lane_start
@check:
    lda (data_ptr),y
    cmp #24
    bcc @skip
    clc
    adc delta
    cmp #24
    bcc @invalid
    cmp #96
    bcs @invalid
@skip:
    tya
    clc
    adc #12
    tay
    cpy #192
    bcc @check
    jsr restore_port
    jsr remember_pattern
    jsr lane_start
@write:
    lda (data_ptr),y
    cmp #24
    bcc :+
    clc
    adc delta
    sta (data_ptr),y
:
    tya
    clc
    adc #12
    tay
    cpy #192
    bcc @write
    rts
@invalid:
    lda #16
    sta status
    rts
