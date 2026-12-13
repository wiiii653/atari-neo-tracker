.macro cio_buffer location, length
    ldx #$10
    lda #<(location)
    sta IOCB+4,x
    lda #>(location)
    sta IOCB+5,x
    lda #<(length)
    sta IOCB+8,x
    lda #>(length)
    sta IOCB+9,x
.endmacro

.macro check_cells location, pages
    lda #<(location)
    sta data_ptr
    lda #>(location)
    sta data_ptr+1
    ldx #pages
    jsr validate_cells
.endmacro

; Four XE banks form two pairs. All OS calls, display DMA, state and
; editor code live outside the banked window. Always restore the OS bank.
restore_port:
    lda base_port
    sta PORTB
    rts

detect_xe:
    lda PORTB
    sta base_port
    lda #32
    sta max_patterns
    ; Check for aliases, restoring the probe bytes on every model.
    lda BANK_CELLS
    pha
    ldx #3
@mark:
    lda bank_ports,x
    sta PORTB
    lda BANK_CELLS
    pha
    stx BANK_CELLS
    dex
    bpl @mark
    jsr restore_port
    lda #$ff
    sta BANK_CELLS
    ldy #160
    ldx #0
@restore:
    lda bank_ports,x
    sta PORTB
    cpx BANK_CELLS
    beq :+
    ldy #32
:
    pla
    sta BANK_CELLS
    inx
    cpx #4
    bne @restore
    jsr restore_port
    pla
    sta BANK_CELLS
    sty max_patterns
    rts
bank_ports: .byte $e3,$e7,$eb,$ef

activate_patterns:
    lda CAPACITY
    cmp #160
    bne @blank
    lda staged_pair
    sta bank_pair
    rts
@blank:
    lda max_patterns
    cmp #160
    jne @done
    ldx #1
@bank:
    lda bank_ports,x
    eor bank_pair
    sta PORTB
    lda #0
    tay
@clear:
.repeat BANK_BYTES / 256, page
    sta BANK_CELLS+page*256,y
.endrepeat
    iny
    jne @clear
    dex
    jpl @bank
    jmp restore_port
@done:
    rts

; V037 starts with the same 1542 bytes as V035 except for the signature.
; V036's 48 order entries are expanded before validation.
submit_file:
    jsr stop
    lda #$40                    ; leave OS VBI active during disk I/O
    sta NMIEN
    ldx #$10
    lda IOCB,x
    cmp #$ff
    jne disk_error
    lda file_mode
    sta io_command
    ldx #0
    stx verifying
    cmp #4
    beq @load
    lda file_confirm
    jne save_existing
    ; A write-open truncates. Probe read-only and fail closed on any
    ; error other than file not found. Only explicit Y may replace a file.
    lda #4
    jsr open_file
    cpy #170
    jeq save_new
    tya
    jmi disk_error
    jsr close_file
    tya
    jmi disk_error
    lda #$c0
    sta NMIEN
    jmp confirm_file
@load:
    lda #4
    jsr open_file
    cpy #170
    bne @opened
    ldx name_len
    lda target+4,x
    cmp #'V'
    jeq disk_error
    jsr use_old                 ; missing .ANT only, never on a corrupt read
    lda #4
    jsr open_file
@opened:
    tya
    jmi disk_error
    jsr read_base
@extended:
    cpy #1
    bne @close
    lda disk_capacity
    cmp #160
    bne @size
    jsr transfer_banks
    cpy #1
    bne @close
@size:
    ; An incorrect capacity byte must not silently discard two XE banks.
    cio_buffer DISK_BUFFER, 1
    lda #7
    jsr transfer
    cpy #136                     ; CIO end of file
    beq :+
    tya
    bmi @close
    ldy #6                       ; trailing bytes
    bne @close
:
    ldy #1
@close:
    sty io_result
    jsr restore_port
    jsr close_file
    tya
    bmi disk_error
    lda io_result
    cmp #1
    bne read_failed
accept_file:
    ldx #15
@accept:
    lda target,x
    sta filename,x
    dex
    bpl @accept
    lda target_slot
    sta slot
    lda io_command
    cmp #4
    beq commit_read
    lda #0
    sta dirty
    lda save_status
    bne disk_done
read_failed:
    cmp #6
    beq disk_done
    cmp #15
    beq disk_done
    bne disk_error
commit_read:
    jsr commit
    ldx name_len
    lda target+4,x
    cmp #'V'
    bne :+
    lda #17
    bne disk_done
:
    lda #4
    bne disk_done

open_file:
    ldx #$10
    sta IOCB+10,x
    lda #<target
    sta IOCB+4,x
    lda #>target
    sta IOCB+5,x
    lda #0
    sta IOCB+11,x
    lda #3
    jsr transfer
    ; A failed OPEN can still claim the IOCB. Release it before trying
    ; another extension or opening a new file, retaining the OPEN status.
    tya
    bpl @ready
    pha
    jsr close_file
    pla
    tay
@ready:
    rts
close_file:
    lda #12
transfer:
    ldx #$10
    sta IOCB+2,x
    jmp CIOV
disk_error:
    lda #5
disk_done:
    sta status
    jsr close_prompt
    lda #$c0
    sta NMIEN
    jmp init_sound

.include "save.inc"
.include "directory.inc"

read_base:
    jsr defaults
    cio_buffer STAGING, OLD_SIZE
    lda #7
    jsr transfer
    tya
    jmi @return
    ldx #2
