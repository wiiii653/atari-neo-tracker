# Atari Neo Tracker V042 · User manual

PAL Atari XL/XE · Stereo POKEY

## Atari Neo Tracker

Write a four-bar song on an Atari. The **Orbit** lesson starts with a blank grid, adds six voices, then turns three patterns into a complete looping arrangement.

![Orbit playing in the Pattern editor](screenshots/orbit/pattern.png)

**Play the lesson file**

Put **ORBIT.ANT** beside **TRACKER.XEX** on D1. Run TRACKER.XEX. Press **Ctrl+L**, type **ORBIT**, then press **Return**.

**Listen**

Press **Space** to start. Press it again to stop. The bass is on the left and the kick is on the right.

**Build it yourself**

Launch the tracker fresh and turn to page 3.

### Set up Atari800

Choose **PAL**, enable **stereo POKEY**, disable BASIC and mount a writable folder as **D1**. A 64 KiB 800XL can play Orbit and edit 32 patterns. A 130XE or compatible expansion supports 160 patterns. The order can contain 192 positions on either machine.

On Linux, open a terminal in the folder containing the two files. Enable stereo in the emulator sound settings, then run this command on one line.

```text
atari800 -xl -pal -nobasic -Hdevicename D -H1 . -hreadwrite -run TRACKER.XEX
```

Use **-xe** in place of **-xl** for the 130XE. Mount a dedicated music folder because the tracker can write files there. On an Atari, read page 13 first, then boot your DOS with writable media in D1.

**First launch** opens an empty grid. For the built-in four-bar demo, press **Ctrl+D**, **Return**, then **Space**. Loading the demo replaces any work in memory.

### Find your way

| Pages | What you can do |
| --- | --- |
| 2 | Read the grid and use the note keyboard. |
| 3 and 4 | Enter Orbit, copy a pattern and arrange the song. |
| 5 to 7 | Shape sounds, control playback and edit notes. |
| 8 to 10 | Save, export, troubleshoot and recover files. |
| 11 and 12 | Clone a bar, rehearse a transition and write a stereo echo. |
| 13 | Check memory, RAM disk and DOS limits on a real Atari. |

## Read the tracker

**Q** opens Song, **W** opens Pattern and **E** opens Instrument. Each screen edits a different part of the same project. **/** shows the built-in reference. Press **/** again to return.

### From one cell to a whole song

| What you see | How to read it |
| --- | --- |
| Song position | A numbered place in the running order, starting at 001. Each position points to one pattern. |
| Pattern | One bar with 16 rows. Rows 0, 4, 8 and C are the beats. Reading down the screen moves forward in time. |
| L1  L2  L3  R1  R2  R3 | Six voices, three per chip. L1 and R1 use joined 16-bit pitch dividers. Use these for bass and low drums. |
| C-208 | C in octave 2, instrument 0, volume 8. The middle dash means a natural note. A sharp uses #. |
| Dot or horizontal line | A dot cuts the voice. A line ties the previous note through this row. A tie on row 0 is silent. |
| PAT / AT | PAT is the pattern you are editing. AT is the pattern you hear. They can differ during playback. |
| POS / BPM / SW | Current position and song length, tempo, then swing. TCK replaces BPM in fixed-tick mode. |
| L / F / star | Stereo Link, Follow and unsaved edits. U and R on the bottom strip show undo and redo counts. |

Row, pattern and instrument numbers use hexadecimal. After 9 come **A B C D E F**, meaning 10 to 15. Song positions are decimal. The recessed cell is the edit cursor. The triangle marks playback.

### Play the note keys

```text
Key    Z   S   X   D   C   V   G   B   H   N   J   M   ,
```

```text
Note   C   C#  D   D#  E   F   F#  G   G#  A   A#  B   C+
```

The comma is C one octave higher. **O** raises the octave and **K** lowers it. In W, a note writes to the grid. In E, the same key auditions a sound when stopped. In Q, these keys have arrangement functions.

**Arrow keys**

On an Atari, hold Ctrl with **+** for left, the asterisk for right, **-** for up and **=** for down.

## Build the rhythm

Start with a **fresh launch** of TRACKER.XEX. Stay in **W**. Check **PAT 00, INS 0, VOL A, OCT 3, STEP 1**. The cursor should be on L1, row 0. Check that Link is off (no L at top right). Each key below is a separate press unless joined by a plus sign.

