# Longwave

**Original song · C# minor · 122 BPM · 81 bars · 2 min 39 s · needs a 130XE or compatible expansion**

A sixteenth-note figure on R2 runs through the whole song. The other
voices enter over it one at a time, drop out for a breakdown and return.
The song uses 67 patterns in 81 positions, more than the 32 patterns a
64 KiB machine holds.

| File | How to use it |
| --- | --- |
| [LONGWAVE.ANT](LONGWAVE.ANT) | Put on D1. Run TRACKER.XEX, press **Ctrl+L**, type **LONGWAVE**, press **Return**, then **Space**. |
| [Longwave.mp3](Longwave.mp3) | The whole song recorded from Atari800 stereo output. |

## Sections

| Positions | Section | Chords, one per bar |
| --- | --- | --- |
| 001–008 | Intro: the figure fades in, hats and long bass notes from 005 | C#m7, Amaj7, F#m7, two bars each, then G#m7, B |
| 009–016 | Groove: bass in octaves, drums, chords on L3 | Same eight bars |
| 017–032 | Theme and its answer, with repeats on R3 | Same eight bars twice |
| 033–040 | Lift: second line on R3 | Amaj7, B, C#m7, E/G# twice |
| 041–048 | Breakdown: drums stop, hats return in 045, snare build in 047–048 | Intro chords |
| 049–064 | Theme and answer with a harmony line on R3 | |
| 065–072 | Lift again | |
| 073–081 | Ending: voices leave, the figure fades, held C#m7 chord | Intro chords |

## Voices and instruments

| Voice | Instrument | Part |
| --- | --- | --- |
| L1 and R1 | 0, 1 | Bass in the centre. Instrument 1 starts with a downward pitch sweep and serves as the kick on every beat. |
| L2 | 3, 4, 6 | Snare, closed hat and open hat |
| R2 | E, 5 | Sixteenth-note figure on four notes that stay close together from chord to chord. One pluck in the last bar. |
| L3 | 2, 9, B, C | Lead, or looping chord instruments where the lead rests |
| R3 | 2, 7 | Delayed repeats or a harmony line |

Instrument 7 is the lead without its attack. A tie on the first row of
a pattern is silent, so a repeat on R3 that is held across a bar line
restarts there with instrument 7.

## Source and checks

Claude, an AI model made by Anthropic, wrote this song for Atari Neo
Tracker in December 2026. The score is the `longwave()` function in
[example_songs.py](../../tools/tracker/example_songs.py), which writes
this file. `make check-songs` regenerates the file, loads it in Atari800
and compares 31,780 stereo updates with the offline compiler on the 130XE
and 1088XE models. The song has not been played on real hardware.
Music and recordings have [separate terms](../../LICENSING.md).

[Tideline](../tideline/) · [Lowlight](../lowlight/) · [Back to Atari Neo Tracker](../../README.md)
