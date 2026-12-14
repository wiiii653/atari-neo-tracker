# Atari Neo Tracker project format (.ANT)

**Binary layout V037 · Native editor V042 · PAL stereo POKEY**

An ANT file stores one editable song, its pattern bank and 16 instruments.
It contains everything needed to reconstruct the score. It has no executable
player, samples, title, filename, editor state, checksum or load address.
The browser editor uses a separate JSON format.

V040 introduced the `.ANT` extension while preserving the V037 bytes.
Identify a project by signature, capacity and exact length. A V037 project
named `.V35` can be renamed directly. For earlier layouts, see [Legacy input](#legacy-input).

## Byte map

All offsets and indices start at zero. Numbers are decimal unless prefixed
by `0x`. Each numeric field is an unsigned byte, so byte order is immaterial.
Ranges include both endpoints. There is no padding or terminator.

| Offset | Bytes | Contents | Valid values |
| ---: | ---: | --- | --- |
| 0 | 4 | ASCII signature `V037` | `56 30 33 37` in hex |
| 4 | 1 | Fixed ticks per row | 12–75, required even in BPM mode |
| 5 | 1 | Active order length in patterns | 1–192 |
| 6 | 3,072 | Patterns 0–15 | 16 × 192 bytes |
| 3,078 | 192 | Order table | Every entry must be below capacity |
| 3,270 | 16 | Wave index per instrument | 0–7 |
| 3,286 | 16 | Fade mode per instrument | 0 off, 1 slow, 2 fast |
| 3,302 | 16 | Rate exponent per instrument | 0–3 |
| 3,318 | 16 | End mode per instrument | 0 hold, 1 loop |
| 3,334 | 256 | Envelope records | 16 × 16 bytes |
| 3,590 | 1 | BPM | 0 for fixed ticks or 40–250 |
| 3,591 | 1 | Swing in ticks | 0–6 |
| 3,592 | 1 | Pattern capacity | 32 (`0x20`) or 160 (`0xA0`) |
| 3,593 | 3,072 | Patterns 16–31 | 16 × 192 bytes |
| 6,665 | 12,288 | Patterns 32–95 | Only for capacity 160 |
| 18,953 | 12,288 | Patterns 96–159 | Only for capacity 160 |

**Exact sizes** are 6,665 bytes for 32 patterns (64 KiB XL or larger)
and 31,241 bytes for 160 patterns (130XE or compatible expansion).
Readers should reject truncated files, trailing bytes, unknown signatures
and out-of-range values. Validate unused patterns, instruments and all
192 order entries too. Preserve inactive data when rewriting a project.

## Patterns and order

Play the first `length` order entries in sequence. Each entry selects
one pattern and may repeat. Each pattern contains 16 rows of 12 bytes.
Each row holds six two-byte cells, ordered **L1, L2, L3, R1, R2, R3**.

```text
base(p) = 6 + 192*p                    for p < 16
        = 3593 + 192*(p - 16)          otherwise
cell(p, row, ch) = base(p) + 12*row + 2*ch
```

| First byte | Meaning | Second byte |
| --- | --- | --- |
| 0 | Cut the voice immediately | Ignored, write 0 |
| 1 | Tie the previous note without resetting its age. Row 0 is silent. | Ignored, write 0 |
| 24–95 | Trigger a note using MIDI numbering, C1 through B6 | High nibble instrument 0–15, low nibble volume 1–15 |

All other note values are invalid. In hex, `45 2A` starts A4 (69) on
instrument 2 at volume 10. A following `01 00` sustains the note and
`00 00` stops it. A new trigger starts at age zero, even on the same pitch.

## Instruments

For instrument `i`, add `i` to each of the four parameter array offsets.
The wave value indexes the following POKEY AUDC high bits.

| Wave index | 0 | 1 | 2 | 3 | 4 | 5 | 6 | 7 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| AUDC in hex | A0 | 80 | C0 | 20 | 40 | 60 | E0 | 00 |

The envelope at `3334 + 16*i` contains eight volume levels (0–15),
then eight pitch values (0–24). Pitch 12 means no transposition.
For note age `a` in ticks, starting at zero, evaluate each tick as follows.

```text
index = floor(a / 2^rate)
step = index mod 8 if looping, otherwise min(index, 7)
pitch = clamp(note + pitches[step] - 12, 24, 95)
fade = 0                                 for off
     = floor(a / 2)                      for slow
     = floor(a / 2) + floor(a / 4)       for fast
volume = max(0, cellVolume + levels[step] - 15 - fade)
AUDC = waveBits OR volume
```

Fade continues across envelope loops. Cut voices set AUDC to zero.

## Timing and playback

The PAL player uses four updates per frame and four rows per beat.
Let `r` be the absolute row number from the start of playback. The
boundary gives the first tick of row `r`. Subtract adjacent boundaries
to get the row duration. Rounding is to the nearest integer, halves up.

```text
clock = 1773447
ticksPerSecond = 4 * clock / 35568
D = ticks * 65536                         if BPM = 0
  = round(ticksPerSecond * 15 * 65536 / BPM) otherwise
boundary(r) = floor((32768 + r*D) / 65536) + (r mod 2)*swing
```

Swing delays odd rows without changing the length of a pair. Carry
fractional time across pattern boundaries. One pass takes
`boundary(16 * length)` ticks.

Both POKEYs use AUDCTL `0x50`. L1 and R1 use joined channels 1+2,
with the low divider byte in AUDF1, high byte in AUDF2 and control
in AUDC2. The remaining voices use channels 3 and 4 on each chip.
Compute frequency in Hz as `440 * 2^((pitch - 69) / 12)`. For wave
index 1 on an 8-bit voice only, multiply this frequency by three.

```text
joined divider = clamp(round(clock / (2 * frequency) - 7), 0, 65535)
8-bit divider  = clamp(round(clock / (56 * frequency) - 1), 0, 255)
```

The standalone XEX exporter has duration and packing limits. These
limits do not affect the validity of an ANT project.

## Minimal writer

This Python 3 example writes one pattern with an A4 on L1 for two rows.
The other voices stay silent. A complete pass lasts 400 ticks.

```python
from pathlib import Path

song = bytearray(6665)
song[:4] = b'V037'
song[4:6] = bytes([25, 1])
song[3592] = 32
for i in range(16):
    start = 3334 + 16*i
    song[start:start+16] = bytes([15]*8 + [12]*8)
song[6:8] = bytes([69, 0x2A])
song[18:20] = bytes([1, 0])
Path('TONE.ANT').write_bytes(song)
```

To test it, put `TONE.ANT` on D1, press **Ctrl+L**, type **TONE**,
press **Return**, then **Space**. The first 50 ticks use AUDC2
`0xAA` on the left chip. Tick 50 cuts the note.

### Reference projects

The [editable examples](https://github.com/wiiii653/atari-neo-tracker/tree/main/examples/the-less-i-know-the-better)
cover both capacities. SHA-256 values apply to the unpacked files.

| File | Bytes | SHA-256 |
| --- | ---: | --- |
| `TRACKER1.ANT` | 6,665 | `63d7461f1a206f943b21cbc345a0e116747e8f969ead1da60fd08e2462db6e3e` |
| `LESSIKNO.ANT`, `TRACKER.ANT` | 31,241 | `fe349e3cfa6910cf18126ea7659aa9b462be02ce2889252df3d53fd8d89ccc52` |

The [Orbit lesson](https://github.com/wiiii653/atari-neo-tracker/tree/main/examples/orbit)
adds a 6,665-byte example with three patterns in the order 00, 01, 00, 02.
Its SHA-256 is `61da86f9b281a87964ac6029643af5d5c4d2d8067b1153525cb3c0343050a1aa`.

V042 stores capacity in editor history so undo and redo can restore the
previous file size. The temporary .TMP and backup .BAK names used during
replacement add no fields to V037. An interrupted write can leave a
partial .TMP. Validate any recovered copy before use.

V042 clones use an ordinary pattern and order entry. Selections, clipboard
contents, rehearsal points and undo records exist only in the editor.

## Legacy input

V042 saves V037 only. The native loader and browser exporter also read
the following older signatures. Both use the same fixed tick field
and cell ordering. They have no BPM, swing or capacity bytes.

| Signature | Exact bytes | Data after the six-byte header |
| --- | ---: | --- |
| `V035` | 1,542 | Eight patterns. Length 1–8, implicit order 0–7, no ties, instruments 0–2 only. |
| `V036` | 3,446 | Sixteen patterns, 48 order bytes at 3078, then the same 320 instrument bytes starting at 3126. Length 1–48, pattern IDs 0–15. |

V035 uses waves 0, 0, 1 and fades 0, 1, 2 respectively. All three
instruments use hold mode, level 15 and pitch 12 throughout. The Atari
loader supplies rate exponent 2 and the browser compiler uses 0. Both
produce the same constant envelopes.

The Atari editor uses `D1:` and an uppercase basename matching
`[A-Z][A-Z0-9]{0,7}`. It appends `.ANT` when saving. On load it tries
`.V35` only if the `.ANT` file is missing. **Tab** selects the legacy
extension explicitly. These naming rules belong to the editor. No path
or extension is stored inside the binary file.

See the [6502 loader](https://github.com/wiiii653/atari-neo-tracker/blob/main/tools/tracker/projects.inc)
and [JavaScript reader and compiler](https://github.com/wiiii653/atari-neo-tracker/blob/main/tools/tracker/music.js)
for the reference implementations.
