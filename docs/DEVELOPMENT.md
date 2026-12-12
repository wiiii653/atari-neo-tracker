# Building and testing Atari Neo Tracker

This is a standalone repository. The native source lives in
`tools/tracker/native.s` and its assembly includes. `ui.py` generates
the 1 KiB font, four editor panels and display tables.
`assets/player/less-i-know-release-v035.xex` supplies the original stereo player.
The offline exporter removes its music banks when preparing the template.
The editable example in `examples/the-less-i-know-the-better/TRACKER.V35` is separate.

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
| `make all` | Both editors and `build/tracker-v039.zip` |
| `make check` | Native editing, memory, interrupt and export tests |
| `make check-timing` | Atari800 stereo recording comparisons |

The native app version is V039. V037 identifies the editable file layout,
and v035 identifies the original playback engine. The file names preserve
these distinctions for compatibility with existing projects and tools.

For a new build, test the ZIP in an empty folder. Load the example, make a
change in each editor and save to a spare slot. Check the saved song after
a reload. For hardware reports include the XEX SHA-256, machine model,
memory expansion, video standard, OS, storage device and stereo setup.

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
