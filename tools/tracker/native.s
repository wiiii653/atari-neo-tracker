.setcpu "6502"
.macpack longbranch

; Atari XL/XE OS and hardware. Keep OS VBI and keyboard IRQ active.
CH      = $02fc
NOCLIK  = $02db
SDLST   = $0230
SDMCTL  = $022f
CHBAS   = $02f4
COLOR0  = $02c4
COLOR3  = $02c7
COLOR1  = $02c5
COLOR2  = $02c6
COLOR4  = $02c8
VDSLST  = $0200
VVBLKI  = $0222
SETVBV  = $e45c
NMIEN   = $d40e
WSYNC   = $d40a
VCOUNT  = $d40b
POKEY   = $d200
CIOV    = $e456
IOCB    = $0340
PORTB   = $d301
STATE   = $2400
PAT_COPY = $2500
INS_COPY = $25c0
LANE_COPY = $2600
DISK_BUFFER = $2700
HISTORY = $2800               ; eight independent 256-byte edit records
SCR     = $3000
SONG_SCR = $3400
INST_SCR = $3800
HELP_SCR = $3c00

; First 16 patterns retain the V035/V036 layout. Extra patterns 16-31
; follow the metadata. Two 12 KiB XE blocks hold patterns 32-159.
PROJECT = $4400
CELLS   = PROJECT+6
OLD_SIZE = 6+8*192
ORDER   = CELLS+16*192
V36_SIZE = ORDER-PROJECT+48+320
WAVES   = ORDER+192
FADES   = WAVES+16
RATES   = FADES+16
LOOPS   = RATES+16
SHAPES  = LOOPS+16
BPM     = SHAPES+256
SWING   = BPM+1
CAPACITY = BPM+2
EXTRA   = BPM+3
SIZE    = EXTRA+16*192-PROJECT
STAGING = $6000
BANK_CELLS = $4000
BANK_BYTES = 64*192

data_ptr = $80
screen_ptr = $82
pat = STATE
row = STATE+1
column = STATE+2
octave = STATE+3
instrument = STATE+4
volume = STATE+5
playing = STATE+6           ; 0 stopped, 1 song, 2 pattern
play_pat = STATE+7
play_row = STATE+8
age = STATE+9
audio_on = STATE+10
status = STATE+11
draw_row = STATE+12
cell = STATE+13
pitch = STATE+14
attenuation = STATE+15
control = STATE+16
io_command = STATE+17
io_result = STATE+18
pitches = STATE+19
timbres = STATE+25
mute = STATE+31
link = STATE+37
view = STATE+38               ; 0 pattern, 1 song, 2 instrument
position = STATE+39
play_pos = STATE+40
field = STATE+41
patch = STATE+42
step_index = STATE+43
has_pattern = STATE+44
has_sound = STATE+45
slot = STATE+46
delta = STATE+47
highlight = STATE+48
new_pending = STATE+49
heard_pat = STATE+50
tile = STATE+52
voice_age = STATE+53
base_port = STATE+59
bank_pair = STATE+60
max_patterns = STATE+61
bank_index = STATE+62
staged_pair = STATE+63
row_ticks = STATE+64
fraction = STATE+65
advance = STATE+67
solo = STATE+68
follow = STATE+69
dirty = STATE+70
key_code = STATE+71
edit_id = STATE+72
history_head = STATE+73
undo_count = STATE+74
redo_count = STATE+75
has_lane = STATE+76
lane_value = STATE+77
meter = STATE+78
disk_version = STATE+84
disk_capacity = STATE+85
bank_page = STATE+86
swap_mode = STATE+87
previous_view = STATE+88
page_base = STATE+89
history_ptr = $84
snapshot = $86              ; stable, read-only while an edit is in progress
UNDO_IMAGE = LANE_COPY+32
.assert UNDO_IMAGE+197 <= DISK_BUFFER, error, "Undo image overlaps disk buffer"
shadow = STATE+90           ; $fe idle, $ff order, $c0..cf patch, 0..159 pattern
follow_pending = STATE+91
heard_pos = STATE+92
audio_step = STATE+93
audio_level = STATE+94
audio_pitch = STATE+95
audio_mode = STATE+96
heard_row = STATE+97
audio_loop = STATE+98
audio_fade = STATE+99
audio_wave = STATE+100
audio_saved = STATE+101
previous_vbi = STATE+102
candidate = STATE+248
packet = STATE+104          ; same register offsets as the two physical chips
.assert packet+$18 <= PAT_COPY, error, "Audio packet overlaps clipboard"
.assert PROJECT+SIZE <= STAGING, error, "Project overlaps staging"
.assert STAGING+SIZE <= $8000, error, "Staging overlaps code"
.assert INS_COPY+20 <= LANE_COPY, error, "Overlapping clipboards"

