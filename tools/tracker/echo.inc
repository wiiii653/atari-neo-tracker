; Shift+E renders a delayed, quieter answer in the paired voice.
; STEP is the delay in rows. Keep the clipboard, source and instruments.
echo_notes: .byte 0
stereo_echo:
    lda marked
    beq @mark
    lda first_col
    cmp last_col
    beq @bounds
@mark:
    lda #26                     ; mark a single voice
    bne @error
@bounds:
    lda bottom
    clc
    adc advance
    cmp #16
    bcc @prepare
    lda #23                     ; block too big
@error:
    sta status
    rts
@prepare:
    lda pat
    jsr stage_pattern
    ldx top
    lda first_col
    asl a
    clc
    adc row_offset,x
    tay                         ; source byte offset
    lda top
    clc
    adc advance
    tax
    stx block_row
    ldx first_col
    lda opposite,x
    asl a
    ldx block_row
    clc
    adc row_offset,x
    tax                         ; answer byte offset
    lda DISK_BUFFER,y
    cmp #1
    beq @mark                   ; don't detach the start of a held note
    lda top
    sta block_row
    lda #0
    sta echo_notes               ; saw a trigger
@cell:
    lda DISK_BUFFER,x
    bne @busy
    lda DISK_BUFFER,y
    beq @next
    sta DISK_BUFFER,x
    cmp #1
    bne @note
    lda #0
    beq @write
@note:
    inc echo_notes
    lda DISK_BUFFER+1,y
    and #15
    cmp #5
    bcs @reduce
    lda DISK_BUFFER+1,y
    and #$f0
    ora #1
    bne @write
@reduce:
    lda DISK_BUFFER+1,y
    sbc #3                      ; carry set by CMP, instrument unchanged
@write:
    sta DISK_BUFFER+1,x
@next:
    txa
    clc
    adc #12
    tax
    tya
    clc
    adc #12
    tay
    inc block_row
    lda bottom
    cmp block_row
    bcs @cell
    cpx #192
    bcs @ready
    lda DISK_BUFFER,x
    cmp #1                      ; an existing tie would extend the echo
    beq @busy
@ready:
    lda echo_notes
    jeq @mark
    jsr write_staged
    jsr cancel_mark
    lda #28
    sta status
    rts
@busy:
    lda #27
    sta status
    rts
