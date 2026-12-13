; Never write-open an existing project. Stage a replacement alongside
; the original and verify it against the editor before the first rename.
; All CIO calls run with base RAM visible and the transport stopped.
verifying: .byte 0
save_status: .byte 0
created: .byte 0
rename_to: .byte 0
operation: .byte 0
xio_name: .res 29,0            ; D1:12345678.ANT,12345678.BAK + EOL

; Y indexes the fixed five-byte extensions starting at ant_ext.
TMP_EXT = temp_suffix-ant_ext
BAK_EXT = backup_suffix-ant_ext
.assert BAK_EXT+4 <= 255, error, "Extension table too large"

save_existing:
    ; Preserve any unrelated files or remnants of a previous interruption.
    ldy #BAK_EXT
    jsr check_unused
    jcs disk_done
    ldy #TMP_EXT
    jsr check_unused
    jcs disk_done
    jsr write_verified
    bcs @discard
    ldy #0
    ldx #BAK_EXT
    jsr rename_file             ; original -> backup
    tya
    bmi @discard
    ldy #TMP_EXT
    ldx #0
    jsr rename_file             ; verified temp -> project
    tya
    bmi @rollback
    ldy #BAK_EXT
    jsr delete_file
    tya
    bpl @done
    lda #20                     ; new file installed, backup also remains
    sta save_status
@done:
    jsr use_ant
    jmp accept_file
@rollback:
    ldy #BAK_EXT
    ldx #0
    jsr rename_file
    tya
    bpl @discard
    ; Keep both complete files when the disk cannot restore the old name.
    lda #18
    jmp disk_done
@discard:
    lda created
    jeq disk_error
    ldy #TMP_EXT
    jsr delete_file
    jmp disk_error

check_unused:
    jsr set_extension
    lda #4
    jsr open_file
    cpy #170
    beq @free
    tya
    bmi @error
    jsr close_file
    lda #19
    sec
    rts
@error:
    lda #5
    sec
    rts
@free:
    clc
    rts

save_new:
    ; A fresh filename also works with handlers lacking DOS rename.
    jsr write_verified
    bcc @accept
    lda created
    jeq disk_error
    ldy #0
    jsr delete_file
    jmp disk_error
@accept:
    jmp accept_file

; Carry clear only after a full write, close, readback, EOF and close.
write_verified:
    lda #0
    sta created
    lda #3
    sta save_status
    lda #8
    jsr open_file
    tya
    jmi @error
    inc created
    lda bank_pair
    sta staged_pair
    lda CAPACITY
    sta disk_capacity
    cio_buffer PROJECT, SIZE
    lda #11
    jsr transfer
    jsr finish_transfer
    jcs @error
    lda #4
    sta io_command
    jsr open_file
    tya
    jmi @error
    inc verifying
    cio_buffer STAGING, SIZE
    lda #7
    jsr transfer
    tya
    jmi @close
    ldx #0
@page:
.repeat SIZE / 256, page
    lda STAGING+page*256,x
    cmp PROJECT+page*256,x
    jne @bad
.endrepeat
    inx
    jne @page
    ldx #<(SIZE-1)
@tail:
    lda STAGING+(SIZE & $ff00),x
    cmp PROJECT+(SIZE & $ff00),x
    bne @bad
    dex
    bpl @tail
    ldy #1
    jsr finish_transfer
    bcs @error
    lda #8
    sta io_command
    clc
    rts
@bad:
@close:
    jsr close_file
@error:
    sec
    rts

finish_transfer:
    cpy #1
    bne @fail
    lda disk_capacity
    cmp #160
    bne @end
    jsr transfer_banks
    cpy #1
    bne @fail
@end:
    lda verifying
    beq @close
    cio_buffer DISK_BUFFER, 1
    lda #7
    jsr transfer
    cpy #136
    bne @fail
@close:
    jsr close_file
    cpy #128
    rts
@fail:
    jsr restore_port
    jsr close_file
    sec
    rts

; Atari DOS XIO 32 takes D1:OLD.EXT,NEW.EXT. XIO 33 takes just
; the qualified path. Neither command accepts user-supplied wildcards.
delete_file:
    lda #33
    bne special
rename_file:
    stx rename_to
    lda #32
special:
    sta operation
    jsr set_extension
    ldx #0
@source:
    lda target,x
    sta xio_name,x
    cmp #$9b
    beq @end
    inx
    bne @source
@end:
    lda operation
    cmp #33
    beq @issue
    lda #','
    sta xio_name,x
    inx
    txa
    pha
    ldy rename_to
    jsr set_extension
    pla
    tax
    ldy #3
@dest:
    lda target,y
    sta xio_name,x
    inx
    iny
    cmp #$9b
    bne @dest
@issue:
    cio_buffer xio_name, 0
    lda #0
    sta IOCB+10,x
    sta IOCB+11,x
    lda operation
    jmp transfer