.segment "CODE"
start:
    cld
    ldx #127
    lda #0
@state:
    sta STATE,x
    dex
    bpl @state
    lda #$fe
    sta shadow
    jsr detect_xe
    lda #1
    sta advance
    jsr blank_project
    lda #48
    sta octave
    lda #10
    sta volume
    lda #<display_list
    sta SDLST
    lda #>display_list
    sta SDLST+1
    lda #$22
    sta SDMCTL
    ; ANTIC 4. Each glyph uses four shades, with PF3 as the accent.
    lda #$20
    sta CHBAS
    lda #$02
    sta COLOR0
    lda #0
    sta COLOR1
    lda #$0c
    sta COLOR2
    lda #$1e
    sta COLOR3
    lda #$06
    sta COLOR4
    lda #1
    sta NOCLIK
    lda #$ff
    sta CH
    jsr init_sound
    jsr install_audio
    jmp main

display_list:
    ; PAL ANTIC begins at line 8. Three DLIs at 14, 90 and 170 plus
    ; the immediate VBI at 248. The middle DLI waits two extra lines.
    .byte $e0,$70,$00,$44
    .byte <SCR
title_page: .byte >SCR
    .byte $4e
    .word HELP_SCR+960
    .byte $44
    .word SCR+40
    .byte 4
    .byte $4e
    .word SCR+960
    .byte $4e
    .word SONG_SCR+960
    .byte $44,120
body_page: .byte >SCR
; The first body line starts at 51. End lines 90 and 170 request DLIs.
.repeat 16, i
    .byte 4 + $80 * ((i = 3) .or (i = 13))
.endrepeat
    .byte $4e
    .word INST_SCR+960
    .byte $4e
    .word SCR+960
    .byte $44
footer_lo: .byte <(SCR+800)
footer_page: .byte >(SCR+800)
    .byte 4,4
    .byte $4e
    .word HELP_SCR+960
    .byte $44
    .word SCR+920
    .byte $41
    .word display_list
.assert (display_list >> 10) = ((* - 1) >> 10), lderror, "ANTIC list crosses 1 KiB"

; Initialize in staging first so legacy loads inherit the same presets.
defaults:
    lda #0
    tax
@clear:
.repeat 12, page
    sta STAGING+6+page*256,x
.endrepeat
    inx
    bne @clear
    ldx #3
@signature:
    lda signature,x
    sta STAGING,x
    dex
    bpl @signature
    lda #24
    sta STAGING+4
    lda #1
    sta STAGING+5
    lda #32
    sta STAGING+CAPACITY-PROJECT
    lda #0
    sta STAGING+BPM-PROJECT
    sta STAGING+SWING-PROJECT
    tax
@extra:
.repeat 12, page
    sta STAGING+EXTRA-PROJECT+page*256,x
.endrepeat
    inx
    bne @extra
    ldx #0
@order:
    txa
    and #15
    sta STAGING+ORDER-PROJECT,x
    inx
    cpx #192
    bne @order
    ldx #0
@patches:
    lda presets,x
    sta STAGING+WAVES-PROJECT,x
    cpx #64
    bcs :+
    lda presets+256,x
    sta STAGING+WAVES-PROJECT+256,x
:
    inx
    bne @patches
    rts

blank_project:
    jsr defaults
    jmp commit

