; Shift+D in Song. The disk buffer is free outside CIO and stays visible
; across both XE windows. First use it as a map, then to bridge banks.
clone_position:
    ldx position
    cpx PROJECT+5
    bcc :+
    rts
:
    lda #0
    ldx #159
@clear:
    sta DISK_BUFFER,x
    dex
    cpx #$ff
    bne @clear
    ldx #0
@protect:
    ldy ORDER,x                 ; also protect hidden positions
    lda #1
    sta DISK_BUFFER,y
    inx
    cpx #192
    bne @protect
    lda #0
    sta candidate
@find:
    ldy candidate
    lda DISK_BUFFER,y
    bne @skip
    tya
    ldx #0
    jsr row_address
    ldy #0
@check:
    lda (data_ptr),y
    bne @skip
    iny
    cpy #192
    bne @check
    beq @found
@skip:
    inc candidate
    lda candidate
    cmp max_patterns
    bcc @find
    lda #21                     ; no spare pattern
    sta status
    rts
@found:
    jsr restore_port
    ldx position
    lda ORDER,x
    pha
    jsr stage_pattern
    lda candidate
    sta pat
    jsr write_staged
    jsr restore_port
    ldy #197
    pla
    sta (history_ptr),y         ; original assignment for the clone record
    lda #22
    sta status
    lda #0
    sta follow
    jsr publish_clone
    jmp pattern_view

; A clone has one extra byte beyond the regular pattern snapshot.
; On undo detach the position BEFORE clearing the pattern. On redo
; expose the new assignment only AFTER publishing its complete data.
detach_clone:
    ldy #197
    lda (history_ptr),y
    cmp #$ff
    beq @done
    sta pat
    ldx position
    sta ORDER,x
@done:
    rts

publish_clone:
    ldy #197
    lda (history_ptr),y
    cmp #$ff
    beq @done
    jsr restore_port
    lda #$fe
    sta shadow
    ldx position
    lda pat
    sta ORDER,x
@done:
    rts

stage_pattern:
    ldx #0
    jsr row_address
    ldy #0
@read:
    lda (data_ptr),y
    sta DISK_BUFFER,y
    iny
    cpy #192
    bne @read
    jmp restore_port

write_staged:
    jsr remember_pattern
    lda pat
    ldx #0
    jsr row_address
    ldy #0
@write:
    lda DISK_BUFFER,y
    sta (data_ptr),y
    iny
    cpy #192
    bne @write
    rts
