; Four PAL music interrupts. ANTIC schedules the active display and the
; OS dispatches the immediate VBI. Keep the existing OS handler for input,
; system timers and display shadows. Both vectors remain in base memory.
install_audio:
    lda #$40
    sta NMIEN
    lda #<music_dli
    sta VDSLST
    lda #>music_dli
    sta VDSLST+1
    lda VVBLKI
    sta previous_vbi
    lda VVBLKI+1
    sta previous_vbi+1
    lda #6
    ldx #>music_vbi
    ldy #<music_vbi
    jsr SETVBV
    lda #$c0
    sta NMIEN
    rts

music_dli:
    pha
    txa
    pha
    tya
    pha
    cld
    lda audio_on
    beq @exit
    ; Start each chip in its own scanline. Target the same point in
    ; the raster even when character DMA changes the NMI entry latency.
    lda VCOUNT
    ldx #9
    cmp #32
    bcc @tick
    ldx #48
    cmp #64
    bcc @tick
    ldx #87
@tick:
    jsr music_tick
@exit:
    pla
    tay
    pla
    tax
    pla
    rti

music_vbi:
    ; The OS has already stacked the interrupted registers.
    lda audio_on
    beq @chain
    cld
    ldx #126
    jsr music_tick
@chain:
    jmp (previous_vbi)

music_tick:
    ; The four deadlines are PAL VCOUNT 9,48,87,126, 78 lines apart.
    ; Wait only for this interrupt's own deadline. A late entry cannot
    ; wait for the next frame. WSYNC removes sub-scanline entry jitter.
@align:
    cpx VCOUNT
    beq @ready
    bcs @align
@ready:
    jsr publish

    ; A DLI may interrupt an editor copy in either 16 KiB XE window.
    lda PORTB
    pha
    jsr restore_port
    lda data_ptr
    pha
    lda data_ptr+1
    pha
    lda playing
    beq @preview
    lda age
    bne :+
    jsr show_position
:
    inc age
    lda age
    cmp row_ticks
    bcc @render
    jsr next_row
    jmp @render
@preview:
    inc age
    lda age
    cmp #48
    bcc @render
    jsr stop
    jmp @restore
@render:
    jsr update
@restore:
    pla
    sta data_ptr+1
    pla
    sta data_ptr
    pla
    sta PORTB
    rts

; The transport computes the next row one update ahead. Report a row
; to the editor only when its first packet reaches the chips.
show_position:
    lda play_row
    sta heard_row
    lda play_pat
    sta heard_pat
    lda play_pos
    sta heard_pos
    lda #1
    sta follow_pending
    rts

; One fixed write sequence for each POKEY. Keep AUDCTL, keyboard and
; timer registers untouched. The low joined channel has no volume.
publish:
.repeat 2, chip
    sta WSYNC
.repeat 8, reg
.if reg <> 1
    lda packet+chip*$10+reg
    sta POKEY+chip*$10+reg
.endif
.endrepeat
.endrepeat
    rts