### 1    Sustain the bass on L1

Press **K** once and **F** twice to set octave 2 and volume 8. Type these 16 keys. Each minus is a tie. Four groups of four return the cursor to row 0.

```text
Z - - -     B - - -     N - - -     B - - -
```

You should see **C-208** on row 0, then G, A and G on beats 2, 3 and 4. Press **P** to loop the bar. Press **P** again to stop before continuing.

### 2    Put the kick on R1

Press **Right** three times, **I** three times and **U** twice. You are on R1 with instrument 3 and volume A. Press **Ctrl+R** twice for STEP 4. Type **Z Z Z Z**. The kick lands on rows 0, 4, 8 and C. The cursor wraps to row 0.

### 3    Add a snare to both chips

Press **Right** for R2, then **Shift+I** for instrument 2. Press **Ctrl+R** once for STEP 8. Move **Down** four times to row 4. Press **Tab** to link R2 to L2. Press **O** for octave 3 and type **V V**. Press **Tab** again to turn Link off.

Move **Up** four times to row 0. Press **E**, **Down**, **Left** to change instrument 2 from FAST to SLOW fade. Press **W**. The snare should now ring a little longer on both sides.

### 4    Place hats between the kicks

Press **Right** for R3, **I** twice for instrument 4, **O** for octave 4 and **F** four times for volume 6. Press **Ctrl+R** four times to go from STEP 8 through 0, 1 and 2 to 4.

Move **Down** twice. Type **M M M M** and move **Up** twice. The hats should be on rows 2, 6, A and E. L3 is still empty. Leave the cursor on R3, row 0.

**If a note lands on the wrong row**

Press **Ctrl+Z** to undo the last edit. Check STEP and the highlighted row before typing again. STEP controls the cursor distance. A note only sustains if the following rows contain ties.

## Write the melody

Continue from R3, row 0. Switch to **STEP 2** with four presses of **Ctrl+R**. Move **Left** three times to L3. Press **Shift+I** three times and **U** three times. Check **INS 1, VOL 9, OCT 4**.

### 5    Make three related patterns

Enter the eight notes on each line in order. With STEP 2 each phrase ends back on row 0. The comma in the final line is a piano key. Keep the same cursor column throughout.

| Pattern | Preparation and note keys |
| --- | --- |
| 00   /   Theme | Enter **B C Z C B N B C**. The first cell should read G-419. |
| 01   /   Answer | Press **Ctrl+C**, **2**, **Ctrl+V**. Type **V C X V N B V X**. |
| 02   /   Ending | Press **3**, **Ctrl+V**. Type **B N , N B C X Z**. |

The clipboard still holds pattern 00. Pasting restores its bass and drums in each variation. The number keys are offset by one, so **2** selects pattern 01 and **3** selects 02.

### 6    Arrange four bars

Press **Q**, then **B** for 128 BPM. Press **S** twice for swing 2. Starting at position 001, enter the following cursor sequence. It uses the pattern numbers already stored beyond the end of a new song.

```text
Down   Down   Left   Left   Down   Left
```

![Positions 001 through 004 use patterns 00, 01, 00 and 02](screenshots/orbit/song.png)

**Check the order**

Read down the first column. Positions **001 to 004** should show **00, 01, 00, 02**. Correct any entry with Left or Right.

**Listen to the ending**

Press **Space**. You should hear the theme, the answer, the theme again and a descent to C. The song loops after about 7.5 seconds.

**7    Save and reopen**

Stop with **Space**. Press **Ctrl+S**, type **ORBIT** and press **Return**. If the example already exists, cancel with **N** and save as **ORBIT2** instead. Wait for SAVED. Restart, press **Ctrl+L**, type your saved name, press **Return**, then **Space**.

## Shape a sound

An instrument stores a waveform, a fade and an eight-step envelope. Every note that uses its number shares its settings. Changes can affect several patterns at once.

![Orbit instrument 2 with the SLOW fade highlighted](screenshots/orbit/instrument.png)

**Select a sound**

Press **E**. **I** selects the next instrument. **Shift+I** selects the previous one. With playback stopped, play the piano keys to audition it.

