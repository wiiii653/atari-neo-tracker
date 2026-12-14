; One-based inclusive loop points double as the display values.
; A zero end means the ISR still plays the ordinary arrangement.
loop_in: .byte 0
loop_out: .byte 0

clear_range:
    lda #0
    sta loop_out
    sta loop_in
    rts

mark_range:
    lda loop_out
    bne clear_range
    ldx position
    cpx PROJECT+5
    bcs @done
    inx
    lda playing
    bne :+
    jsr stop_preview            ; finish any audition before setting a point
    ldx position
    inx
:
    lda #0
    sta follow
    lda loop_in
    beq @first
    txa
    cmp loop_in
    bcc @first                  ; earlier point replaces the start
    lda #0
    sta audio_on
    stx loop_out
    ldx loop_in
    dex
    stx play_pos
    lda #1
    sta playing
    jmp restart_transport
@first:
    stx loop_in
@done:
    rts

check_range:
    jsr restore_port
    lda PROJECT+5
    cmp loop_in
    bcc clear_range
    cmp loop_out
    bcc clear_range
    rts

; The status strip has space for LOOP 001-192. A pending point reads
; LOOP 001- until the second Shift+L.
show_range:
    ldx loop_in
    beq @done
    lda status
    ora marked
    bne @done
    ldy #9
    jsr @number
    lda #13
    sta SCR+932
    ldx loop_out
    beq @done
    ldy #13
@number:
    lda hundreds,x
    sta SCR+920,y
    lda tens,x
    sta SCR+921,y
    lda units,x
    sta SCR+922,y
@done:
    rts