main:
    ; Follow only between editor operations. An interrupt must never move
    ; the destination pattern under an in-progress edit.
    lda follow_pending
    beq @input
    lda #0
    sta follow_pending
    lda follow
    beq @input
    lda playing
    cmp #1
    bne @input
    lda heard_pos
    sta position
    lda heard_pat
    sta pat
@input:
    lda CH
    cmp #$ff
    beq @draw
    tay
    lda #$ff
    sta CH
    sty key_code
    jsr key
    jsr update_mark
    jsr check_range
    lda #$fe
    sta shadow                   ; publish the complete edit
@draw:
    jsr draw
    jsr restore_port
    jmp main

.include "audio.inc"

next_row:
    inc play_row
    lda play_row
    and #15
    sta play_row
    bne latch
    lda playing
    cmp #2
    beq latch
    inc play_pos
    lda play_pos
    ldy loop_out
    beq @normal
    cmp loop_out
    bcc latch
    ldx loop_in
    dex
    stx play_pos
    jsr reset_fraction
    jmp latch
@normal:
    ldy shadow
    cpy #$ff
    bne :+
    ldy #193
    cmp (snapshot),y
    jmp @length
:
    cmp PROJECT+5
@length:
    bcc latch
    lda #0
    sta play_pos
    jsr reset_fraction
latch:
    jsr set_duration
    lda playing
    cmp #1
    bne :+
    ldx play_pos
    ldy shadow
    cpy #$ff
    bne @live_order
    ldy play_pos
    lda (snapshot),y
    jmp @pattern
@live_order:
    lda ORDER,x
@pattern:
    sta play_pat
:
    lda play_pat
    ldx play_row
    cmp shadow
    bne @live
    lda snapshot
    clc
    adc row_offset,x
    sta data_ptr
    lda snapshot+1
    adc #0
    sta data_ptr+1
    jmp @read
@live:
    jsr row_address
@read:
    ldy #0
    ldx #0
@channel:
    lda (data_ptr),y
    cmp #1
    bne @trigger
    lda play_row
    bne @tie
    ; A tie at the start of a pattern is silent.
@trigger:
    sta pitches,x
    lda #0
    sta voice_age,x
    iny
    lda (data_ptr),y
    sta timbres,x
    dey
@tie:
    iny
    iny
    inx
    cpx #6
    bne @channel
    lda #0
    sta age
    jmp restore_port

; Round absolute row boundaries with a 16-bit fractional tick accumulator.
; Paired swing offsets keep two consecutive rows at their original length.
reset_fraction:
    lda #0
    sta fraction
    lda #128
    sta fraction+1
    rts

set_duration:
    ldy shadow
    cpy #$ff
    bne @live
    ldy #194
    lda (snapshot),y
    tax
    bne @bpm
    ldy #192
    lda (snapshot),y
    jmp @swing
@live:
    ldx BPM
    bne @bpm
    lda PROJECT+4
    jmp @swing
@bpm:
    clc
    lda fraction
    adc duration_lo,x
    sta fraction
    lda fraction+1
    adc duration_hi,x
    sta fraction+1
    lda duration_whole,x
    adc #0
@swing:
    sta row_ticks
    lda shadow
    cmp #$ff
    bne :+
    ldy #195
    lda (snapshot),y
    jmp @offset
:
    lda SWING
@offset:
    sta audio_level
    lda play_row
    lsr a
    lda row_ticks
    bcs @short
    adc audio_level
    jmp @set
@short:
    sbc audio_level
@set:
    sta row_ticks
    rts

init_sound:
    lda #$50
    sta POKEY+8
    sta POKEY+$18
    lda #3
    sta POKEY+$1f
stop:
    jsr clear_range
stop_preview:
    lda #0
    sta audio_on
    sta follow_pending
    sta playing
    sta age
    ldx #5
@voice:
    ldy voice_reg,x
    sta POKEY+1,y
    sta packet+1,y
    sta pitches,x
    sta meter,x
    sta voice_age,x
    dex
    bpl @voice
    sta POKEY+1
    sta POKEY+$11
    rts

update:
    ldx #0
@voice:
    ldy voice_reg,x
    lda solo
    beq @normal
    cmp voice_bit,x
    bne @silence
    beq @enabled
