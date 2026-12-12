# V039 stereo tracker for Atari XL/XE

The native editor uses a custom ANTIC 4 font, grey panels and amber
selection highlights. Its compact layout takes inspiration from
[Chaos Music Composer](https://www.atarimania.com/games/atari-400-800-xl-xe-utilities-chaos-music-composer-37606/print?print=1).
V039 keeps the V037 project format and moves native playback onto a
four-interrupt PAL clock. Live edits are published as complete changes.

## Quick start with the kit

Unpack the ZIP in its own folder. Start `TRACKER.XEX` on a PAL Atari XL/XE
with BASIC disabled and stereo POKEY. Mount the folder as writable D1.
In Atari800 you can run the following command from that folder. Enable
stereo POKEY in the emulator sound settings before starting the tracker.

```sh
atari800 -xe -pal -nobasic -Hdevicename D -H1 "$PWD" -hreadwrite -run "$PWD/TRACKER.XEX"
```

| Machine | Load the editable demo | Pattern bank |
| --- | --- | --- |
| 130XE or compatible expansion | Ctrl+L | 160 patterns, 00–9F |
| 64 KiB 800XL | Q, 1, Ctrl+L, Return | 32 patterns, 00–1F |

Press **Space** to play. **Shift+W** follows the playing pattern. Press
**/** to see shortcuts. Select an unused slot with **Q**, **2** before
saving edits with **Ctrl+S**. Saving replaces the file in the selected slot.

The full project is an editable reconstruction of the release 135 demo
arrangement at 128 BPM. The first 32 bars are also supplied separately.
Notes are quantized and instrument envelopes approximate the original
register stream. The kit's `export.html` converts saved projects into
standalone music XEX files using the original v035 player.

## Native Atari editor

Build from the repository root with Python 3 and the cc65 toolchain
(`ca65` and `ld65` on PATH). `make tracker-native` produces
`build/v035-tracker-native.xex`. `make tracker-kit` also builds the
offline exporter and packages everything in `build/tracker-v039.zip`.

### Try a song

Start with **Ctrl+D**, then **Return** to load the editable example. This
replaces the song in RAM. Press **Space** to hear the four positions. Go
to **Q Song** and follow the play marker through patterns 0, 1, 0 and 2.
Press Space again to stop.

1. Select the first position and press **Return** to open pattern 0.
   Press **P** to loop it. Changing a note here affects positions 1 and 3.
2. With the cursor on the first bass note, press **Return** to pick its
   instrument and volume. Press **E** and change Wave with left/right.
   Move down to Fade and try turning it off while the pattern plays.
3. Press **W** and **Ctrl+C** to copy pattern 0. Press **>** three times
   to select pattern 3 and **Ctrl+V** to paste. Press **Q**, move to
   position 3 and press right three times to assign pattern 3. This copy
   has independent notes and shares the same instruments.
4. Stop the loop with **P** in Pattern or Instrument. Press **Space** to
   play the new arrangement. To start fresh press **Ctrl+N**, then
   **Return**. Any other ordinary editing key cancels the prompt.

The three views share a project. Pattern IDs and instrument IDs are
hexadecimal. Song positions are decimal. Arrows are the standard Ctrl+arrow
combinations on the Atari keyboard.

### Transport and editing

The two lines below the tabs show the current pattern, instrument,
volume, octave and entry step, followed by song position, playing pattern,
tempo, swing and disk slot. **TCK** means ticks per row. **L** shows
stereo link, **F** shows follow and **\*** flags unsaved edits.
The bottom strip shows transport or disk messages, undo and redo counts
and the available pattern range. The six meters are grouped by stereo side.

A recessed field marks the cursor. In Pattern, a dot means a cut or
empty cell, a line continues the previous note, and the triangle marks
the playing row. In Instrument, moving to a level or pitch highlights
its corresponding bar in the volume graph. On the help screen, C- and
SH mean Ctrl and Shift.

| Keys | Action |
| --- | --- |
| Space | Play from the beginning or stop playback. |
| Shift+Space | Start at the selected song position. |
| Shift+W | Follow song playback in the order and pattern editors. Turn this off to edit another bar. |
| Ctrl+Z / Ctrl+Y | Undo or redo up to eight edits, including order, tempo and instrument changes. |
| / | Open or close the shortcut reference. |

Undo restores the affected view. A new edit clears redo. Loading or
starting a project resets history. After undo or redo, the unsaved flag
stays on until the next save.

### Q · Song

| Keys | Action |
| --- | --- |
| Up / down | Select one of 192 positions. Each page shows three columns of 16. |
| Left / right | Assign a pattern. Editing past the end extends the song. |
| < / > | Move by 16 positions. |
| Shift+A | Assign the pattern currently open in W in one step. |
| Return | Open this position's pattern. |
| A / Backspace | Insert a linked repeat after the position or remove the position. |
| L | Set the last position. Hidden positions remain available when the song grows. |
| B | Switch between fixed ticks and BPM. Entering BPM mode starts at 128. |
| T / Y | Speed up or slow down within 12–75 ticks per row or 40–250 BPM. |
| S | Cycle swing from 0 to 6. Each pair of rows gains ticks on the first row and loses them on the second. |

### W · Pattern

Each pattern has 16 rows and six stereo voices. The cell `C-31A` means
C in octave 3 with instrument 1 and volume A. Empty rows cut a voice.
The first voice on each chip has joined 16-bit pitch. Other voices use
8-bit pitch, with a limited bass range. The default 24 ticks per row
give about 125 BPM at four updates per PAL frame.

| Keys | Action |
| --- | --- |
| Arrows | Move between rows and voices. |
| < / > | Select the previous or next pattern. Keys 1–8 jump to patterns 0–7. |
| Shift+< / Shift+> | Jump by 16 patterns. |
| Ctrl+R | Cycle entry advance through 1, 2, 4, 8 and 0 rows. |
| Z S X D C V G B H N J M , | Enter chromatic notes and advance. Stopped playback auditions the note. |
| O / K | Raise or lower the entry octave. |
| I / Shift+I | Select the next or previous instrument. |
| U / F | Raise or lower entry volume. |
| Return / A | Pick a note's instrument and volume or apply current settings to the note. |
| Minus / Backspace | Tie the previous note through this row or clear this cell. A tie keeps the envelope running within a pattern. |
| Tab | Link entry, apply, tie and erase to the opposite stereo voice. An L marks linked mode. |
| R / Shift+R | Mute or solo a voice. Solo overrides the mute mix until released. |
| Shift+C / Shift+V | Copy or replace a single voice across all 16 rows. |
| Shift+minus / Shift+plus | Transpose that voice by one semitone. Notes outside C-1 to B-6 cancel the whole edit. |
| Ctrl+K / Ctrl+J | Insert a blank cell or delete a cell. Insertion drops the final cell in that voice. |
| Ctrl+C / Ctrl+V | Copy or replace a complete pattern. |
| P | Start or stop a loop of the selected pattern. |

### E · Instrument

All 16 instruments can be edited. Slots 0–7 initially hold pulse, pluck,
noise, kick, hat, arpeggio, bass and vibrato. Use **I / Shift+I** to
select one. **Up / down** navigates the parameters, followed by the
volume and pitch of each of eight steps. **Left / right** changes the
highlighted value. The note keys audition the instrument on the selected
channel when stopped. During playback, each instrument edit takes effect
for all voices using that instrument when the next packet is prepared. **Ctrl+C / Ctrl+V** copies a whole instrument.
The pattern and instrument clipboards are independent.

| Field | Effect |
| --- | --- |
| Wave | Choose one of eight POKEY distortion codes. Mode 8 also triples the target frequency on the 8-bit channels. |
| Fade | Off, slow or fast attenuation over the note's lifetime. |
| Rate | One, two, four or eight player ticks per step. |
| End | Hold step eight or loop all eight steps. |
| Vol | F preserves note volume. Each step below F subtracts one volume unit, down to silence. |
| Pitch | Offset by up to 12 semitones in either direction, clamped to C-1 through B-6. |

### Project files

Boot Atari DOS with a writable filesystem on D1, then load the tracker
XEX. In **Song**, choose a disk slot with **0–9**. The D indicator shows
the selected slot. **Ctrl+S** replaces the file in that slot and **Ctrl+L**
loads it. Slot 0 uses `D1:TRACKER.V35` and slots 1–9 use `TRACKER1.V35`
through `TRACKER9.V35`. When there are unsaved edits, confirm a load
with **Return**. A failed read leaves the current project in RAM. Saving, loading or
replacing a project stops the transport.

The editor reads V035 (1,542 bytes) and V036 (3,446 bytes) files. Saving
writes V037, so use another slot to keep older files. A V037 project
uses 6,665 bytes until a pattern above 1F is edited or assigned. Expanded
projects use 31,241 bytes and require the XE banks to load. The three
clipboards for patterns, single voices and instruments survive project
loads, so you can transfer parts between songs.

To export a playback XEX, copy the `.V35` file to the host. Open
`export.html` in the kit or `build/v035-tracker.html` in the workspace.
Choose **Native file → XEX**. This command compiles all six voices with
their saved timing, including swing. Mute and solo only affect preview.
The browser's JSON editor is separate. The original player supports
five minutes and 224 KiB packed. Longer projects can still be saved
and played in the native editor.

## Browser editor

Run `make tracker` from the repository root with Python 3, then open
`build/v035-tracker.html` in a recent desktop browser. You can copy that
single file elsewhere. It works offline and needs no server or packages.

### First song

1. Press **Space** to hear the example. Press it again to stop. **New** starts
   a blank project. Set the title and tempo, then click a grid cell.
2. Use **Z S X D C V G B H N J M ,** for the chromatic scale from C up to
   the next C, or click the piano. Arrow keys move the cursor. Delete or
   Backspace clears a step. **Advance** sets how many rows to move after
   entry. Set it to 4 to enter quarter notes.
3. Pick a sound, volume and gate before entering a note. To edit an existing
   note, click it, change the controls and press **Apply**. The grid shows
   pitch, two-digit instrument number and hexadecimal volume. Gate is the
   length in rows. Empty steps allow a note to continue until its gate ends,
   another note starts on the channel, or the pattern ends.
4. Each pattern is one bar of 16 sixteenth notes. **Repeat** inserts a linked
   copy after the current position. **Clone** makes an independent copy.
   **+ Blank** creates another pattern. The P menu assigns an existing
   pattern to the selected position. **−** removes that position and keeps
   the pattern available in the menu.
5. Play the full order from the beginning or enable **↻ Pattern** to loop the
   selected bar. Channel headers mute the browser preview only. Use Ctrl+Z
   and Ctrl+Shift+Z for undo and redo (Cmd on Mac).
6. **Save** downloads an editable `.v035.json` project. **Open** restores it.
   **Export XEX** downloads a standalone Atari executable containing the
   full order and all six channels. Keep the JSON for later editing.

### Sound and export

The browser approximates pitch, envelopes and noise with Web Audio. Check the
export in Atari800 with **PAL, 1088XE, stereo POKEY**, BASIC off. START toggles
pause and SELECT restarts the tune. This is the original standalone music
player, separate from the visual demo and its AVG hardware loader.

Like the demo, each POKEY uses AUDCTL $50. L1 and R1 use joined channels
1+2 for 16-bit pitch, ideal for bass. The other four voices use 8-bit
dividers with coarser tuning. Low kick sweeps can bottom out on these
channels. The tracker provides pulse, pluck, pad, kick, snare and hat presets.
The first three use pure tones, kick sweeps the pitch, and snare and hat use
noise. The original player's screen meters follow the left chip.

The compiler generates 18 register bytes per tick at four ticks per PAL
frame, with rounding applied to absolute row boundaries. It encodes changes
and repeated ticks using the v035 dictionary format. The bundle contains
the original player records without the music banks. Export populates the
14 bank slots, three dictionary tables, screen text, progress thresholds,
countdown table and countdown reset digits. It leaves the player decoder,
NMI, INIT order and bank switching intact. The original music is a register
stream and cannot be opened as an editable note project.

Limits are 40–260 BPM, 256 patterns and 256 order positions. Export checks
the five-minute countdown and 224 KiB packed bank capacity. The tool does
not change the demo soundtrack, timeline or any numbered release.

## Development

This is a standalone repository. The native source lives in
`tools/tracker/native.s` and its assembly includes. `ui.py` generates
the 1 KiB font, four editor panels and display tables.
`less-i-know-release-v035.xex` supplies the original stereo player.
The offline exporter removes its music banks when preparing the template.
The editable example in `assets/music/tracker/TRACKER.V35` is separate.

Use Python 3, cc65 (ca65 and ld65), and Node.js 18+ to run every check.
The browser-only build needs Python 3. Set CA65 and LD65 if the binaries
are outside PATH.

```sh
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements-dev.txt
make all PYTHON=.venv/bin/python
make check PYTHON=.venv/bin/python
```

### PAL audio timing

`tools/tracker/audio.inc` schedules three display list interrupts and
one immediate vertical blank interrupt. The editor prepares each stereo
packet one tick ahead. The interrupt writes each chip in a fixed order
on consecutive scanlines and restores the interrupted memory bank and
editor pointer before returning. The OS blank handler still runs.

Pattern, order and instrument operations keep a read-only snapshot for
the player until the edit finishes. Undo and redo retain a separate
snapshot because they exchange bytes with the history page. New notes
are latched at row boundaries. Envelope changes can affect held notes.

Run the additional timing regression with Atari800 supporting stereo
POKEY register recording and the Altirra OS. It uses a temporary folder,
scripted key events and a copy of the kit's projects.

```sh
make check-timing PYTHON=.venv/bin/python ATARI800=/usr/bin/atari800
```

## Native build verification

Atari800 tests used PAL, stereo POKEY, Altirra OS, BASIC disabled and
a writable host directory on D1. The 130XE and 1088XE loaded and saved
the full 160-pattern arrangement byte for byte. The 64 KiB 800XL did
the same with the 32-pattern excerpt.

All 59,833 stereo register samples from one uninterrupted pass of the
full editable project on a 130XE matched its v035 player export on a
1088XE. A separate six-voice test with maximum swing crossed both XE
bank boundaries and matched all 1,496 samples. These comparisons cover
the reconstructed project and its export.

The live-edit regression measured 3,360 updates per voice on each of
the three PAL models. With all six voices changing on every tick, each
voice maintained a 78-scanline interval during pitch, instrument and
order changes. Identical pastes, undo/redo and bank changes matched the
unedited recording at scanline resolution. A full five-minute pass with
1,650 scripted key events also matched all 59,833 stereo updates.

Physical hardware, NTSC and DOS disk images remain unverified.

SHA-256 of the tested native editor XEX
`2df1fc915dee1458235bf20e3e421eadb8ff39c954a2bdda4559b360b039ec28`