**Edit a field**

Move **Up** or **Down** to a parameter. Use **Left** and **Right** to change its value. Passing either limit wraps around.

**Compare**

Press **P** to loop. Change a field. Press **Ctrl+Z** to hear the original.

### What each field changes

| Field | What to listen for |
| --- | --- |
| WAVE | Try A PURE for melody and 8 NOISE for percussion. The eight codes select POKEY distortion modes. |
| FADE | OFF keeps the envelope level. SLOW and FAST reduce volume as the note ages. A tie continues the fade. |
| RATE | One, two, four or eight player ticks per envelope step. At four ticks, all eight steps take about 160 milliseconds. |
| END | HOLD stays on step 8. LOOP repeats the eight steps until a cut or a new note. A fade continues across the loop. |
| VOL | F keeps the volume from the note. E subtracts one unit, D subtracts two, and so on. The result stops at silence. |
| TUNE | Change pitch by up to 12 semitones either way. The graph shows volume. Read the signed tuning value beside each step. |

### Give one note its own sound

In W, press **Return** on a note. In E, press **Ctrl+C**, choose a spare instrument and press **Ctrl+V**. Edit the copy. Press **W** and make sure Link is off. Press **A** to assign the new sound to that note.

**Orbit instruments**

Orbit uses 0 for bass, 1 for melody, 2 for snare, 3 for kick and 4 for hats. A song can redefine all 16 sounds.

## Arrange and play

The song order is a list of pattern numbers. Position 001 plays first. If two positions use pattern 00, editing either changes both. Copy the pattern to make an independent variation.

### Build the order

| In Song | Action |
| --- | --- |
| Up / Down | Select a position. The screen shows three columns of 16. |
| Left / Right | Change the assigned pattern. Changing an entry after the end extends the order through that position. |
| <  /  > | Move back or forward by 16 positions. |
| Shift+A | Assign the pattern currently open in W to this position. |
| Shift+D | Clone the pattern at this position and open the copy in W. Instruments stay shared. |
| Shift+L | Mark the first and last bars of a rehearsal loop. See page 11. |
| Return | Open the pattern assigned to the selected position in W. |
| A / Backspace | Insert a repeat or remove this position. The pattern stays in memory. |
| L | Set the end here. Extending the song can reveal older assignments. |
| B | Switch between fixed ticks and BPM. Each switch back to BPM starts at 128. |
| T / Y | Adjust 40 to 250 BPM or 12 to 75 ticks per row. Fewer ticks play faster. |
| S | Cycle swing from 0 to 6. Swing delays every second row, keeping the duration of a pair unchanged. |

### Control playback

| Keys | Action |
| --- | --- |
| Space | From stopped, play the song from position 001. During any playback, stop. The order repeats at the end. |
| Shift+Space | Start at the selected position inside the active order. |
| P in W or E | Loop the selected pattern. Press P again to stop the loop. |
| Shift+W | Toggle Follow. Each song start enables it. Turn it off to edit another bar during playback. |
| R / Shift+R in W | Mute or solo the selected voice. Solo overrides the mute mix. Press the same shortcut again to release it. |

**Change just the third bar of Orbit**

Stop. Select 003 in Q and press **Shift+D**. The first free pattern in Orbit is 10 hex. **Ctrl+Z** restores the original assignment and frees the copy.

## Edit a pattern

Each voice is a vertical column. A note triggers a new sound, a tie extends it and an empty cell cuts it. Choose the entry settings at the top of the screen before entering notes.

| Select and enter | Action |
| --- | --- |
| Arrows | Move by one row or voice. The cursor wraps at the edges. |
| 1 through 8 | Select patterns 00 through 07 directly. |
| < / > | Previous or next pattern. Hold Shift to jump by 16. |
| Ctrl+R | Cycle STEP through 1, 2, 4, 8 and 0. STEP 0 keeps the cursor in place. A larger step skips rows and leaves their contents intact. |
| I / Shift+I | Next or previous instrument, from 0 through F. |
| U / F | Raise or lower the entry volume, from 1 through F. |
| O / K | Raise or lower the entry octave. Notes range from C1 through B6. |
| Return / A | Pick the note’s instrument and volume, or apply the current settings to an existing note. A advances the cursor. |
| Minus / Backspace | Enter a tie and advance, or clear a cell without advancing. |
| Tab | Toggle Link. Entry, apply, tie and erase also affect the matching voice on the other chip. Check the L indicator first. |