@normal:
    lda mute,x
    bne @silence
@enabled:
    lda pitches,x
    beq @silence
    jsr voice
    jmp @next
@silence:
    lda #0
    sta packet+1,y
    sta meter,x
@next:
    ; All loop lengths divide 64. Keep long ties in phase and past decay.
    inc voice_age,x
    lda voice_age,x
    cmp #192
    bcc :+
    lda #128
    sta voice_age,x
:
    inx
    cpx #6
    bne @voice
    rts

voice:
    ; The high nibble selects both the patch and its 16-byte shape.
    lda timbres,x
    and #$f0
    sta audio_step
    lsr a
    lsr a
    lsr a
    lsr a
    tay
    ora #$c0
    cmp shadow
    beq @saved
    lda #0
    sta audio_saved
    lda WAVES,y
    sta audio_wave
    lda FADES,y
    sta audio_fade
    lda LOOPS,y
    sta audio_loop
    lda RATES,y
    jmp @rate
@saved:
    sta audio_saved
    ldy #0
    lda (snapshot),y
    sta audio_wave
    iny
    lda (snapshot),y
    sta audio_fade
    ldy #3
    lda (snapshot),y
    sta audio_loop
    dey
    lda (snapshot),y
@rate:
    tay
    lda voice_age,x
    cpy #0
    beq @step
@divide:
    lsr a
    dey
    bne @divide
@step:
    cmp #8
    bcc @index
    sta audio_level
    lda audio_loop
    beq @hold
    lda audio_level
    and #7
    jmp @index
@hold:
    lda #7
@index:
    ldy audio_saved
    beq @shape
    clc
    adc #4
    tay
    lda (snapshot),y
    sta audio_level
    tya
    clc
    adc #8
    tay
    lda (snapshot),y
    jmp @tune
@shape:
    ora audio_step
    tay
    lda SHAPES,y
    sta audio_level
    lda SHAPES+8,y
@tune:
    clc
    adc pitches,x
    sec
    sbc #36                     ; note base 24 + pitch bias 12
    bcs :+
    lda #0
:
    cmp #72
    bcc :+
    lda #71
:
    sta audio_pitch
    lda #15
    sec
    sbc audio_level
    sta attenuation
    lda audio_fade
    beq @volume
    lda voice_age,x
    lsr a
    clc
    adc attenuation
    sta attenuation
    lda audio_fade
    cmp #2
    bne @volume
    lda voice_age,x
    lsr a
    lsr a
    clc
    adc attenuation
    sta attenuation
@volume:
    lda timbres,x
    and #15
    sec
    sbc attenuation
    bcs :+
    lda #0
:
    sta meter,x
    sta audio_mode
    lda audio_wave
    tay
    lda distortions,y
    ora audio_mode
    sta audio_mode
    ldy audio_pitch
    lda voice_reg,x
    cmp #2
    beq @joined
    cmp #$12
    beq @joined
    lda audio_mode
    and #$f0
    cmp #$80
    bne @short
    lda noise_lo,y
    jmp @write
@short:
    lda short_lo,y
@write:
    ldy voice_reg,x
    sta packet,y
    lda audio_mode
    sta packet+1,y
    rts
@joined:
    lda joined_hi,y
    pha
    lda joined_lo,y
    ldy voice_reg,x
    sta packet-2,y
    pla
    sta packet,y
    lda audio_mode
    sta packet+1,y
    rts

; A = bar, X = row. A bar holds 192 bytes; each row holds six note/timbre pairs.
row_address:
    tay
    cmp #32
    bcc @base
    lda bank_for_pattern,y
    eor bank_pair
    sta PORTB
@base:
    clc
    lda bar_lo,y
    adc row_offset,x
    sta data_ptr
    lda bar_hi,y
    adc #0
    sta data_ptr+1
    rts

key:
    lda file_mode
    jne file_key
    cpy #$26                       ; / opens the keyboard reference
    bne :+
    lda #0
    sta new_pending
    sta status
    jmp help
