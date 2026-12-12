# Atari Neo Tracker

A six-voice stereo POKEY tracker for **PAL Atari XL/XE** computers. Write notes, arrange patterns and shape instruments on the Atari. The offline browser companion turns a saved song into a standalone player XEX.

**[Download the V039 kit](https://raw.githubusercontent.com/wiiii653/atari-neo-tracker/main/downloads/atari-neo-tracker-v039-credits.zip)** · [Musician’s guide](docs/GUIDE.md) · [Example song](examples/the-less-i-know-the-better/) · [Build and test](docs/DEVELOPMENT.md)

| **W** · Pattern editor | **E** · Instrument editor |
|:---:|:---:|
| ![Pattern 85 playing across six POKEY voices](docs/screenshots/pattern.png) | ![Instrument 3 with the third envelope step selected](docs/screenshots/instrument.png) |
| **Q** · Song order | **/** · Keyboard reference |
| ![Position 118 in the 160-bar arrangement](docs/screenshots/song.png) | ![Transport, song, pattern and disk shortcuts](docs/screenshots/help.png) |

*Captured in Atari800 on a PAL 130XE while playing the included arrangement of Tame Impala’s “The Less I Know The Better”.*

## Play the example

1. Unzip the kit into a new folder. Set the emulator to **PAL**, enable **stereo POKEY**, disable BASIC and mount that folder as writable **D1**.
2. Run `TRACKER.XEX` and load the project for your machine.

| Machine | Project | Keys after startup |
| --- | --- | --- |
| 130XE or compatible expansion | `TRACKER.V35` · all 160 bars | **Ctrl+L** |
| 64 KiB 800XL | `TRACKER1.V35` · first 32 bars | **Q**, **1**, **Ctrl+L**, **Return** |

3. Press **Space** to play. **Shift+W** follows the current pattern. **P** loops a pattern from the Pattern or Instrument view.
4. Before saving edits, press **Q**, **2** to select a spare slot in a freshly unpacked kit. **Ctrl+S overwrites the selected slot.**

For Atari800 on Linux, run this from the unpacked folder after enabling stereo in the sound settings. Use `-xl` in place of `-xe` for the 800XL.

```sh
atari800 -xe -pal -nobasic -Hdevicename D -H1 "$PWD" -hreadwrite -run "$PWD/TRACKER.XEX"
```

**No emulator handy?** Open `export.html` in a desktop browser, choose **Open** and select `the-less-i-know-the-better.v035.json`. This arrangement uses browser presets. To compile an Atari project with its native instruments, choose **Native file → XEX** and select a `.V35` file.

## Compose on the Atari

- **Arrange** up to 192 song positions using 16-row patterns. Set 40–250 BPM or fixed ticks per row and add swing.
- **Edit** six voices across two chips. Each side has one joined 16-bit voice and two 8-bit voices. Copy, transpose, mute or solo a channel, or link a stereo pair.
- **Design** 16 instruments with eight-step volume and pitch envelopes, eight distortion settings, decay, hold and loop modes.
- **Work live** with eight levels of undo and redo. Four interrupts per PAL frame keep playback running during edits. Disk operations stop the transport.

## Build and verification

With Python 3, GNU Make and cc65 installed, run `make` to build both editors and `build/tracker-v039.zip`. See [development notes](docs/DEVELOPMENT.md) for the test dependencies and timing checks.

V039 was tested in Atari800 on emulated 800XL, 130XE and 1088XE systems. A five-minute run with 1,650 scripted key events matched all 59,833 stereo updates from the offline compiler. Physical Atari hardware, NTSC and DOS disk images remain unverified.

## Credits

vibecoded by ognjen, december 2026

The native interface draws on [Chaos Music Composer](https://www.atarimania.com/games/atari-400-800-xl-xe-utilities-chaos-music-composer-37606/print?print=1). The player is derived from the v035 stereo demo engine. The [example](examples/the-less-i-know-the-better/) is an editable Atari interpretation of **“The Less I Know The Better” by Tame Impala**. Its notes and envelopes were reconstructed from the demo arrangement.
