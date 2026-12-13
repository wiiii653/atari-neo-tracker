; Use CIO's DOS-format directory records. The cache and screen are only
; live while the editor is stopped, with base RAM visible. A normal load
; can freely reuse STAGING after the selected path has been copied out.
DIRECTORY_SCREEN = STAGING
DIRECTORY_CACHE = STAGING+$400
DIRECTORY_LIMIT = 128
DIRECTORY_ROWS = 16
DIRECTORY_RECORD = DISK_BUFFER
.assert DIRECTORY_SCREEN+1024 <= DIRECTORY_CACHE, error, "Directory screen overlaps cache"
.assert DIRECTORY_CACHE+DIRECTORY_LIMIT*16 <= STAGING+SIZE, error, "Directory cache exceeds staging"

directory_active: .byte 0
directory_count: .byte 0
directory_choice: .byte 0
directory_top: .byte 0
directory_item: .byte 0
directory_flags: .byte 0        ; 0 complete, 1 read error, 2 cache full
directory_path: .byte "D1:*.*",$9b

browse_directory:
    jsr stop
    jsr restore_port
    lda #1
    sta directory_active
    lda #0
    sta directory_count
    sta directory_choice
    sta directory_top
    sta directory_flags
    lda #$40                    ; leave OS VBI active during CIO
    sta NMIEN
    ldx #$10
    lda IOCB,x
    cmp #$ff
    bne @error
    cio_buffer directory_path, 0
    lda #6                      ; OPEN directory, DOS-compatible records
    sta IOCB+10,x
    lda #0
    sta IOCB+11,x
    lda #3
    jsr transfer
    tya
    bmi @failed
@read:
    ; Clear fields first so a short record cannot reuse the last suffix.
    lda #0
    sta DIRECTORY_RECORD+10
    sta DIRECTORY_RECORD+11
    sta DIRECTORY_RECORD+12
    cio_buffer DIRECTORY_RECORD, 64
    lda #5                      ; GET RECORD, ATASCII EOL
    jsr transfer
    cpy #136
    beq @close
    tya
    bmi @failed
    jsr cache_directory_entry
    lda directory_count
    cmp #DIRECTORY_LIMIT
    bcc @read
    lda #2
    sta directory_flags
@close:
    jsr close_file
    tya
    bpl @ready
    bmi @error
@failed:
    jsr close_file
@error:
    lda #1
    sta directory_flags
    lda #0
    sta directory_count
@ready:
    jsr draw_directory
    lda #>DIRECTORY_SCREEN
    sta title_page
    sta body_page
    lda #<(DIRECTORY_SCREEN+800)
    sta footer_lo
    lda #>(DIRECTORY_SCREEN+800)
    sta footer_page
    lda #$c0
    sta NMIEN
    rts

; Standard DOS entries have two marker bytes, the 8-character padded
; basename, the three extension characters and a sector count.
cache_directory_entry:
    lda DIRECTORY_RECORD
    cmp #' '
    beq @marker
    cmp #'*'
    jne @skip
@marker:
    lda DIRECTORY_RECORD+1
    cmp #' '
    jne @skip
    ldy #0
    lda DIRECTORY_RECORD+10
    cmp #'A'
    beq @extension
    cmp #'V'
    bne @skip
    lda file_mode
    cmp #4
    bne @skip
    ldy #5
@extension:
    ldx #0
@match:
    lda DIRECTORY_RECORD+10,x
    cmp ant_ext+1,y
    bne @skip
    iny
    inx
    cpx #3
    bne @match
    lda DIRECTORY_RECORD+2
    cmp #'A'
    bcc @skip
    cmp #'Z'+1
    bcs @skip
    lda directory_count
    jsr directory_address
    ldy #0
@name:
    lda DIRECTORY_RECORD+2,y
    cmp #' '
    beq @suffix
    cmp #'0'
    bcc @skip
    cmp #'9'+1
    bcc @letter
    cmp #'A'
    bcc @skip
    cmp #'Z'+1
    bcs @skip
@letter:
    sta (data_ptr),y
    iny
    cpy #8
    bcc @name
@suffix:
    ; Verify the rest of the basename is padding, rather than a second
    ; token from a volume label or summary.
    sty directory_item
@padding:
    cpy #8
    beq @copy_suffix
    lda DIRECTORY_RECORD+2,y
    cmp #' '
    bne @skip
    iny
    bne @padding
@copy_suffix:
    ldy directory_item
    lda #'.'
    sta (data_ptr),y
    iny
    ldx #0