:
    lda view
    cmp #3
    jeq close_help
    cpy #$be                       ; Ctrl+S
    jeq save
    cpy #$80                       ; Ctrl+L
    jeq load
    lda #0
    sta status
    cpy #$a3                       ; Ctrl+N, Return
    jeq new_song
    cpy #$ba                       ; Ctrl+D
    jeq example_song
    cpy #$0c
    bne :+
    ldx new_pending
    jne confirm_new
:
    sta new_pending
    cpy #$97                       ; Ctrl+Z
    jeq undo
    cpy #$ab                       ; Ctrl+Y
    jeq redo
    cpy #$61                       ; Shift+Space
    jeq play_from_here
    cpy #$6e                       ; Shift+W
    jeq toggle_follow
    cpy #$2f                       ; Q
    jeq song_view
    cpy #$2e                       ; W
    jeq pattern_view
    cpy #$2a                       ; E
    jeq instrument_view
    cpy #$92
    jeq copy
    cpy #$90
    jeq paste
    cpy #$4d
    jeq prev_instrument
    lda view
    cmp #1
    jeq song_key
    cmp #2
    bne @pattern_keys
    cpy #$8e
    jeq prev_field
    cpy #$8f
    jeq next_field
    cpy #$86
    jeq decrease
    cpy #$87
    jeq increase
    cpy #$0e
    jeq @end
    cpy #$0c
    jeq @end
    cpy #$34
    jeq @end
    cpy #$3f
    jeq @end
    jmp @piano_keys
@pattern_keys:
    cpy #$6a                       ; Shift+E
    jeq stereo_echo
    cpy #$55                       ; Shift+B
    jeq toggle_mark
    cpy #$96                       ; Ctrl+X
    bne :+
    lda marked
    jne copy_block
    rts
:
    cpy #$a5                       ; Ctrl+M
    jeq paste_block
    cpy #$4b                       ; Shift+U / Shift+F
    jeq transpose_up
    cpy #$78
    jeq transpose_down
    cpy #$68                       ; Shift+R
    jeq toggle_solo
    cpy #$a8                       ; Ctrl+R
    jeq next_advance
    cpy #$52                       ; Shift+C / Shift+V
    jeq copy_lane
    cpy #$50
    jeq paste_lane
    cpy #$85                       ; Ctrl+K / Ctrl+J
    jeq insert_cell
    cpy #$81
    jeq remove_cell
    cpy #$4e                       ; Shift+minus / Shift+plus
    jeq transpose_down
    cpy #$46
    jeq transpose_up
    cpy #$76
    jeq prev_bank
    cpy #$77
    jeq next_bank
@piano_keys:
    tya
    ldx #12
@piano:
    cmp keys,x
    beq @note
    dex
    bpl @piano
    jmp command
@note:
    txa
    clc
    adc octave
    cmp #96
    bcs @end
    sta cell
    lda view
    beq write_note
    jmp audition
@end:
    rts

pick:
    jsr selected
    lda (data_ptr),y
    cmp #24
    bcc @empty
    sta cell
    iny
    lda (data_ptr),y
    and #$f0
    sta instrument
    lda (data_ptr),y
    and #15
    sta volume
    jmp audition
@empty:
    rts

apply:
    jsr selected
    lda (data_ptr),y
    cmp #24
    bcc @empty
    sta cell
    bne write_note
@empty:
    rts

write_note:
    jsr remember_pattern
    jsr selected
    lda cell
    sta (data_ptr),y
    lda instrument
    ora volume
    iny
    sta (data_ptr),y
    jsr mirror_note
    jsr audition
    jmp advance_row

audition:
    jsr restore_port
    lda playing
    bne @done
    jsr stop
    ldx column
    jsr @set
    lda link
    beq :+
    lda opposite,x
    tax
    jsr @set
:
    jsr update
    jsr publish
    inc age
    jsr update
    inc audio_on
@done:
    rts
@set:
    lda cell
    sta pitches,x
    lda instrument
    ora volume
    sta timbres,x
    rts

selected:
    lda pat
    ldx row
    jsr row_address
    lda column
    asl a
    tay
    rts