### Move and revise a phrase

| Keys | Action |
| --- | --- |
| Ctrl+C / Ctrl+V | Copy the marked block or the whole pattern. Paste a block at the cursor or a pattern from row 0. In E these keys copy and paste an instrument. |
| Shift+C / Shift+V | Copy or replace all 16 rows of the selected voice only. |
| Shift+minus / Shift+plus | Transpose a block or voice by one semitone. Shift+F and Shift+U lower or raise its volume. See page 11. |
| Ctrl+K / Ctrl+J | Insert a blank cell or delete a cell in one voice. Inserting pushes the last cell off the bottom. |
| Ctrl+Z / Ctrl+Y | Undo or redo up to eight edits. Undo can switch screens. A new edit clears redo. Loading or starting a song clears history. |

**Transfer parts between songs**

Blocks and patterns share a clipboard. Voice and instrument copies are separate. All survive a load. Save the source song first. Copy a phrase, load the destination and paste into a free pattern. The phrase uses the destination instruments by number, so copy any required patches separately.

## Save and reopen

The bottom strip names the current file. A star means the tracker considers the project edited. It can remain after an undo. Disk access stops playback. Wait for a status message before switching disks.

![Save dialog proposing MIX.ANT while ORBIT.ANT is the active file](screenshots/orbit/save.png)

**Save a copy**

Press **Ctrl+S** and type a fresh name. The first letter replaces the suggestion. **Backspace** shortens it. Press **Return** and look for SAVED.

**Check the destination**

Here the new name is **MIX.ANT**. The bottom strip still shows **ORBIT.ANT** until the save succeeds.

**Cancel**

Press **Esc**. At a confirmation, **N** also cancels.

### Names and overwrite protection

Start with a letter. Use up to eight letters or digits. The tracker adds **D1:** and **.ANT**. To replace the suggested file press **Return**, then **Y**. Keep enough space for a second copy. See page 10 for verification and recovery.

In Q, **0** selects TRACKER.ANT. **1** to **9** select TRACKER1.ANT to TRACKER9.ANT. **D-** means a custom name. Press **Ctrl+S** or **Ctrl+L** to use it.

### Load a project

Press **Ctrl+L**, **Ctrl+B** (C-B FILES) to list projects on D1. Choose with **Up / Down**, then **Return**. **Esc** goes back. In Save, **Ctrl+B** lets you pick a name for review.

Or type a name after **Ctrl+L** and press **Return**. Confirm with **Y** to discard unsaved edits. Failed loads preserve the song. Load tries .V35 if .ANT is missing. **Tab** selects .V35 directly. Saves use .ANT.

**If a write fails**, keep the editor running. Check free space or mount a different writable disk on D1. Save under a fresh name and wait for SAVED before restarting.

Save first. **Ctrl+N** starts a blank song and **Ctrl+D** loads the demo. **Return** confirms either command. **Esc** cancels.

**Before the next note**

A successful load switches Stereo Link off. Press **Tab** in W to link voices again. Check octave, volume and STEP after loading. New keeps the selected filename, so choose a new name for a new song.

## Export and troubleshoot

### Turn an ANT project into a player

Open **export.html** from the kit in a desktop browser. Choose **Native file → XEX** and select the .ANT or .V35 project. The browser downloads a player containing all six voices. Preview mutes and solos do not affect it. Keep the .ANT file for editing.

For the exported player, use **PAL 1088XE**, stereo POKEY and BASIC off. Run **ORBIT.XEX** to play the lesson. START toggles pause and SELECT restarts the tune. This player has a five-minute limit and 224 KiB of packed music storage.

The browser’s **Open** and **Save** buttons use its own .v035.json songs. That editor uses presets and gates. Its preview can sound different from the Atari. Use **Native file → XEX** for the Atari instruments.

### When something goes wrong

