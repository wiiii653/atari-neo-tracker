# The Less I Know The Better

**Tame Impala · Atari stereo POKEY arrangement · 128 BPM · 160 bars · 5 minutes**

The editable score comes from the release 135 Atari demo’s stereo POKEY data and note timing. **LESSIKNO.ANT** uses envelopes fitted to the demo’s bass and percussion, including separate cells for some bass releases and kick tails. It uses standard Neo Tracker notes and instruments and opens in Beta 2. Playback still uses the sixteenth-note grid and approximates the original register stream.

## Music credits

- **Original song** — “The Less I Know The Better,” written by Kevin Parker and performed by Tame Impala. [Original recording credits](https://www.youtube.com/watch?v=PvM79DJ2PmM)
- **Atari POKEY arrangement** — Ognjen and Codex, as credited in the Atari demo.
- **MIDI score used by the demo** — `The Less I Know The Better.mid`, MidiShow item 200337, uploaded by Onam1TheR3vival. MidiShow lists the MIDI’s first track as `SUPREMEMIDI©2021`. [MIDI source](https://www.midishow.com/en/midi/the-less-i-know-the-better-midi-download-200337)

## Project files

| File | Where to open it | Contents |
| --- | --- | --- |
| [LESSIKNO.ANT](LESSIKNO.ANT) | Native editor, **Ctrl+L**, type **LESSIKNO**, **Return** | Full 160-bar arrangement for the 130XE or compatible expansion |
| [TRACKER.ANT](TRACKER.ANT) | Native editor, slot 0 | Earlier Beta 2 conversion, all 160 patterns on a 130XE or compatible expansion |
| [TRACKER1.ANT](TRACKER1.ANT) | Native editor, slot 1 | First 32 patterns of the Beta 2 conversion for an 800XL |
| [the-less-i-know-the-better.v035.json](the-less-i-know-the-better.v035.json) | Browser editor, **Open** | All 160 bars mapped to the browser’s six presets |

The [V041 kit](https://raw.githubusercontent.com/wiiii653/atari-neo-tracker/main/downloads/atari-neo-tracker-v041-beta.2.zip) includes the editors, TRACKER.ANT, TRACKER1.ANT and the browser project. Download LESSIKNO.ANT separately for the revised sound. The preset shortcuts below use the kit filenames on D1.

## Explore the arrangement

1. Load slot 0 with **Ctrl+L**, **Return**. On a 64 KiB machine, use **Q**, **1**, **Ctrl+L**, **Return** for slot 1.
2. Press **Ctrl+S**, type **REMIX**, then press **Return** to save a copy under a new name. Press **Q** to enter Song view.
3. Press **>** once to move to position 017. Press **Return** to open pattern `10`. Positions use decimal numbers and pattern identifiers use hexadecimal.
4. Press **P** to loop it. Move the cursor to a voice and press **Shift+R** to solo it. Press **Shift+R** again to hear the full mix.
5. On a note, press **Return** to pick its instrument. Press **E** to edit the envelope. All notes using that instrument share your changes. **Ctrl+Z** undoes an edit.

For a player XEX with the Atari patches, open `export.html`, choose **Native file → XEX**, and select an .ANT file. The browser JSON project has its own sound palette.

[Full controls](../../docs/GUIDE.md) · [Back to Atari Neo Tracker](../../README.md)
