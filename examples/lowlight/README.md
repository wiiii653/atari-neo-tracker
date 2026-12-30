# Lowlight

**Original song · E major · 76 BPM, swing 5 · 49 bars · 2 min 35 s · fits a 64 KiB 800XL**

A slow song over a bass line that steps down from E to F# in the verse.
The snare falls on beat 3. The chorus borrows a D major chord before
returning to B. The song uses 29 patterns in 49 positions.

| File | How to use it |
| --- | --- |
| [LOWLIGHT.ANT](LOWLIGHT.ANT) | Put on D1. Run TRACKER.XEX, press **Ctrl+L**, type **LOWLIGHT**, press **Return**, then **Space**. |
| [Lowlight.mp3](Lowlight.mp3) | The whole song recorded from Atari800 stereo output. |

## Sections

| Positions | Section | Chords, one per bar |
| --- | --- | --- |
| 001–004 | Intro: plucked chords, bass from 003 | E, Emaj7/D#, C#m7, C#m7/B |
| 005–012 | Verse: lead on L3, repeats on R3 three rows later | Intro chords, then Amaj7, G#m7, F#m7, Bsus and B |
| 013–020 | Chorus: second line on R3 | Amaj7, E/G#, F#m7, D and B twice |
| 021–028 | Verse again | |
| 029–036 | Solo over the verse chords | |
| 037–044 | Chorus | |
| 045–049 | Intro patterns as the ending, then a held E chord | |

## Voices and instruments

| Voice | Instrument | Part |
| --- | --- | --- |
| L1 and R1 | 0, 1 | Bass in the centre. Instrument 1 starts with a downward pitch sweep and serves as the kick. |
| L2 | 3, 4, 6 | Snare, closed hat and open hat |
| R2 | 9, B, C, D | Chords. Each instrument loops four pitch steps: major, major seventh, minor seventh and suspended seventh. |
| L3 | 2, 5 | Lead, and the intro plucks shared with R3 |
| R3 | 2, 5, 7 | Delayed repeats in the verse and solo, a harmony line in the chorus |

Instrument 7 is the lead without its attack. A tie on the first row of
a pattern is silent, so a repeat on R3 that is held across a bar line
restarts there with instrument 7.

## Source and checks

Claude, an AI model made by Anthropic, wrote this song for Atari Neo
Tracker in December 2026. The score is the `lowlight()` function in
[example_songs.py](../../tools/tracker/example_songs.py), which writes
this file. `make check-songs` regenerates the file, loads it in Atari800
and compares 30,861 stereo updates with the offline compiler on the 800XL,
130XE and 1088XE models. The song has not been played on real hardware.
Music and recordings have [separate terms](../../LICENSING.md).

[Tideline](../tideline/) · [Longwave](../longwave/) · [Back to Atari Neo Tracker](../../README.md)