| Symptom | What to check |
| --- | --- |
| DISK ERROR | Check the name, D1 mapping, free space and write access. For the Linux command on page 1, start in the folder containing the files. Try saving to a new name. |
| NO FREE PAT | Every pattern has data or an assignment, including hidden positions. See page 11. |
| BAD FILE | Check that the file is a complete native project. Renaming a JSON or XEX file cannot convert it. Try a backup. |
| NEEDS 130XE | Open this song on an expanded machine. If you have just crossed the XL limit while editing, undo the change before saving. Check the pattern count in Save. See page 10. |
| The song is silent | Check stereo POKEY, mute and solo. Open the first position with Q and Return. Make sure a real note starts the phrase and the assigned instrument has audible volume. |
| PITCH LIMIT | A note would fall outside C1 to B6. VOL LIMIT protects the volume range 1 to F. |
| Two voices changed | Check L. Turn Link off in W with Tab and undo the unwanted edit. If several bars changed, check for shared patterns and instruments. |
| The cursor skips rows | Cycle Ctrl+R to STEP 1. Turn off Follow with Shift+W if the pattern changes during playback. |

**Keep the right file**

TRACKER.XEX opens the editor. ORBIT.ANT holds the editable score. ORBIT.XEX is a standalone player. Orbit.mp3 is a recording of two passes in Atari800.

## Protect your projects

**Save checks the entire file.** V042 reads the new data back and compares every byte with the song in memory. An existing song stays in place during this check. Wait for the result before changing disks or switching off.

### Choose the right project size

| Save shows | Which Atari can open the project |
| --- | --- |
| XL  32 PATS | 6,665 bytes. Patterns 00 through 1F fit a 64 KiB 800XL or any supported expanded machine. |
| XE 160 PATS | 31,241 bytes. Patterns 00 through 9F require a 130XE or compatible expansion, even if the order is short. |

Editing or assigning pattern **20** hex or higher expands an XL song. **Ctrl+Z** restores the previous size when you undo the edit that first expanded it. **Ctrl+Y** restores the expansion. Press **Ctrl+S** to check the size and **Esc** to return without writing.

Earlier high patterns stay safe. Undoing a later edit or shortening the order does not remove them. A song loaded in XE format stays expanded. Keep an XL copy before experimenting with high patterns.

### Recover from a disk problem

When you confirm an overwrite, the tracker writes a **.TMP** file beside the old song. After verification it renames the old **.ANT** to **.BAK**, installs the new file and removes the backup. If installation fails, it tries to restore the previous name.

| Message | What to do |
| --- | --- |
| DISK ERROR | Keep the tracker open. Try a fresh name on a writable disk with space. Some handlers do not support the rename needed for an overwrite. |
| TMP/BAK EXISTS | A file with the same base name already uses one of these extensions. V042 leaves it alone. Choose another name. |
| SAVED + BAK | The new song is installed. The previous version remains as .BAK. Preserve it separately before the next overwrite. |
| RECOVER .BAK | The old version could not be put back. Save the song in memory under a fresh name. Keep both the .BAK and .TMP files. |

**After an interruption**

Using DOS or the host computer, copy any remaining .BAK and .TMP files to different, unused names such as OLD.ANT and TEST.ANT. Load and listen to each copy before removing anything. An interrupted .TMP may be incomplete.

## Make a variation

Load **ORBIT.ANT** and stay stopped. In **Q**, press **Down** twice to reach 003. Press **Shift+D**. The tracker opens pattern 10 in W. Only bar 3 now points to this copy. The other bars keep their notes.

![The first eight rows of L3 selected in pattern 10](screenshots/orbit/block.png)

**Mark the melody**

From L1 row 0 press **Right** twice, **Shift+B**, then **Down** seven times. BLOCK 1X08 means one voice across eight rows. The gold notes and dots show the selection.

**Make it answer**

Press **Shift+plus** twice to raise these four notes by a whole tone. Press **Shift+U** once for more volume. Press **Esc** to finish.

### Move or layer a block

| In W | What happens |
| --- | --- |
| Shift+B, arrows | Mark opposite corners in either direction. Follow switches off. Esc cancels the mark. |
| Ctrl+C / Ctrl+X | Copy or cut the selection. Both release the mark. Cutting requires a mark. |
| Ctrl+V / Ctrl+M | Paste at the top left of the destination. Ctrl+V replaces every cell. Ctrl+M skips empty cells and keeps ties. BLOCK TOO BIG means the entire block must fit. |
| Shift+F / Shift+U | Lower or raise note volumes by one. Like transpose, this affects the marked block or the whole voice. One note at a limit cancels the edit. |

