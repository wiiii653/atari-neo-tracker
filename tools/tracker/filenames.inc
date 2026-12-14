; Native filenames are D1: followed by a DOS basename and a fixed suffix.
; Keep the active name separate until the entire disk operation succeeds.
FILE_PANEL = STATE+128
.assert FILE_PANEL+120 <= candidate, error, "Filename panel overlaps clone scratch"

filename: .byte "D1:TRACKER.ANT",$9b,0
target:   .byte "D1:TRACKER.ANT",$9b,0
default_name: .byte "TRACKER"
ant_ext: .byte ".ANT",$9b
old_ext: .byte ".V35",$9b
temp_suffix: .byte ".TMP",$9b
backup_suffix: .byte ".BAK",$9b
file_mode: .byte 0              ; 0 editor, 4 load, 8 save
name_len: .byte 0
name_selected: .byte 0
suffix_pos: .byte 0             ; optional explicitly typed extension
file_confirm: .byte 0
target_slot: .byte 0            ; 0..9 preset, 10 custom

select_slot:
    stx slot
    ldy #0
@name:
    lda default_name,y
    sta filename+3,y
    iny
    cpy #7
    bne @name
    txa
    beq @suffix
    ora #$30
    sta filename+3,y
    iny
@suffix:
    ldx #0
@copy:
    lda ant_ext,x
    sta filename+3,y
    iny
    inx
    cpx #5
    bne @copy
    rts

load:
    lda #4
    bne open_prompt
save:
    lda #8
open_prompt:
    sta file_mode
    lda #0
    sta status
    sta new_pending
    sta file_confirm
    sta suffix_pos
    lda slot
    sta target_slot
    lda #1
    sta name_selected
    ldx #15
@copy:
    lda filename,x
    sta target,x
    dex
    bpl @copy
    ldx #0
@len:
    lda target+3,x
    cmp #'.'
    beq @ready
    inx
    bne @len
@ready:
    stx name_len
    jsr use_ant                  ; default to ANT even after importing V35
    jsr draw_prompt
    lda #<FILE_PANEL
    sta footer_lo
    lda #>FILE_PANEL
    sta footer_page
    rts

close_prompt:
    lda #0
    sta file_mode
    sta file_confirm
    lda #<(SCR+800)
    sta footer_lo
    lda view
    jmp switch_view

file_key:
    lda directory_active
    jne directory_key
    cpy #$1c                    ; Esc
    jeq close_prompt
    lda file_confirm
    beq @edit
    tya
    jmi @ignore
    and #$3f
    cmp #$23                    ; N
    jeq close_prompt
    cmp #$2b                    ; Y
    jne @ignore
    jmp submit_file
@edit:
    cpy #$95                    ; Ctrl+B lists files on D1
    jeq browse_directory
    cpy #$0c
    jeq submit_target
    cpy #$2c                    ; Tab selects the legacy suffix for reads
    jeq @tab
    cpy #$34
    jeq @erase
    cpy #$22                    ; optional period before ANT or V35
    bne :+
    lda name_len
    jeq @ignore
    lda #1
    sta suffix_pos
    rts
:
    tya
    jmi @ignore
    and #$3f                    ; shifted and plain letters are equivalent
    tax
    lda name_keys,x
    jeq @ignore
    ldy suffix_pos
    jne suffix_key
    ldx name_len
    ldy name_selected
    beq :+
    ldx #0
:
    cpx #8
    bcs @ignore
    cpx #0
    bne :+
    cmp #'A'
    bcc @ignore
:
    sta target+3,x
    inx
    jmp @changed
@erase:
    lda #0
    sta suffix_pos
    ldx name_len
    beq @ignore
    dex
@changed:
    ; Preserve the selected extension even when the basename grows.
    ldy name_len
    lda target+4,y
    stx name_len
    ldy #0
    sty name_selected
    ldy #10
    sty target_slot
    cmp #'V'
    beq @old
    bne @ant
