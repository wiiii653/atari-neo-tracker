; Pattern and block copies share PAT_COPY. A zero clip_width denotes
; a whole pattern, which always pastes at the origin regardless of cursor.
clip_width: .byte 0
clip_height: .byte 0
marked: .byte 0
anchor_row: .byte 0
anchor_col: .byte 0
top: .byte 0
bottom: .byte 0
first_col: .byte 0
last_col: .byte 0
block_row: .byte 0
block_col: .byte 0

cancel_mark:
    lda #0
    sta marked
    rts
toggle_mark:
    lda marked
    bne cancel_mark
    inc marked
    lda #0
    sta follow                 ; don't move the block at a bar boundary
    lda row
    sta anchor_row
    lda column
    sta anchor_col
    rts

.macro bounds source, anchor, low, high
    lda source
    ldx anchor
    cmp anchor
    bcc :+
    tax
    lda anchor
:
    sta low
    stx high
.endmacro

; Called once per key. A mark belongs to the current pattern only.
update_mark:
    lda marked
    beq @done
    lda key_code
    ldx #mark_key_count-1
@keep:
    cmp mark_keys,x
    beq @update
    dex
    bpl @keep
    jmp cancel_mark
@update:
    bounds row, anchor_row, top, bottom
    bounds column, anchor_col, first_col, last_col
@done:
    rts
mark_keys: .byte $55,$8e,$8f,$86,$87,$46,$4e,$4b,$78,$6a,$a8
mark_key_count = *-mark_keys

; Walk the rectangular region in the fixed 12-byte row layout, packing
; clipboard bytes continuously in X. No live pattern writes until all
; cells pass validation. A failed operation leaves redo and capacity alone.
copy_block:
    lda bottom
    sec
    sbc top
    sta clip_height            ; height minus one
    lda last_col
    sec
    sbc first_col
    clc
    adc #1
    sta clip_width
    sta has_pattern
    lda #7
    sta status
    jsr edit_block
    jmp cancel_mark

paste_block:
    lda has_pattern
    beq @done
    lda clip_width
    beq @whole
    clc
    adc column
    cmp #7
    bcs @outside
    sec
    sbc #1
    sta last_col
    lda column
    sta first_col
    lda row
    sta top
    clc
    adc clip_height
    cmp #16
    bcs @outside
    sta bottom
    jmp @paste
@whole:
    lda #0
    sta first_col
    sta top
    lda #5
    sta last_col
    lda #15
    sta bottom
@paste:
    lda #8
    sta status
    jsr cancel_mark
    jmp edit_block
@outside:
    lda #23
    sta status
@done:
    rts

transpose_up:
    lda #1
    bne adjust_block
transpose_down:
    lda #$ff
adjust_block:
    sta delta
    lda marked
    bne edit_block
    lda column
    sta first_col
    sta last_col
    lda #0
    sta top
    lda #15
    sta bottom
edit_block:
    lda pat
    jsr stage_pattern
    ldx #0
    lda top
    sta block_row
@row:
    lda first_col
    sta block_col
    asl a
    ldy block_row
    clc
    adc row_offset,y
    tay
@cell:
    lda key_code
    cmp #$92
    beq @copy
    cmp #$96
    beq @copy
    cmp #$90
    beq @paste
    cmp #$a5
    bne @adjust
    lda PAT_COPY,x             ; Ctrl+M overlays notes and ties
    beq @next
@paste:
    lda PAT_COPY,x
    sta DISK_BUFFER,y
    lda PAT_COPY+1,x
    sta DISK_BUFFER+1,y
    jmp @next
@copy:
    lda DISK_BUFFER,y
    sta PAT_COPY,x
    lda DISK_BUFFER+1,y
    sta PAT_COPY+1,x
    lda key_code
    cmp #$96                   ; Ctrl+X cuts only an explicit block
    bne @next
    lda #0
    sta DISK_BUFFER,y
    sta DISK_BUFFER+1,y
    beq @next
@adjust:
    lda DISK_BUFFER,y
    cmp #24
    bcc @next
    lda key_code
    cmp #$4b
    beq @volume
    cmp #$78
    beq @volume
    lda DISK_BUFFER,y
    clc
    adc delta
    cmp #24
    bcc @pitch_limit
    cmp #96
    bcs @pitch_limit
    sta DISK_BUFFER,y
    jmp @next
@volume:
    lda DISK_BUFFER+1,y
    clc
    adc delta
    sta DISK_BUFFER+1,y
    and #15
    beq @volume_limit          ; 1-1 or F+1
@next:
    inx
    inx
    iny
    iny
    lda block_col
    inc block_col
    cmp last_col
    jcc @cell
    lda block_row
    inc block_row
    cmp bottom
    jcc @row
    lda key_code
    cmp #$92
    beq @done
    lda pat
    ldx #0
    jsr row_address
    ldy #0
@compare:
    lda (data_ptr),y
    cmp DISK_BUFFER,y
    jne write_staged
    iny
    cpy #192
    bne @compare
@done:
    rts
@pitch_limit:
    lda #16
    bne @error
@volume_limit:
    lda #24
@error:
    sta status
    rts

; Show width x height in decimal beside BLOCK or COPIED.
show_dimensions:
    lda status
    beq @selection
    cmp #7
    bne @done
    lda view
    bne @done
    lda key_code
    cmp #$52                    ; Shift+C uses its own voice clipboard
    beq @done
    lda clip_width
    beq @done
    ldx clip_height
    bpl @size
@selection:
    lda marked
    beq @done
    lda bottom
    sec
    sbc top
    tax
    lda last_col
    sec
    sbc first_col
    clc
    adc #1
@size:
    ora #$90
    sta SCR+930
    lda #$b8
    sta SCR+931
    lda tens+1,x
    ora #$80
    sta SCR+932
    lda units+1,x
    ora #$80
    sta SCR+933
@done:
    rts
