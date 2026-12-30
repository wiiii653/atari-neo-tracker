# Tideline

**Original song · A major · 104 BPM · 57 bars · 2 min 12 s · fits a 64 KiB 800XL**

A mid-tempo song with a verse, a chorus and a bridge. Each chorus line
ends on a D minor chord borrowed from A minor. The song uses 28 patterns
in 57 positions. Both verses and all three choruses share their patterns.

| File | How to use it |
| --- | --- |
| [TIDELINE.ANT](TIDELINE.ANT) | Put on D1. Run TRACKER.XEX, press **Ctrl+L**, type **TIDELINE**, press **Return**, then **Space**. |
| [Tideline.mp3](Tideline.mp3) | The whole song recorded from Atari800 stereo output. |

## Sections

| Positions | Section | Chords, one per bar |
| --- | --- | --- |
| 001–004 | Intro: plucked chords, bass from 003 | Dmaj7, C#m7, F#m7, Bm7 and E |
| 005–012 | Verse: lead on L3, repeats on R3 three rows later | Intro chords twice |
| 013–020 | Chorus: second line on R3 | A, C#m7, D, Dm6 twice |
| 021–036 | Verse and chorus again | |
| 037–044 | Bridge: long notes, snare build in 043–044 | F#m7, Dmaj7, Bm7, two bars each, then Esus, E |
| 045–052 | Chorus | |
| 053–057 | Intro patterns as the ending, then a held A chord | |

## Voices and instruments

| Voice | Instrument | Part |
| --- | --- | --- |
| L1 and R1 | 0, 1 | Bass in the centre. Instrument 1 starts with a downward pitch sweep and serves as the kick. |
| L2 | 3, 4, 6 | Snare, closed hat and open hat |
| R2 | 9, B, C, D, F | Chords. Each instrument loops four pitch steps: major, major seventh, minor seventh, suspended seventh and minor sixth. |
| L3 | 2, 5 | Lead, and the intro plucks shared with R3 |
| R3 | 2, 5, 7 | Delayed repeats in the verse and bridge, a harmony line in the chorus |

Instrument 7 is the lead without its attack. A tie on the first row of
a pattern is silent, so a repeat on R3 that is held across a bar line
restarts there with instrument 7.

## Source and checks

Claude, an AI model made by Anthropic, wrote this song for Atari Neo
Tracker in December 2026. The score is the `tideline()` function in
[example_songs.py](../../tools/tracker/example_songs.py), which writes
this file. `make check-songs` regenerates the file, loads it in Atari800
and compares 26,234 stereo updates with the offline compiler on the 800XL,
130XE and 1088XE models. The song has not been played on real hardware.
Music and recordings have [separate terms](../../LICENSING.md).

[Lowlight](../lowlight/) · [Longwave](../longwave/) · [Back to Atari Neo Tracker](../../README.md)
