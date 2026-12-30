# Building and testing Atari Neo Tracker

This is a standalone repository. The native source lives in
`tools/tracker/native.s` and its assembly includes. `ui.py` generates
the 1 KiB font, four editor panels and display tables.
`assets/player/less-i-know-release-v035.xex` supplies the original stereo player.
The offline exporter removes its music banks when preparing the template.
The editable example in `examples/the-less-i-know-the-better/TRACKER.ANT` is separate.

## Build from source

Use Python 3.9+, GNU Make, cc65 (ca65 and ld65) and Node.js 18+ for the
build and unit tests. Install Atari800 separately for the timing test.
The browser-only build needs Python 3. Set CA65 and LD65 if the binaries
are outside PATH.

```sh
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements-dev.txt
make all PYTHON=.venv/bin/python
make check PYTHON=.venv/bin/python
```

| Command | Output |
| --- | --- |
| `make tracker-native` | `build/v035-tracker-native.xex` |
| `make tracker` | `build/v035-tracker.html` |
| `make all` | Both editors and `build/tracker-v042.zip` |
| `make check` | Native editing, memory, interrupt and export tests |
| `make check-orbit` | Compose Orbit in Atari800, verify playback and test V042 saves, Link and capacity |
| `make check-echo` | Compose Echo with 446 key presses, then verify every delayed voice and the saved score |
| `make check-songs` | Load Tideline, Lowlight and Longwave in Atari800 and compare every stereo update with the compiler |
| `make check-timing` | Atari800 stereo recording comparisons |

The native app version is V042. The [ANT format specification](ANT-FORMAT.md)
describes the V037 project layout. The original playback engine is v035.
The Atari filename prompt lives in `tools/tracker/filenames.inc`, disk I/O
and validation in `projects.inc` and `save.inc`, and the browser reader in `music.js`.
The native D1 picker is in `directory.inc`. It reads DOS-format records
through CIO and uses staging memory while playback is stopped.

For a new build, test the ZIP in an empty folder. Load the example, make a
change in each editor and save under a new name. Check the saved song after
a reload. For hardware reports include the XEX SHA-256, machine model,
memory expansion, video standard, OS, storage device and stereo setup.

## Native editing in V042

- `blocks.inc` walks an inclusive rectangle, storing packed cell pairs in
  PAT_COPY. A zero clip width means whole-pattern paste. The editor stages
  changes in the 256-byte DISK_BUFFER outside CIO, validates the complete
  operation, then takes a history snapshot only if the pattern differs.
- `echo.inc` stages a single marked voice on its opposite chip. It checks
  the whole delayed range and the following tie before committing. The
  operation uses no interrupt time or new audio registers. The pattern
  display now computes hex digits in the UI to free 320 table bytes.
- `clone.inc` uses that buffer first as a map of all 192 order entries and
  then to copy 192 bytes between banks. A clone record stores the original
  pattern ID at history offset 197. Other records use $FF there. Undo
  detaches the order entry before clearing the clone. Forward edits and
  redo publish the complete pattern before switching the order entry.
- `rehearsal.inc` stores one-based inclusive positions. A zero end means
  normal playback. The ISR checks the end once per bar and resets the
  fractional accumulator when wrapping. Editing the order can invalidate
  a marker. The editor checks bounds before releasing the order snapshot.
- The V042 binary has 175 bytes free below the $BC00 limit. Check the
  build guard in `build_native.py` before extending it. The disk buffer,
  XEX load address and OS vector addresses are unchanged.

## Rebuild the printed manual

The kit includes a checked-in PDF. To edit it, change `docs/MANUAL.md`.
Each second-level heading starts a page. Update the layout table in
`tools/tracker/build_manual.py` when adding pages or tables. On Linux
install Lato and DejaVu Sans Mono in the system TrueType font directory,
then run the following from the repository root.