mirror_note:
    ldx link
    beq :+
    pha
    ldx column
    lda opposite,x
    asl a
    tay
    lda cell
    sta (data_ptr),y
    iny
    pla
    sta (data_ptr),y
:
    rts

command:
    tya
    ldx #7
@bar:
    cmp bar_keys,x
    beq @choose
    dex
    bpl @bar
    jmp @other
@choose:
    stx pat
    rts
@other:
    cpy #$36
    jeq prev_pattern
    cpy #$37
    jeq next_pattern
    cpy #$3f
    jeq apply
    cpy #$0c
    jeq pick
    cpy #$0e
    jeq tie
    cpy #$86
    jeq left
    cpy #$87
    jeq right
    cpy #$8e
    jeq up
    cpy #$8f
    jeq down
    cpy #$34
    jeq erase
    cpy #$2c
    jeq toggle_link
    cpy #$21
    jeq song
    cpy #$0a
    jeq pattern
    cpy #$28
    jeq toggle_mute
    cpy #$08
    beq octave_up
    cpy #$05
    beq octave_down
    cpy #$2d
    jeq faster
    cpy #$2b
    jeq slower
    cpy #$0d
    beq next_instrument
    cpy #$0b
    beq louder
    cpy #$38
    beq softer
    rts

left:
    dec column
    bpl done
    lda #5
    sta column
    rts
right:
    inc column
    lda column
    cmp #6
    bcc done
    lda #0
    sta column
    rts
up:
    dec row
    jmp wrap_row
advance_row:
    lda row
    clc
    adc advance
    sta row
    jmp wrap_row
down:
    inc row
wrap_row:
    lda row
    and #15
    sta row
done:
    rts

octave_up:
    lda octave
    cmp #84
    bcs done
    adc #12
    sta octave
    rts
octave_down:
    lda octave
    cmp #24
    beq done
    sbc #12
    sta octave
    rts
next_instrument:
    lda instrument
    clc
    adc #$10
    sta instrument
    rts
louder:
    lda volume
    cmp #15
    bcs done
    inc volume
    rts
softer:
    lda volume
    cmp #1
    beq done
    dec volume
    rts
faster:
    lda BPM
    beq @ticks
    cmp #250
    bcs @done
    jsr remember_order
    inc BPM
    rts
@ticks:
    lda PROJECT+4
    cmp #12
    beq @done
    jsr remember_order
    dec PROJECT+4
@done:
    rts
slower:
    lda BPM
    beq @ticks
    cmp #40
    beq @done
    jsr remember_order
    dec BPM
    rts
@ticks:
    lda PROJECT+4
    cmp #75
    beq @done
    jsr remember_order
    inc PROJECT+4
@done:
    rts
tie:
    lda #1
    jsr set_rest
    jmp advance_row
erase:
    lda #0
set_rest:
    sta cell
    jsr remember_pattern
    jsr selected
    lda cell
    sta (data_ptr),y
    iny
    lda #0
    sta (data_ptr),y
    jmp mirror_note
toggle_link:
    lda link
    eor #1
    sta link
    rts
toggle_mute:
    ldx column
    lda mute,x
    eor #1
    sta mute,x
    rts
song:
    jsr clear_range
    lda playing
    jne stop
    lda #1
    ldx #0
    beq transport
pattern:
    jsr clear_range
    lda #2
    ldx pat
transport:
    cmp playing
    jeq stop
    ldy #0
    sty audio_on
    sta playing
    stx play_pat
    lda #0
    sta play_pos
restart_transport:
    ; Both song start commands follow the playing bar. P loops the
    ; selected pattern without changing the editor's Follow setting.
    lda playing
    cmp #1
    bne :+
    sta follow
:
    ; Start with the same silent register image as the offline compiler.
    ; Old preview frequencies must not leak into rests in the new song.
    lda #0
    ldx #$17
@clear:
    sta packet,x
    dex
    bpl @clear
    sta status
    sta play_row
    jsr reset_fraction
    jsr latch
    jsr show_position
    jsr update                    ; prime tick zero before arming interrupts
    inc audio_on
    rts