@tab:
    lda file_mode
    cmp #4
    bne @ignore
    lda #0
    sta suffix_pos
    ldx name_len
    lda target+4,x
    cmp #'V'
    beq @ant
@old:
    jsr use_old
    jmp draw_prompt
@ant:
    jsr use_ant
    jmp draw_prompt
@ignore:
    rts

submit_target:
    lda name_len
    beq @ignore
    lda file_mode
    cmp #8
    jeq submit_file
    lda dirty
    jeq submit_file
    jmp confirm_file
@ignore:
    rts

; The suffix is already visible. Consume it without appending its
; characters to a short basename. On load, .V35 is equivalent to Tab.
suffix_key:
    cpy #1
    bne @done
    inc suffix_pos
    cmp #'V'
    bne @ant
    lda file_mode
    cmp #4
    bne @done
    jsr use_old
    jmp draw_prompt
@ant:
    cmp #'A'
    bne @done
    jsr use_ant
    jmp draw_prompt
@done:
    rts

use_ant:
    ldy #0
    beq set_extension
use_old:
    ldy #5
set_extension:
    ldx name_len
@copy:
    lda ant_ext,y
    sta target+3,x
    iny
    inx
    cmp #$9b
    bne @copy
    rts

confirm_file:
    lda #1
    sta file_confirm
draw_prompt:
    lda #0
    ldx #119
@clear:
    sta FILE_PANEL,x
    dex
    bpl @clear
    ldx #0
    lda file_confirm
    beq @title
    ldx #2
@title:
    lda file_mode
    cmp #8
    bne :+
    inx
:
    lda prompt_offsets,x
    tay
    ldx #0
@caption:
    lda prompts,y
    beq @field
    sec
    sbc #32
    sta FILE_PANEL+1,x
    iny
    inx
    bne @caption
@field:
    ldx #0
@path:
    lda target,x
    cmp #$9b
    beq @hint
    sec
    sbc #32
    tay
    lda name_selected
    beq @normal
    lda file_confirm
    bne @normal
    txa
    sec
    sbc #3
    cmp name_len
    bcs @normal
    lda selection,y
    jmp @draw
@normal:
    tya
    ora #$80
@draw:
    sta FILE_PANEL+42,x
    inx
    bne @path
@hint:
    lda file_mode
    cmp #8
    bne @confirm
    ldy #0
    lda CAPACITY
    cmp #32
    beq :+
    ldy #12
:
    ldx #0
@size:
    lda size_text,y
    sec
    sbc #32
    sta FILE_PANEL+64,x
    iny
    inx
    cpx #12
    bne @size
@confirm:
    ldy #hint_yes-prompts
    lda file_confirm
    bne @write
    ldy #hint_load-prompts
    lda file_mode
    cmp #4
    beq @write
    ldy #hint_save-prompts
@write:
    ldx #0
@help:
    lda prompts,y
    beq @done
    sec
    sbc #32
    sta FILE_PANEL+81,x
    iny
    inx
    bne @help
@done:
    rts

size_text: .byte "XL  32 PATS ","XE 160 PATS "
prompt_offsets: .byte 0, save_title-prompts, dirty_title-prompts, overwrite_title-prompts
prompts:
    .asciiz "LOAD   TYPE 1-8 CHARS OR KEEP NAME"
save_title: .asciiz "SAVE   TYPE 1-8 CHARS OR KEEP NAME"
dirty_title: .asciiz "DISCARD UNSAVED EDITS AND LOAD?"
overwrite_title: .asciiz "OVERWRITE THIS FILE?"
hint_load: .asciiz "C-B FILES   ENTER LOAD   TAB ANT/V35"
hint_save: .asciiz "C-B FILES   ENTER SAVE   ESC BACK"
hint_yes: .asciiz "Y YES   N OR ESC CANCEL"
.assert *-prompts <= 256, error, "Prompt text exceeds one index"
