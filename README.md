# Atari Neo Tracker

A six-voice stereo POKEY tracker for **PAL Atari XL/XE** computers. Write notes, arrange patterns and shape instruments on the Atari. The offline browser companion turns a saved song into a standalone player XEX.

**[Download V042](https://raw.githubusercontent.com/wiiii653/atari-neo-tracker/main/downloads/atari-neo-tracker-v042.zip)** · [Roadmap](docs/ROADMAP.md) · [User manual](docs/MANUAL.md) · [PDF](docs/Atari-Neo-Tracker-V042-Manual.pdf) · [Controls](docs/GUIDE.md) · [ANT format specification](docs/ANT-FORMAT.md) · [Example song](examples/the-less-i-know-the-better/) · [Build and test](docs/DEVELOPMENT.md)

| **W** · Pattern editor | **E** · Instrument editor |
|:---:|:---:|
| ![Pattern 7F playing across six POKEY voices](docs/screenshots/pattern.png) | ![Instrument 3 with the third envelope step selected](docs/screenshots/instrument.png) |
| **Q** · Song order | **/** · Keyboard reference |
| ![Position 118 in the 160-bar arrangement](docs/screenshots/song.png) | ![Transport, song, pattern and disk shortcuts](docs/screenshots/help.png) |

*Atari800, PAL 130XE. Pattern, Instrument and Song show the Tame Impala arrangement. Help shows the new shortcuts during an Orbit rehearsal.*

## What’s new in V042

The native Atari editor now lets you make a variation, move a phrase, rehearse a transition and write a stereo echo.

| Make bar 3 independent | Rehearse bars 2 and 3 |
|:---:|:---:|
| ![Eight rows selected in Orbit](docs/screenshots/orbit/block.png) | ![Looping positions 002 and 003](docs/screenshots/orbit/range.png) |

1. Load **ORBIT.ANT**. In **Q**, move to 003 and press **Shift+D**. The tracker finds an empty, unassigned pattern and opens the copy. Bar 1 keeps the original.
2. In **W**, press **Shift+B** and move the arrows to mark a passage. **Shift+plus/minus** transposes it. **Shift+U/F** adjusts note volumes. **Ctrl+C/X** copies or cuts. Paste with **Ctrl+V**, or **Ctrl+M** to skip empty cells.
3. In **Q**, press **Shift+L** at 002 and again at 003. The two bars repeat until **Space** stops playback. **Esc** in Song releases the loop and keeps playback running.

**Hear a stereo echo.** Load [ECHO.ANT](examples/echo/ECHO.ANT) and compare L2 with R2. To make your own, mark a passage in one voice, choose a delay with **Ctrl+R**, then press **Shift+E**. The opposite POKEY plays a quieter answer. Each repeat is an editable note. [Listen to Echo](examples/echo/Echo.mp3) · [Echo workshop](docs/MANUAL.md#write-a-stereo-echo)

See the [Orbit workshop](docs/MANUAL.md#make-a-variation) for the exact keys. ANT files keep their V037 layout.

## Write your first song

Follow the [user manual](docs/MANUAL.md) or [print the thirteen-page PDF](docs/Atari-Neo-Tracker-V042-Manual.pdf).
Pages 3 and 4 walk through **Orbit**, an original four-bar loop entered entirely in Atari800.
The kit includes [ORBIT.ANT](examples/orbit/ORBIT.ANT), the [standalone player](examples/orbit/ORBIT.XEX)
and a [stereo recording](examples/orbit/Orbit.mp3). Run TRACKER.XEX, press **Ctrl+L**, type **ORBIT**, press **Return**, then **Space**.

## Play three full songs

Tideline, Lowlight and Longwave are original songs written for the tracker. Each page lists the sections, voices and instruments and links a stereo recording.

| Song | Tempo and length | Machine |
| --- | --- | --- |
| [Tideline](examples/tideline/) | 104 BPM, 2 min 12 s | 64 KiB 800XL or larger |
| [Lowlight](examples/lowlight/) | 76 BPM with swing, 2 min 35 s | 64 KiB 800XL or larger |
| [Longwave](examples/longwave/) | 122 BPM, 2 min 39 s | 130XE or compatible expansion |

The V042 kit does not include them. Download an ANT file from its page and put it on **D1**. Press **Ctrl+L**, type the song name, press **Return**, then **Space**.

## Public Beta 6

The updated manual covers automatic Follow, the D1 file picker, and the Beta 5 display fix. The kit includes the MIT licence for the original tracker code and a separate notice for the music and v035 demo player.

## Public Beta 5

The Atari file picker displays correctly when opened from a pattern in extended memory. Press **Ctrl+B** in the Load or Save prompt to browse D1.

## Public Beta 4

**Follow** turns on whenever you start a song with **Space** or **Shift+Space**. The Pattern and Song views track the playing bar. Press **Shift+W** to stay on a bar while you edit, then press it again to resume following.

## Public Beta 3

- **Atari file picker.** Open Load or Save and press **Ctrl+B** to browse the projects on D1. Select a filename with **Up / Down** and **Return**.
- **Demo arrangement.** The kit includes the editable **LESSIKNO.ANT** with bass and percussion refitted to the release 135 demo. The full-song preset and 800XL excerpt use the revised instruments too.

## Public Beta 2

- **Browser controls.** Space activates the focused button. Press Escape to leave the button or click a pattern cell to use Space for playback.
- **Atari tempo.** Pressing T or Y at a tempo limit leaves the saved state and Undo/Redo history intact.

## What changed in V041

- **Verified saves.** Before replacing a song, the tracker writes and reads back a temporary copy. It keeps the original as a backup until the new file is in place. Allow enough space for a second copy. See [file recovery](docs/MANUAL.md#protect-your-projects).
- **Stereo Link resets on load.** The next note affects only the selected voice. Use **Tab** in Pattern to link again.
- **Undo restores XL compatibility.** Undo the edit or assignment that first expanded a 32-pattern project and it fits the 800XL again. Redo restores the expanded version. The Save panel shows the project size.

## Play the Tame Impala arrangement

The kit includes [LESSIKNO.ANT](examples/the-less-i-know-the-better/LESSIKNO.ANT). Mount it on writable **D1**, then press **Ctrl+L**, **Ctrl+B**, and select **LESSIKNO.ANT**. The full song requires a 130XE or compatible expansion.

1. Unzip the V042 kit into a new folder. Set the emulator to **PAL**, enable **stereo POKEY**, disable BASIC and mount that folder as writable **D1**.
2. Run `TRACKER.XEX` and load the project for your machine.

| Machine | Project | Keys after startup |
| --- | --- | --- |
| 130XE or compatible expansion | `TRACKER.ANT` · all 160 bars | **Ctrl+L**, **Return** |
| 64 KiB 800XL | `TRACKER1.ANT` · first 32 bars | **Q**, **1**, **Ctrl+L**, **Return** |

3. Press **Space** to play. The editor follows automatically. **Shift+W** toggles Follow. **P** loops a pattern from the Pattern or Instrument view.
4. To save a copy, press **Ctrl+S**, type **REMIX** and press **Return**. The tracker writes `D1:REMIX.ANT`. Press **Y** only if you want to replace an existing file.

For Atari800 on Linux, run this from the unpacked folder after enabling stereo in the sound settings. Use `-xl` in place of `-xe` for the 800XL.

```sh
atari800 -xe -pal -nobasic -Hdevicename D -H1 "$PWD" -hreadwrite -run "$PWD/TRACKER.XEX"
```

**No emulator handy?** Open `export.html` in a desktop browser, choose **Open** and select `the-less-i-know-the-better.v035.json`. This arrangement uses browser presets. To compile an Atari project with its native instruments, choose **Native file → XEX** and select an `.ANT` or legacy `.V35` file.

## Compose on the Atari

- **Arrange** up to 192 song positions using 16-row patterns. Set 40–250 BPM or fixed ticks per row and add swing.
- **Edit** six voices across two chips. Each side has one joined 16-bit voice and two 8-bit voices. Copy, transpose, mute or solo a channel, or link a stereo pair.
- **Design** 16 instruments with eight-step volume and pitch envelopes, eight distortion settings, decay, hold and loop modes.
- **Work live** with eight levels of undo and redo. Four interrupts per PAL frame keep playback running during edits. Disk operations stop the transport.

## Saving songs

**Ctrl+S** and **Ctrl+L** open a filename prompt. Type up to eight letters or digits, starting with a letter. Press **Return** to accept the displayed name or **Esc** to cancel. The tracker adds `.ANT` automatically. The numbered slots remain available in Song view.

[ANT projects](docs/ANT-FORMAT.md) use the existing V037 binary layout. The tracker can still load `.V35` songs. Use **Tab** at the load prompt to select the older extension when both files exist.

## Build and verification

With Python 3, GNU Make and cc65 installed, run `make` to build both editors and `build/tracker-v042.zip`. See [development notes](docs/DEVELOPMENT.md) for the test dependencies and timing checks.

V042 was tested in Atari800 on emulated 800XL, 130XE and 1088XE systems. A five-minute run with 1,650 scripted key events matched all 59,833 stereo updates from the offline compiler. Physical Atari hardware, NTSC and DOS disk images remain unverified. Before running it on a real Atari, read the [memory, RAM disk and DOS limits](docs/MANUAL.md#use-a-real-atari).

## Licensing

The original tracker code and the v035 demo player are available under the [MIT licence](LICENSE). The music and recordings have separate terms. [Licensing scope and music credits](LICENSING.md)

## Credits

vibecoded by ognjen, december 2026

The native interface draws on [Chaos Music Composer](https://www.atarimania.com/games/atari-400-800-xl-xe-utilities-chaos-music-composer-37606/print?print=1). The player is the v035 stereo engine Ognjen wrote for the demo. The [example](examples/the-less-i-know-the-better/) is an editable Atari interpretation of **“The Less I Know The Better” by Tame Impala**. Its notes and envelopes were reconstructed from the demo arrangement.