; Incremental refresh keeps the keyboard responsive during playback.
draw:
    ; The directory uses base RAM in the XE window. Skip background
    ; pattern drawing so ANTIC always reads the directory from base RAM.
    lda directory_active
    jne header
    lda view
    cmp #3
    jeq header
    ldx draw_row
    cpx #16
    jeq header
    lda view
    cmp #1
    jeq draw_order
    cmp #2
    jeq draw_patch
    lda pat
    jsr row_address
    ldx draw_row
    lda screen_lo,x
    sta screen_ptr
    lda screen_hi,x
    sta screen_ptr+1
    ldy #2
    lda playing
    beq @inactive
    lda pat
    cmp heard_pat
    bne @inactive
    cpx heard_row
    bne @inactive
    lda #$be                    ; play triangle
    sta (screen_ptr),y
    dey
    lda selection+16,x
    bne @row
@inactive:
    lda #0
    sta (screen_ptr),y
    dey
    txa
    and #3
    beq @beat
    lda hex_codes,x
    bne @row
@beat:
    lda hex_codes,x
    ora #$80
@row:
    sta (screen_ptr),y
    iny
    iny
    ldx #0
@cell:
    tya
    pha
    txa
    asl a
    tay
    lda (data_ptr),y
    sta pitch
    iny
    lda (data_ptr),y
    sta control
    pla
    tay
    lda pitch
    beq @blank
    cmp #1
    beq @tie
    sec
    sbc #24
    stx cell
    tax
    lda note_letters,x
    sta (screen_ptr),y
    iny
    lda note_marks,x
    sta (screen_ptr),y
    iny
    lda note_octaves,x
    sta (screen_ptr),y
    iny
    lda control
    lsr a
    lsr a
    lsr a
    lsr a
    tax
    lda hex_codes,x
    sta (screen_ptr),y
    iny
    lda control
    and #15
    tax
    lda hex_codes,x
    sta (screen_ptr),y
    ldx cell
    jmp @highlight
@tie:
    lda #68                     ; a short continuous sustain line
    bne @fill
@blank:
    lda #67                     ; quiet center dot on an empty step
@fill:
    sta tile
    lda #0
    sta (screen_ptr),y
    iny
    lda tile
    cmp #67
    bne :+
    lda #0
:
    sta (screen_ptr),y
    iny
    lda tile
    sta (screen_ptr),y
    iny
    cmp #67
    bne :+
    lda #0
:
    sta (screen_ptr),y
    iny
    lda #0
    sta (screen_ptr),y
@highlight:
    cpx column
    bne @mark
    lda draw_row
    cmp row
    beq @cursor
@mark:
    lda marked
    beq @next
    cpx first_col
    bcc @next
    cpx last_col
    beq :+
    bcs @next
:
    lda draw_row
    cmp top
    bcc @next
    cmp bottom
    beq :+
    bcs @next
:
    tya
    pha
    lda #5
    sta cell
@accent:
    lda (screen_ptr),y
    cmp #67
    bne :+
    lda #14                     ; bright period for a selected empty cell
:
    ora #$80
    sta (screen_ptr),y
    dey
    dec cell
    bne @accent
    pla
    tay
    jmp @next
@cursor:
    tya
    pha
    lda #5
    sta cell
@invert:
    lda (screen_ptr),y
    tax
    lda selection,x
    sta (screen_ptr),y
    dey
    dec cell
    bne @invert
    ldx column
    pla
    tay
@next:
    iny
    iny
    inx
    cpx #6
    jne @cell
    inc draw_row
    rts

.include "views.inc"
.include "editing.inc"
.include "clone.inc"
.include "blocks.inc"
.include "echo.inc"
.include "rehearsal.inc"

.include "filenames.inc"
.include "projects.inc"

commit:
    ldx #0
@copy:
.repeat SIZE / 256, page
    lda STAGING+256*page,x
    sta PROJECT+256*page,x
.endrepeat
    inx
    jne @copy
    ldx #<(SIZE-1)
