# Orbit

An original four-bar loop for the [V042 user manual](../../docs/MANUAL.md).
It runs at 128 BPM with swing 2. Three patterns play in the order
`00 01 00 02`. Listen for the repeated bass line underneath the three
different lead phrases.

| File | How to use it |
| --- | --- |
| [ORBIT.ANT](ORBIT.ANT) | Put on D1. Run TRACKER.XEX, press Ctrl+L, type ORBIT, press Return, then Space. The project fits a 64 KiB 800XL. |
| [Orbit.mp3](Orbit.mp3) | Listen to two passes recorded from Atari800 stereo output. The recording is trimmed and fades at the end. |
| [ORBIT.XEX](ORBIT.XEX) | Run the standalone v035 player export on PAL 1088XE with stereo POKEY and BASIC off. |

Use **Ctrl+S** and a different name to keep your own version. To recreate
the song from an empty tracker, follow pages 3 and 4 of the
[printable manual](../../docs/Atari-Neo-Tracker-V042-Manual.pdf).

## Parts

| Voice | Instrument | Part |
| --- | --- | --- |
| L1 | 0 | Sustained C2, G2, A2, G2 on the beats |
| R1 | 3 | Kick on all four beats |
| L2 and R2 | 2 | Linked noise snare on beats 2 and 4, with Fade set to SLOW |
| R3 | 4 | Hat on the offbeats |
| L3 | 1 | Eight-note plucked melody. The last bar resolves to C4. |

The editor wrote the project through Atari800's D1 device. The
[lesson check](../../tools/tracker/check_orbit.py) starts from the locally built
V042 kit and types the notes using Atari800 input playback. It compares
the resulting file with this example, reboots the emulator, reloads it,
plays it and saves a second copy.

[Page 11](../../docs/MANUAL.md#make-a-variation) turns the third bar into a variation. The Atari800 check also saves ORBITVAR.ANT and compares the two-bar rehearsal with the offline compiler.