@signature:
    lda STAGING,x
    cmp signature,x
    jne invalid
    dex
    bpl @signature
    lda STAGING+3
    sta disk_version
    cmp #'5'
    beq @legacy
    cmp #'6'
    beq @v36
    cmp #'7'
    jne invalid
    cio_buffer STAGING+OLD_SIZE, SIZE-OLD_SIZE
    lda #7
    jsr transfer
    tya
    bmi @return
    jmp validate
@v36:
    cio_buffer STAGING+OLD_SIZE, V36_SIZE-OLD_SIZE
    lda #7
    jsr transfer
    tya
    bmi @return
    ; Move the 320 patch bytes backwards across the enlarged order.
    ldx #63
@tail:
    lda STAGING+V36_SIZE-64,x
    sta STAGING+WAVES-PROJECT+256,x
    dex
    bpl @tail
    ldx #0
@body:
    dex
    lda STAGING+V36_SIZE-320,x
    sta STAGING+WAVES-PROJECT,x
    cpx #0
    bne @body
    ldx #48
@fill:
    txa
    and #15
    sta STAGING+ORDER-PROJECT,x
    inx
    cpx #192
    bne @fill
@legacy:
    lda #'7'
    sta STAGING+3
    jmp validate
@return:
    rts

invalid:
    ldy #6
    rts

validate:
    lda STAGING+4
    cmp #12
    bcc invalid
    cmp #76
    bcs invalid
    lda STAGING+5
    beq invalid
    cmp #193
    bcs invalid
    ldx disk_version
    cpx #'7'
    beq @modern
    cmp #49
    bcs invalid
    cpx #'6'
    beq @modern
    cmp #9
    bcs invalid
@modern:
    lda STAGING+BPM-PROJECT
    beq :+
    cmp #40
    bcc invalid
    cmp #251
    bcs invalid
:
    lda STAGING+SWING-PROJECT
    cmp #7
    bcs invalid
    lda STAGING+CAPACITY-PROJECT
    cmp #32
    beq @capacity
    cmp #160
    bne invalid
    cmp max_patterns
    beq @capacity
    ldy #15
    rts
@capacity:
    sta disk_capacity
    ldx #0
@order:
    lda STAGING+ORDER-PROJECT,x
    cmp disk_capacity
    jcs invalid
    ldy disk_version
    cpy #'7'
    beq :+
    cmp #16
    jcs invalid
:
    inx
    cpx #192
    bne @order
    ldx #15
@params:
    lda STAGING+WAVES-PROJECT,x
    cmp #8
    jcs invalid
    lda STAGING+FADES-PROJECT,x
    cmp #3
    jcs invalid
    lda STAGING+RATES-PROJECT,x
    cmp #4
    jcs invalid
    lda STAGING+LOOPS-PROJECT,x
    cmp #2
    jcs invalid
    dex
    bpl @params
    ldx #0
@shapes:
    txa
    and #8
    tay
    lda STAGING+SHAPES-PROJECT,x
    cmp shape_limits,y
    jcs invalid
    inx
    bne @shapes
    lda bank_pair
    eor #8
    sta staged_pair
    check_cells STAGING+6, 12
    cpy #1
    bne :+
    check_cells STAGING+EXTRA-PROJECT, 12
:
    rts

validate_cells:
    ldy #0
@pair:
    lda (data_ptr),y
    beq @next
    cmp #1
    bne @note
    lda disk_version
    cmp #'5'
    jeq invalid
    jmp @next
@note:
    cmp #24
    jcc invalid
    cmp #96
    jcs invalid
    iny
    lda disk_version
    cmp #'5'
    bne :+
    lda (data_ptr),y
    cmp #$30
    jcs invalid
:
    lda (data_ptr),y
    and #15
    jeq invalid
    dey
@next:
    iny
    iny
    bne @pair
    inc data_ptr+1
    dex
    bne @pair
    ldy #1
    rts

; Copy through a small base-RAM buffer. DOS, including SIO callbacks, sees
; the normal PORTB value even when an I/O request fails.
transfer_banks:
    lda #0
    sta bank_index
@bank:
    lda #>BANK_CELLS
    sta bank_page
@chunk:
    lda io_command
    cmp #4
    beq @read
    jsr exchange_page
@read:
    cio_buffer DISK_BUFFER, 256
    lda #11
    ldx io_command
    cpx #4
    bne :+
    lda #7
:
    jsr transfer
    tya
    bmi @return
    lda io_command
    cmp #4
    bne @next
    lda verifying
    bne @compare
    check_cells DISK_BUFFER, 1
    cpy #1
    bne @return
@compare:
    jsr exchange_page
    cpy #1
    bne @return
@next:
    inc bank_page
    lda bank_page
    cmp #>(BANK_CELLS+BANK_BYTES)
    bcc @chunk
    inc bank_index
    lda bank_index
    cmp #2
    bcc @bank
    ldy #1
@return:
    rts

exchange_page:
    lda #0
    sta data_ptr
    lda bank_page
    sta data_ptr+1
    ldx bank_index
    lda bank_ports,x
    eor staged_pair
    sta PORTB
    ldy #0
    lda io_command
    cmp #4
    beq @load
@save:
    lda (data_ptr),y
    sta DISK_BUFFER,y
    iny
    bne @save
    jmp restore_port
@load:
    lda verifying
    bne @verify
@copy:
    lda DISK_BUFFER,y
    sta (data_ptr),y
    iny
    bne @copy
    beq @ok
@verify:
    lda DISK_BUFFER,y
    cmp (data_ptr),y
    bne @bad
    iny
    bne @verify
@ok:
    ldy #1
    jmp restore_port
@bad:
    ldy #144
    jmp restore_port