@tail:
    lda STAGING+(SIZE & $ff00),x
    sta PROJECT+(SIZE & $ff00),x
    dex
    cpx #$ff
    bne @tail
    jsr activate_patterns
    lda #0
    sta dirty
    sta undo_count
    sta redo_count
    sta history_head
    sta follow
    sta link
    sta solo
    sta position
    sta row
    sta column
    sta instrument
    sta field
    ldx #5
@unmute:
    sta mute,x
    dex
    bpl @unmute
    lda ORDER
    sta pat
    rts

signature: .byte "V037"
shape_limits: .byte 16,0,0,0,0,0,0,0,25
distortions: .byte $a0,$80,$c0,$20,$40,$60,$e0,$00
digits: .byte $32,$1f,$1e,$1a,$18,$1d,$1b,$33,$35,$30
voice_reg: .byte 2,4,6,$12,$14,$16
opposite: .byte 3,4,5,0,1,2
keys: .byte $17,$3e,$16,$3a,$12,$10,$3d,$15,$39,$23,$01,$25,$20
; M is part of the piano; R toggles mute.
bar_keys: .byte $1f,$1e,$1a,$18,$1d,$1b,$33,$35
hex_codes: .byte 16,17,18,19,20,21,22,23,24,25,33,34,35,36,37,38
header_offset: .byte 7,13,19,25,31,37
vu_offset: .byte 30,31,32,35,36,37
status_messages: .word stopped, song_text, loop_text
    .word saved, loaded, disk_failed, invalid_file
    .word copied, pasted, fresh, confirm_text, example_text
    .word undone, redone, empty_text, xe_text, range_text, legacy_text
    .word recover_text, busy_text, backup_text
    .word full_text, clone_text
    .word fit_text, volume_text, mark_text
    .word mark_voice_text, busy_voice_text, echo_text
stopped: .asciiz "READY"
song_text: .asciiz "SONG"
loop_text: .asciiz "LOOP"
saved: .asciiz "SAVED"
loaded: .asciiz "LOADED"
disk_failed: .asciiz "DISK ERROR"
invalid_file: .asciiz "BAD FILE"
copied: .asciiz "COPIED"
pasted: .asciiz "PASTED"
fresh: .asciiz "NEW SONG"
confirm_text: .asciiz "ENTER FOR NEW"
example_text: .asciiz "ENTER FOR DEMO"
undone: .asciiz "UNDO"
redone: .asciiz "REDO"
empty_text: .asciiz "NO HISTORY"
xe_text: .asciiz "NEEDS 130XE"
range_text: .asciiz "PITCH LIMIT"
legacy_text: .asciiz "LOADED V35"
recover_text: .asciiz "RECOVER .BAK"
busy_text: .asciiz "TMP/BAK EXISTS"
backup_text: .asciiz "SAVED + BAK"
full_text: .asciiz "NO FREE PAT"
clone_text: .asciiz "CLONED"
fit_text: .asciiz "BLOCK TOO BIG"
volume_text: .asciiz "VOL LIMIT"
mark_text: .asciiz "BLOCK"
mark_voice_text: .asciiz "MARK 1 VOICE"
busy_voice_text: .asciiz "VOICE BUSY"
echo_text: .asciiz "ECHO"
voice_bit: .byte 1,2,4,8,16,32

; Address tables keep the playback path independent of pattern count.
.repeat 2, high
.if high
bar_hi:
.else
bar_lo:
.endif
.repeat 160, i
.if i < 16
    .byte ((CELLS+i*192) >> (8*high)) & 255
.elseif i < 32
    .byte ((EXTRA+(i-16)*192) >> (8*high)) & 255
.else
    .byte ((BANK_CELLS+((i-32) .mod 64)*192) >> (8*high)) & 255
.endif
.endrepeat
.endrepeat
bank_for_pattern:
.repeat 160, i
    .byte $e3 + 4*(i >= 96)
.endrepeat
row_offset:
.repeat 16, i
    .byte i*12
.endrepeat
screen_lo:
.repeat 16, i
    .byte <(SCR+(i+4)*40)
.endrepeat
screen_hi:
.repeat 16, i
    .byte >(SCR+(i+4)*40)
.endrepeat
.include "tables.inc"
presets: .incbin "presets.bin"
example_data: .incbin "example.bin"