![Looping positions 002 and 003 in Song](screenshots/orbit/range.png)

**Hear the transition**

Press **Q**, **Up**, **Shift+L**, **Down**, **Shift+L**. LOOP 002-003 repeats both bars. **Esc** in Q releases the loop. **Space** stops and clears it.

**Save the variation**

Press **Ctrl+S**, type **ORBITVAR**, then **Return**. The file keeps the new notes and order. The loop points stay out of the file.

## Write a stereo echo

Load **ECHO.ANT**. Press **Space** and listen on headphones for the melody moving from L2 to R2.

![Echo playing on two POKEYs](screenshots/echo.png)

**Read the reply**

In pattern 01, L2 starts on A-419. Two rows later R2 answers with A-416. The last digit is the volume. Both use instrument 1.

**Listen closely**

Move to L2 and press **Shift+R** to solo it. Move to R2 and press **Shift+R** again to hear the reply alone. Press it once more to hear the full mix.

### Build a call and response

Start **TRACKER.XEX** fresh. Press **Right** for L2, **I** for instrument 1 and **O** for octave 4. Check STEP 1.

```text
Z   -   X   -   C   -   B   -
```

From row 8 press **Up**, **Shift+B**, then **Up** seven times to mark rows 0 to 7. Press **Ctrl+R** for STEP 2. Press **Shift+E**, then **P**. R2 answers at row 2. Compare with **Ctrl+Z** and **Ctrl+Y** while it loops.

### Choose the space between notes

| Setting or message | What to do |
| --- | --- |
| STEP 0 | Double the part on the opposite chip with no delay. |
| STEP 1, 2, 4 or 8 | Delay the answer by this many rows. Ctrl+R changes the delay while the block stays marked. |
| MARK 1 VOICE | Select one voice with at least one note. Avoid starting on a tie. |
| VOICE BUSY | Leave the destination span empty. A tie immediately after the answer also blocks it. Choose a different delay or shorten the phrase. |
| BLOCK TOO BIG | Reduce STEP or select fewer rows so the answer ends by row F. |

**Edit the echo**

Shift+E copies notes and ties, reducing volume by three to a minimum of 1. The clipboard stays intact. Try Shift+F on R2 for a softer reply.

## Use a real Atari

V042 has been tested only in Atari800 with a host folder mounted as D1. Nothing on this page has been confirmed on a physical Atari or with a real DOS. Treat your first session as a test and keep copies of your songs elsewhere.

### Leave room below $2000

The tracker loads at **$2000** and uses memory up to **$BBFF**. It does not check where DOS ends. DOS and any resident handlers must finish below $2000, or loading TRACKER.XEX overwrites them. To check, boot your DOS with BASIC and type this line. The result must be **8192** or lower. Then restart with BASIC off.

```text
PRINT PEEK(743)+256*PEEK(744)
```

### Extended memory and RAM disks

On a 130XE or compatible expansion the tracker takes four extended banks for patterns 20 through 9F hex. It does not check whether anything else uses them, and it writes to them as soon as it starts.

| When | What happens to the banks |
| --- | --- |
| Startup, Ctrl+N, Ctrl+D or loading an XL song | The tracker erases 12 KiB in each of two banks. |
| Loading an XE song | The song fills the other two banks and the tracker switches to them. |

**RAM disk**

A RAM disk in extended memory loses files when the tracker starts. Copy them to a real disk first and set the RAM disk up again after you leave the tracker. A DOS that keeps part of itself in extended memory can crash. A 64 KiB 800XL has no extended memory, so none of this applies to it.

The banks are the ones selected by PORTB values **$E3**, **$E7**, **$EB** and **$EF**. Larger expansions use the same four.

### Disks and DOS

| Limit | What to know |
| --- | --- |
| D1 only | Projects load from and save to D1. There is no drive or folder selector. |
| File picker | Ctrl+B reads the standard Atari DOS 2 directory listing. If your DOS lists files in another format, the picker may show no projects. Type the name instead. |
| Overwrite | Replacing a song needs DOS rename and delete support and room for a second copy. If your DOS refuses, save under a new name. See page 10. |
