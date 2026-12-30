# Atari Neo Tracker · Musician’s guide

See the [V042 user manual](MANUAL.md) for a step-by-step lesson using the
included **ORBIT.ANT**. Press **Ctrl+L**, type **ORBIT**, then press
**Return** and **Space** to play it.

## Quick start with the kit

Unpack the ZIP in its own folder. Start `TRACKER.XEX` on a PAL Atari XL/XE
with BASIC disabled and stereo POKEY. Mount the folder as writable D1.
In Atari800 you can run the following command from that folder. Use `-xl` for the 800XL. Enable
stereo POKEY in the emulator sound settings before starting the tracker.

```sh
atari800 -xe -pal -nobasic -Hdevicename D -H1 "$PWD" -hreadwrite -run "$PWD/TRACKER.XEX"
```

On a real Atari, read [Use a real Atari](MANUAL.md#use-a-real-atari) first.
The tracker needs memory from $2000 upward and erases a RAM disk held in
extended memory.

| Machine | Load the editable demo | Pattern bank |
| --- | --- | --- |
| 130XE or compatible expansion | Ctrl+L, Return | 160 patterns, 00–9F |
| 64 KiB 800XL | Q, 1, Ctrl+L, Return | 32 patterns, 00–1F |

Press **Space** to play with Follow on. **Shift+W** toggles Follow. Press
**/** to see shortcuts. To save a copy, press **Ctrl+S**, type **REMIX**
and press **Return**. This creates `D1:REMIX.ANT` in a fresh kit.

The full project is a 128 BPM Atari arrangement of **The Less I Know
The Better** by Tame Impala, reconstructed from the release 135 demo. The first 32 bars are also supplied separately.
Notes are quantized and instrument envelopes approximate the original
register stream. The kit's `export.html` converts saved projects into
standalone music XEX files using the original v035 player.

## Native Atari editor

### Practise with the built-in four-bar song

Start with **Ctrl+D**, then **Return** to load the short example. This
replaces the song in RAM. Press **Space** to hear the four positions. Go
to **Q Song** and follow the play marker through patterns 0, 1, 0 and 2.
Press Space again to stop.

1. Select the first position and press **Return** to open pattern 0.
   Press **P** to loop it. Changing a note here affects positions 1 and 3.
2. With the cursor on the first bass note, press **Return** to pick its
   instrument and volume. Press **E** and change Wave with left/right.
   Move down to Fade and try turning it off while the pattern plays.
3. In **Q**, select position 003 and press **Shift+D**. The copy opens
   in W. Its notes are independent and it shares the original instruments.
   The current P loop still plays the original pattern.
4. Stop the loop with **P** in Pattern or Instrument. Press **Space** to
   play the new arrangement. To start fresh press **Ctrl+N**, then
   **Return**. Any other ordinary editing key cancels the prompt.

The three views share a project. Pattern IDs and instrument IDs are
hexadecimal. Song positions are decimal. Arrows are the standard Ctrl+arrow
combinations on the Atari keyboard.

### Transport and editing

![Shortcut reference](screenshots/help.png)

The two lines below the tabs show the current pattern, instrument,
volume, octave and entry step, followed by song position, playing pattern,
tempo, swing and disk slot. **TCK** means ticks per row. **L** shows
stereo link, **F** shows follow and **\*** flags unsaved edits.
The bottom strip shows transport or disk messages, undo and redo counts
and the selected filename. The six meters are grouped by stereo side.

A recessed field marks the cursor. In Pattern, a dot means a cut or
empty cell, a line continues the previous note, and the triangle marks
the playing row. In Instrument, moving to a level or pitch highlights
its corresponding bar in the volume graph. On the help screen, C- and
SH mean Ctrl and Shift.

| Keys | Action |
| --- | --- |
| Space | Play from the beginning or stop playback. |
| Shift+Space | Start at the selected song position. |
| Shift+W | Toggle Follow in Song and Pattern. Space and Shift+Space start each song with Follow on. Turn it off to edit another bar. |
| Ctrl+Z / Ctrl+Y | Undo or redo up to eight edits, including order, tempo and instrument changes. |
| / | Open or close the shortcut reference. |

Undo restores the affected view. A new edit clears redo. Loading or
starting a project resets history. After undo or redo, the unsaved flag
stays on until the next save.

### Q · Song

![Song order](screenshots/song.png)

| Keys | Action |
| --- | --- |
| Up / down | Select one of 192 positions. Each page shows three columns of 16. |
| Left / right | Assign a pattern. Editing past the end extends the song. |
| < / > | Move by 16 positions. |
| Shift+D | Clone the pattern at the current active position and open it in W. This turns Follow off. |
| Shift+L | Set the first bar, move to the last bar and press again to rehearse this range. |
| Esc | Cancel the first marker or leave the active range while playback continues. |
| Shift+A | Assign the pattern currently open in W in one step. |
| Return | Open this position's pattern. |
| A / Backspace | Insert a linked repeat after the position or remove the position. |
| L | Set the last position. Hidden positions remain available when the song grows. |
| B | Switch between fixed ticks and BPM. Entering BPM mode starts at 128. |
| T / Y | Speed up or slow down within 12–75 ticks per row or 40–250 BPM. |
| S | Cycle swing from 0 to 6. Each pair of rows gains ticks on the first row and loses them on the second. |

**Clone safely.** Press **A** to insert a linked repeat, then **Shift+D** to
make the repeat independent. Clone looks for an empty pattern absent from
all 192 positions, including hidden ones. It skips unassigned music and
tries XL slots before XE slots. The default order reserves 00 through 0F,
so the first clone in Orbit is 10 hex. **NO FREE PAT** leaves the project
alone. The full LESSIKNO arrangement already uses all 160 patterns.
Undo restores the assignment, the destination pattern and the file size.

**Rehearse.** The first **Shift+L** turns Follow off so you can move.
An earlier position replaces the start. A second press there or later
starts the loop with Follow on. **LOOP 002-003** includes both bars.
**Shift+L** again or **Esc** in Q releases the loop. **Space** stops it.
Starting a different transport, accessing disk or shortening the song
past a marker clears the range. These markers stay out of saved files.

### W · Pattern

![Six stereo voices](screenshots/pattern.png)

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
| Shift+E | Echo a marked voice on the opposite POKEY after STEP rows. The new notes are three volume units quieter, with a minimum of 1. |
| Shift+B, arrows | Mark a rectangle in either direction. Shift+B again or Esc cancels it. |
| Shift+minus / Shift+plus | Transpose a block or voice by a semitone. Range is C-1 to B-6. |
| Shift+F / Shift+U | Lower or raise note volumes in a block or voice by one. Range is 1 to F. |
| Ctrl+K / Ctrl+J | Insert a blank cell or delete a cell. Insertion drops the final cell in that voice. |
| Ctrl+C / Ctrl+X | Copy or cut the marked block. With no mark Ctrl+C copies the whole pattern and Ctrl+X does nothing. |
| Ctrl+V / Ctrl+M | Paste including cuts or mix only notes and ties. |
| P | Start or stop a loop of the selected pattern. |

![An eight-row melody block in Orbit](screenshots/orbit/block.png)

**BLOCK 1X08** means one voice wide and eight rows high. The cursor and
anchor are both included. Marking turns off Follow. Pitch and volume
changes keep the mark for repeated adjustments. One note beyond a limit
cancels the whole change. Ties and rests keep their values. Without a mark,
these shortcuts adjust all 16 rows of the cursor voice. Stereo Link does
not mirror block edits.

Copy or cut releases the mark. Use the cursor as the top left of a block
paste. **BLOCK TOO BIG** means move up or left and try again. A whole
pattern copy always pastes from L1 row 0. Blocks and whole patterns share
one clipboard. Shift+C and Shift+V still use a separate voice clipboard.
Try the [Orbit workshop](MANUAL.md#make-a-variation).

### Stereo echo

Load **ECHO.ANT** and listen on headphones. The kit also includes Echo.mp3. Compare L2 and R2. Each
right-hand note answers the left two rows later. The repeat is editable
and the player needs no extra effect commands.

To create your own, mark part of one voice with **Shift+B** and the
arrows. **Ctrl+R** cycles the delay while the mark stays active. Choose
STEP 0 for a quieter double or 1, 2, 4 or 8 for an echo. Press **Shift+E**.
The source stays intact. The opposite voice must be clear over the whole
destination and have no tie immediately after it. **VOICE BUSY** protects
existing notes. **MARK 1 VOICE** means select one voice with at least one
note and avoid starting on a tie. **Ctrl+Z** removes the echo in one step.

### E · Instrument

![Volume envelope and tuning](screenshots/instrument.png)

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

Use a writable D1 drive. The name in the bottom strip is the current
file. The prompt shows the proposed filename until the operation succeeds.

![The D1 project picker listing ORBIT.ANT, TRACKER.ANT and LESSIKNO.ANT](screenshots/file-picker.png)

| Key | Action |
| --- | --- |
| Ctrl+S | Open Save. Type a new name to save a copy, or keep the current name. |
| Ctrl+L | Open Load. Enter the song name or keep the suggested name. |
| Ctrl+B in Load or Save | Browse the projects on D1. The prompt shows this shortcut as C-B FILES. |
| Return | Use the displayed filename. Disk access stops playback. |
| Backspace | Remove the last character of the name. |
| Tab in Load | Switch between `.ANT` and `.V35`. |
| Esc | Cancel the prompt. |

In the file list, use **Up / Down** to scroll and **Return** to select a
project. Load shows up to 128 `.ANT` and `.V35` files. Save shows `.ANT`
files and puts the selected name in the Save prompt for review. **Esc**
returns to the filename prompt. The picker uses the DOS directory listing
on D1. If your handler cannot list the directory, type the filename in
the prompt. If the picker displays garbled text on an extended-memory pattern in Beta 4, press **Esc** to close it and update TRACKER.XEX to Beta 5 or later.

Use **one to eight letters or digits**, starting with a letter. The first
letter replaces the suggested name. The tracker uses uppercase and adds
`.ANT` automatically. For example, type **BASS2** to save `D1:BASS2.ANT`.

An existing file requires **Y** to overwrite. Loading with unsaved edits
also requires **Y**. Press **N** or **Esc** to cancel either confirmation.
A failed load preserves the project in memory. A successful load clears
Stereo Link. Press **Tab** in Pattern to turn it on again.

V042 reads back the complete file to verify each save. Replacing an
existing song requires enough space for a second copy and a DOS handler
that supports renaming. The tracker verifies the temporary file before
renaming the old project to .BAK, installing the new project and removing
the backup. Existing .BAK or .TMP files block replacement. Save under a
fresh name and consult [file recovery](MANUAL.md#protect-your-projects)
before moving those files.

In **Song**, **0–9** select preset names. Slot 0 uses `TRACKER.ANT`,
and slots 1–9 use `TRACKER1.ANT` through `TRACKER9.ANT`. The top line
shows **D0** through **D9** for presets and **D-** for a typed name.

If the requested `.ANT` file is missing, Load tries the same name with
`.V35`. When both exist, use **Tab** to select `.V35` directly. Saving
always writes `.ANT` and leaves the old `.V35` file intact.

The [ANT format specification](ANT-FORMAT.md) describes the V037 binary
layout. The tracker also imports V035 and V036 projects. A project uses
6,665 bytes until a pattern above 1F is edited or assigned. Expanded
projects use 31,241 bytes and require XE banks to load. Undoing the
first expanding edit restores the earlier 32-pattern capacity. Redo
restores the expanded state. Check the XL or XE label in Save. The three
clipboards for patterns, single voices and instruments survive project
loads, so you can transfer parts between songs.

To export a playback XEX, copy the `.ANT` or `.V35` file to the host. Open
`export.html` in the kit or `build/v035-tracker.html` in the workspace.
Choose **Native file → XEX**. This command compiles all six voices with
their saved timing, including swing. Mute and solo only affect preview.
The browser's JSON editor is separate. The original player supports
five minutes and 224 KiB packed. Longer projects can still be saved
and played in the native editor.

## Browser editor

Open `export.html` in the kit or build `build/v035-tracker.html` with
`make tracker`. The page works offline. Use **Open** to load
`the-less-i-know-the-better.v035.json` from the kit. This edition uses
browser presets, so its timbres differ from the native project's.
**Native file → XEX** compiles a saved Atari project directly.

In the browser, **Space** activates a focused button. Press **Escape** to
leave the button, or click a pattern cell, to use Space for play and stop.
Typing a space in the song title leaves playback alone.

### First song

1. Press **Space** to hear the example. Press it again to stop. **New** starts
   a blank project. Set the title and tempo, then click a grid cell.
2. Use **Z S X D C V G B H N J M ,** for the chromatic scale from C up to
   the next C, or click the piano. At octave 6 the comma plays C7. Browser
   JSON projects support C7. Native ANT projects stop at B6.
   Arrow keys move the cursor. Delete or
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
the five-minute countdown and 224 KiB packed bank capacity.