```sh
.venv/bin/python -m pip install reportlab==5.1.3
make manual PYTHON=.venv/bin/python
make all PYTHON=.venv/bin/python
```

The renderer checks page height. Render the PDF and inspect screenshots
and line wrapping before packaging it.

## PAL audio timing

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
make check-orbit check-echo check-songs check-timing PYTHON=.venv/bin/python ATARI800=/usr/bin/atari800
```

`tools/tracker/example_songs.py` holds the scores of Tideline, Lowlight
and Longwave and writes their ANT files. A unit test compares the files
with the scores. After changing a score, run the file, then
`check_songs.py record` to capture new recordings in real time. That
step needs ffmpeg.

## Storage and history

The V042 save path uses CIO on D1. A read-only probe distinguishes an
absent name from an inaccessible one. The editor writes new names
directly. For a confirmed replacement it first checks that the sibling
.TMP and .BAK names are unused. It writes the temporary file, closes
and reopens it, compares the base project in staging and each XE page
against the live banks, and checks EOF and close. Only then does XIO 32
rename the original to .BAK and the temporary file to .ANT. XIO 33
removes the backup on success. A failed installation triggers rollback.
If rollback fails, both files remain for recovery. This sequence requires
exclusive use of the project names and cannot guarantee atomicity across
power loss or DOS directory damage.

History byte 196 stores capacity before an edit. The restore path swaps
that byte before mapping XE memory. Undo can therefore reverse the
promotion even when the new pattern was only assigned in the order.
A load resets Stereo Link when the new project commits. Failed or
cancelled loads keep the existing edit state.

## Native build verification

Atari800 tests used PAL, stereo POKEY, Altirra OS, BASIC disabled and
a writable host directory on D1. The 130XE and 1088XE loaded and saved
the full 160-pattern arrangement byte for byte. The 64 KiB 800XL did
the same with the 32-pattern excerpt.

The Orbit replay enters 132 keys from an empty editor on all three
models. It compares all 1,496 stereo updates against the offline
compiler, checks two consecutive verified overwrites with Link enabled
before load, and checks that XL files saved after undo on an expanded
machine reopen on the 800XL. The py65 suite injects write and close
failures, readback corruption, name collisions, rename and rollback
failures, and failed backup cleanup.

On an emulated 130XE, an older `TRACKER.V35` loaded by automatic
fallback and saved as `IMPALA.ANT` with identical bytes. On an emulated
800XL, the minimal writer from the specification produced a working
`TONE.ANT`. Its exported register stream matched the specified 50 ticks
of A4 followed by 350 ticks of silence.

The page 11 replay clones Orbit position 003, transposes the first half
of L3 and raises those note volumes. It checks the complete ORBITVAR.ANT
file, all 18 register bytes of the first 748-tick rehearsal pass and the
six control registers on the second pass.

The live-edit regression measured 3,360 updates per voice on each of
the three PAL models. With all six voices changing on every tick, each
voice maintained a 78-scanline interval during pitch, instrument and
order changes. Identical pastes, undo/redo and bank changes matched the
unedited recording at scanline resolution. A full five-minute pass with
1,650 scripted key events also matched all 59,833 stereo updates.

Tideline and Lowlight matched the compiler on the 800XL, 130XE and
1088XE for 26,234 and 30,861 stereo updates. Longwave, with 67 patterns,
matched 31,780 updates on the 130XE and 1088XE.

Physical hardware, NTSC and DOS disk images remain unverified.

SHA-256 of the tested native editor XEX
`82aeae043ae233ea1df6ee58a0a85994cc926c25bdf0e7d9b8c56cf6fbd8038c`


## Browser keyboard regression

After building the kit, test the packaged HTML using Chromium. This optional
check exercises toolbar and grid buttons, title entry, Escape and playback.

```sh
.venv/bin/python -m pip install playwright
.venv/bin/python -m playwright install chromium
.venv/bin/python tools/tracker/check_keyboard.py
```