@copy:
    lda DIRECTORY_RECORD+10,x
    sta (data_ptr),y
    iny
    inx
    cpx #3
    bne @copy
    lda #$9b
    sta (data_ptr),y
    inc directory_count
@skip:
    rts

directory_address:
    ; Sixteen bytes per cached entry, addressed by a seven-bit index.
    pha
    asl a
    asl a
    asl a
    asl a
    sta data_ptr
    pla
    lsr a
    lsr a
    lsr a
    lsr a
    clc
    adc #>DIRECTORY_CACHE
    sta data_ptr+1
    rts

directory_key:
    cpy #$1c                    ; Esc returns to the typed filename
    beq leave_directory
    lda directory_count
    beq @done
    cpy #$0c
    beq choose_directory_entry
    cpy #$8e
    beq @up
    cpy #$8f
    bne @done
    ldx directory_choice
    inx
    cpx directory_count
    bcs @done
    stx directory_choice
    txa
    sec
    sbc directory_top
    cmp #DIRECTORY_ROWS
    bcc @redraw
    inc directory_top
    bne @redraw
@up:
    lda directory_choice
    beq @done
    dec directory_choice
    lda directory_choice
    cmp directory_top
    bcs @redraw
    sta directory_top
@redraw:
    jmp draw_directory
@done:
    rts

choose_directory_entry:
    lda directory_choice
    jsr directory_address
    ldy #0
@copy:
    lda (data_ptr),y
    sta target+3,y
    cmp #'.'
    bne :+
    sty name_len
:
    iny
    cmp #$9b
    bne @copy
    lda #0
    sta name_selected
    sta suffix_pos
    lda #10
    sta target_slot
    jsr leave_directory
    lda file_mode
    cmp #4
    jeq submit_target
    rts                         ; Save still requires Return and overwrite confirmation

leave_directory:
    lda #0
    sta directory_active
    ldx view
    lda screen_pages,x
    sta title_page
    sta body_page
    lda #<FILE_PANEL
    sta footer_lo
    lda #>FILE_PANEL
    sta footer_page
    jmp draw_prompt

draw_directory:
    lda #0
    tax
@clear:
.repeat 4, page
    sta DIRECTORY_SCREEN+page*256,x
.endrepeat
    inx
    bne @clear
    ldx #0
@heading:
    lda directory_heading,x
    sec
    sbc #32
    sta DIRECTORY_SCREEN+2,x
    inx
    cpx #directory_hint-directory_heading
    bne @heading
    ldx #0
@help:
    lda directory_hint,x
    sec
    sbc #32
    sta DIRECTORY_SCREEN+882,x
    inx
    cpx #directory_empty-directory_hint
    bne @help
    lda directory_flags
    cmp #2
    beq @limited
    cmp #1
    beq @error
    lda directory_count
    bne @list
    ldx #0
    beq @message
@error:
    ldx #directory_error-directory_empty
    bne @message
@limited:
    ldx #directory_limited-directory_empty
@message:
    ldy #0
@message_char:
    lda directory_empty,x
    beq @list
    sec
    sbc #32
    sta DIRECTORY_SCREEN+804,y
    inx
    iny
    bne @message_char
@list:
    lda #<(DIRECTORY_SCREEN+122)
    sta screen_ptr
    lda #>(DIRECTORY_SCREEN+122)
    sta screen_ptr+1
    lda directory_top
    sta directory_item
@row:
    lda directory_item
    cmp directory_count
    bcs @done
    jsr directory_address
    ldy #0
@character:
    lda (data_ptr),y
    cmp #$9b
    beq @next
    sec
    sbc #32
    ldx directory_item
    cpx directory_choice
    bne :+
    tax
    lda selection,x
:
    sta (screen_ptr),y
    iny
    bne @character
@next:
    inc directory_item
    lda screen_ptr
    clc
    adc #40
    sta screen_ptr
    bcc :+
    inc screen_ptr+1
:
    lda directory_item
    sec
    sbc directory_top
    cmp #DIRECTORY_ROWS
    bcc @row
@done:
    rts

directory_heading: .byte "D1: PROJECT FILES"
directory_hint: .byte "UP/DOWN    ENTER SELECT    ESC BACK"
directory_empty: .asciiz "NO MATCHING PROJECTS ON D1"
directory_error: .asciiz "NO DIRECTORY - TYPE A FILENAME"
directory_limited: .asciiz "SHOWING FIRST 128 PROJECTS"
