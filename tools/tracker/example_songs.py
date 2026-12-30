"""Tideline, Lowlight and Longwave: three original example songs written as code.

Each function below holds one score: its chords, bass line, melody and
drum patterns. Run this file to write examples/<song>/<SONG>.ANT.

Voices: L1+R1 carry the bass in the centre, L2 the percussion, R2 the chords
or the ostinato, L3 the lead and R3 its echo or a harmony line.
"""
import math
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
L1, L2, L3, R1, R2, R3 = range(6)
CLOCK = 1773447
RATE = 4 * CLOCK / 35568
NAMES = ['C', 'C#', 'D', 'D#', 'E', 'F', 'F#', 'G', 'G#', 'A', 'A#', 'B']
STEP = {'C': 0, 'D': 2, 'E': 4, 'F': 5, 'G': 7, 'A': 9, 'B': 11}

(BASS, KBASS, LEAD, SNARE, HAT, PLUCK, OHAT, LEADC, BASSC,
 MAJ, MIN, MAJ7, MIN7, SUS, OST, MIN6) = range(16)
CONTINUE = {BASS: BASSC, KBASS: BASSC, LEAD: LEADC}
INTERVALS = {MAJ: [0, 4, 7], MIN: [0, 3, 7], MAJ7: [0, 4, 7, 11],
             MIN7: [0, 3, 7, 10], SUS: [0, 5, 7, 10], MIN6: [0, 3, 7, 9]}
KINDS = {'': MAJ, 'm': MIN, 'maj7': MAJ7, 'm7': MIN7, 'sus': SUS, 'm6': MIN6}
DRUMS = {'S': (71, SNARE, 11), 's': (71, SNARE, 7), 'h': (93, HAT, 6),
         'H': (93, HAT, 9), 'o': (93, OHAT, 7), 'O': (93, OHAT, 10)}


def pitch_class(name):
    return (STEP[name[0]] + name.count('#') - name[1:].count('b')) % 12


def midi(name):
    octave = int(name.lstrip('ABCDEFG#b'))
    return 12 * (octave + 1) + STEP[name[0]] + name.count('#') - name[1:].count('b')


def chord_root(pc):
    """Place a chord root between F#3 and F4, where the 8-bit voices tune well."""
    return 54 + (pc - 6) % 12


def instruments():
    wave = [0] * 16; fade = [0] * 16; rate = [2] * 16; loop = [0] * 16
    shape = [[15] * 8 + [12] * 8 for _ in range(16)]
    shape[BASS][:8] = [12, 14, 15, 15, 14, 14, 13, 13]
    # Bass note that starts with a fast downward sweep, so it doubles as the kick.
    rate[KBASS] = 1
    shape[KBASS] = [15, 15, 15, 14, 14, 13, 13, 13, 24, 20, 17, 14, 12, 12, 12, 12]
    rate[LEAD] = 1; shape[LEAD][:8] = [11, 14, 15, 15, 14, 14, 14, 13]
    wave[SNARE] = 1; rate[SNARE] = 1
    shape[SNARE] = [15, 13, 11, 9, 7, 5, 3, 0, 18, 12, 12, 12, 12, 12, 12, 12]
    wave[HAT] = 1; rate[HAT] = 0; shape[HAT][:8] = [15, 11, 7, 3, 0, 0, 0, 0]
    rate[PLUCK] = 3; shape[PLUCK][:8] = [15, 14, 13, 12, 11, 10, 9, 8]
    wave[OHAT] = 1; shape[OHAT][:8] = [15, 13, 11, 9, 8, 7, 5, 0]
    shape[LEADC][:8] = [13] * 8
    shape[BASSC][:8] = [13] * 8
    for kind, steps in INTERVALS.items():           # one voice cycles through a chord
        loop[kind] = 1
        tones = steps if len(steps) == 4 else steps + [12]
        shape[kind][8:] = [12 + t for t in tones] * 2
    rate[OST] = 1; shape[OST][:8] = [15, 13, 11, 9, 8, 7, 6, 5]
    return wave, fade, rate, loop, shape


class Song:
    def __init__(self, title, bpm, swing=0):
        self.title, self.bpm, self.swing = title, bpm, swing
        self.rows = []
        self.harm = {}

    def need(self, rows):
        while len(self.rows) < rows:
            self.rows.append([None] * 6)

    def chords(self, bar, symbols):
        """Set the harmony of a bar: one chord, or several sharing it equally."""
        names = symbols.split()
        self.need(16 * bar + 16)
        for r in range(16):
            name = names[r * len(names) // 16].split('/')[0]
            root = name[:2] if name[1:2] in ('#', 'b') else name[:1]
            self.harm[16 * bar + r] = (pitch_class(root), KINDS[name[len(root):]])

    def put(self, voices, bar, phrase, ins, vol, accent=None):
        """Write 'E4:3 -:2 !D2:4' (note:rows, - rests, ! uses the accent sound)."""
        row = 16 * bar
        items = []
        for token in phrase.split():
            token, _, level = token.partition('@')
            name, _, length = token.partition(':')
            items.append((name.lstrip('!'), int(length or 1), name[0] == '!', level))
        total = sum(length for _, length, _, _ in items)
        assert total % 16 == 0, (phrase, total)
        self.need(row + total)
        for name, length, hit, level in items:
            sound, loud = accent if hit else (ins, vol)
            for k in range(length):
                cell = None if name == '-' else 'tie' if k else (midi(name), sound, int(level or loud))
                for voice in voices:
                    self.rows[row + k][voice] = cell
            row += length
        return total // 16

    def bass(self, bar, phrase):
        return self.put((L1, R1), bar, phrase, BASS, 11, accent=(KBASS, 12))

    def drums(self, bar, pattern, ramp=None):
        assert len(pattern) == 16, pattern
        for r, ch in enumerate(pattern):
            if ch == '-':
                cell = 'tie'
            elif ch == '.':
                cell = None
            else:
                note, ins, vol = DRUMS[ch]
                if ramp and ins == SNARE:
                    vol = round(ramp[0] + (ramp[1] - ramp[0]) * r / 15)
                cell = (note, ins, vol)
            self.rows[16 * bar + r][L2] = cell

    def comp(self, voice, bar, rhythm, vol):
        """Chord voice: x starts the chord, - holds it, . is silence."""
        assert len(rhythm) == 16, rhythm
        for r, ch in enumerate(rhythm):
            row = 16 * bar + r
            pc, kind = self.harm[row]
            changed = r and self.harm[row] != self.harm[row - 1]
            if ch == 'x' or (ch == '-' and changed):
                cell = (chord_root(pc), kind, vol)
            else:
                cell = 'tie' if ch == '-' else None
            self.rows[row][voice] = cell

    def arp(self, bar, vol, pattern=(0, 2, 1, 3, 2, 3, 1, 2)):
        """Plucked eighth notes through the chord, alternating left and right."""
        for k in range(8):
            row = 16 * bar + 2 * k
            pc, kind = self.harm[row]
            steps = INTERVALS[kind]
            tones = steps if len(steps) == 4 else steps + [12]
            voice = (L3, R3)[k % 2]
            self.rows[row][voice] = (chord_root(pc) + tones[pattern[k]], PLUCK, vol + (k % 4 == 0))
            self.rows[row + 1][voice] = 'tie'

    def echo(self, src, dst, bar, bars, delay=3, drop=5):
        start, end = 16 * bar, 16 * (bar + bars)
        lead = repeat = None
        for row in range(start, end):
            cell = self.rows[row][src]
            lead = lead if cell == 'tie' else cell and cell[0]
            cell = self.rows[row - delay][src] if row >= start + delay else None
            if isinstance(cell, tuple):
                cell = (cell[0], cell[1], max(1, cell[2] - drop))
            repeat = repeat if cell == 'tie' else cell and cell[0]
            if lead and repeat and (lead - repeat) % 12 in (1, 11):
                cell = repeat = None        # a repeat a semitone from the lead would grate
            self.rows[row][dst] = cell

    def harmony(self, src, dst, bar, bars, drop=3):
        """Second line under the lead, on the nearest chord tone a third to a fifth below."""
        for row in range(16 * bar, 16 * (bar + bars)):
            cell = self.rows[row][src]
            if isinstance(cell, tuple):
                note, ins, vol = cell
                pc, kind = self.harm[row]
                tones = {(pc + step) % 12 for step in INTERVALS[kind]}
                below = next((d for d in (3, 4, 5, 8, 9, 7) if (note - d) % 12 in tones), 12)
                cell = (max(48, note - below), ins, max(1, vol - drop))
            self.rows[row][dst] = cell

    # ---- output ---------------------------------------------------------
    def finish(self):
        rows = self.rows
        assert len(rows) % 16 == 0
        held = [None] * 6
        for i, row in enumerate(rows):
            for c, cell in enumerate(row):
                if cell == 'tie':
                    if held[c] is None:
                        row[c] = None
                    elif i % 16 == 0:
                        # The player cuts a tie on the first row of a pattern,
                        # so restart the held note there without its attack.
                        note, ins, vol = held[c]
                        row[c] = (note, CONTINUE.get(ins, ins), vol)
                else:
                    held[c] = cell
        bars = [tuple(tuple(row) for row in rows[i:i + 16]) for i in range(0, len(rows), 16)]
        patterns, order = [], []
        for bar in bars:
            if bar not in patterns:
                patterns.append(bar)
            order.append(patterns.index(bar))
        return patterns, order

    def encode(self):
        patterns, order = self.finish()
        assert len(order) <= 192 and len(patterns) <= 160, (len(order), len(patterns))
        capacity = 32 if len(patterns) <= 32 else 160
        data = bytearray(6665 if capacity == 32 else 31241)
        data[:4] = b'V037'
        data[4] = min(75, max(12, round(RATE * 15 / self.bpm)))
        data[5] = len(order)
        data[3078:3078 + len(order)] = bytes(order)
        wave, fade, rate, loop, shape = instruments()
        data[3270:3590] = bytes(wave + fade + rate + loop + sum(shape, []))
        data[3590:3593] = bytes([self.bpm, self.swing, capacity])
        for p, pattern in enumerate(patterns):
            base = 6 + 192 * p if p < 16 else 3593 + 192 * (p - 16)
            for r, row in enumerate(pattern):
                for c, cell in enumerate(row):
                    at = base + 12 * r + 2 * c
                    if cell == 'tie':
                        data[at] = 1
                    elif cell is not None:
                        note, ins, vol = cell
                        assert 24 <= note <= 95 and 1 <= vol <= 15 and 0 <= ins < 16, cell
                        data[at:at + 2] = bytes([note, ins * 16 + vol])
        return bytes(data), patterns, order

    def tuning(self):
        """Worst tuning error of the notes given to the 8-bit voices, in cents."""
        shape = instruments()[4]
        worst = {}
        for row in self.rows:
            for c, cell in enumerate(row):
                if not isinstance(cell, tuple) or c % 3 == 0 or cell[1] in (SNARE, HAT, OHAT):
                    continue
                for offset in set(shape[cell[1]][8:]):
                    note = cell[0] + offset - 12
                    f = 440 * 2 ** ((note - 69) / 12)
                    d = max(0, min(255, round(CLOCK / (56 * f) - 1)))
                    cents = 1200 * math.log2(CLOCK / (56 * (d + 1)) / f)
                    worst[note] = cents
        return sorted(worst.items(), key=lambda item: -abs(item[1]))


# =========================================================================
def tideline():
    """Tideline: A major, 104 BPM. Verse, chorus with a borrowed minor chord, bridge."""
    s = Song('Tideline', 104)
    VERSE = ['Dmaj7', 'C#m7', 'F#m7', 'Bm7 E']
    CHORUS = ['A', 'C#m7', 'D', 'Dm6']
    BRIDGE = ['F#m7', 'F#m7', 'Dmaj7', 'Dmaj7', 'Bm7', 'Bm7', 'Esus', 'E']

    def intro(b):
        for i in range(4):
            s.chords(b + i, VERSE[i])
            s.comp(R2, b + i, 'x-------x-------', 5 + (i > 1))
            s.arp(b + i, 7)
        s.bass(b + 2, '!F#2:6 F#2:2 -:4 A2:2 C#3:2 !B1:6 B1:2 !E2:4 E2:2 G#2:1 B2:1')
        s.drums(b + 2, '..h...h...h...h.')
        s.drums(b + 3, '..h...h...h.s.sS')
        return b + 4

    def verse(b):
        for i in range(8):
            s.chords(b + i, VERSE[i % 4])
            s.comp(R2, b + i, 'x-------x-------', 6)
            s.drums(b + i, 'h.h.S.hhh.h.S.h.' if i < 7 else 'h.h.S.hhh.S.SsSS')
        s.bass(b, '!D2:3 D2:1 -:2 !D2:2 !A2:2 F#2:2 A2:2 D3:2 '
                  '!C#2:3 C#2:1 -:2 !C#2:2 !G#2:2 E2:2 G#2:2 B2:2 '
                  '!F#2:3 F#2:1 -:2 !F#2:2 !C#3:2 A2:2 C#3:2 E3:2 '
                  '!B1:3 B1:1 -:2 !B1:2 !E2:2 E2:2 G#2:2 B2:1 C#3:1 '
                  '!D2:3 D2:1 -:2 !D2:2 !A2:2 F#2:2 A2:2 D3:2 '
                  '!C#2:3 C#2:1 -:2 !C#2:2 !G#2:2 E2:2 G#2:2 B2:2 '
                  '!F#2:3 F#2:1 -:2 !F#2:2 !C#3:2 A2:2 C#3:2 E3:2 '
                  '!B1:3 B1:1 -:2 !B1:2 !E2:2 E2:2 !E2:1 E2:1 F#2:1 G#2:1')
        s.put((L3,), b, '-:2 F#4:2 A4:2 C#5:4 B4:2 A4:4 '
                        'G#4:6 -:2 E4:2 G#4:2 B4:4 '
                        'A4:6 -:2 F#4:2 A4:2 C#5:2 E5:2 '
                        'D5:4 C#5:2 B4:2 G#4:6 -:2 '
                        '-:2 F#4:2 A4:2 C#5:4 D5:2 E5:4 '
                        'E5:4 C#5:2 B4:2 G#4:6 -:2 '
                        'A4:3 B4:3 C#5:2 A4:6 -:2 '
                        'B4:3 D5:3 F#5:2 E5:6 -:2', LEAD, 11)
        s.echo(L3, R3, b, 8)
        return b + 8

    def chorus(b):
        for i in range(8):
            s.chords(b + i, CHORUS[i % 4])
            s.comp(R2, b + i, 'x-.x-.x-x-.x-.x-', 7)
            s.drums(b + i, 'h.o-S.o-h.o-S.o-' if i < 7 else 'h.o-S.o-h.o-SsSS')
        s.bass(b, 2 * ('!A1:2 A2:2 !A1:2 A2:2 !A1:2 A2:2 !A1:2 E2:1 G#2:1 '
                       '!C#2:2 C#3:2 !C#2:2 C#3:2 !C#2:2 C#3:2 !C#2:2 B2:2 '
                       '!D2:2 D3:2 !D2:2 D3:2 !D2:2 D3:2 !D2:2 A2:2 '
                       '!D2:2 D3:2 !D2:2 F2:2 !D2:2 A2:2 !F2:2 E2:2 '))
        s.put((L3,), b, 'C#5:3 E5:3 C#5:2 B4:3 A4:3 B4:2 '
                        'G#4:6 B4:2 E5:6 -:2 '
                        'F#5:3 E5:3 D5:2 A4:3 D5:3 E5:2 '
                        'D5:8 A4:4 F4:4 '
                        'C#5:3 E5:3 C#5:2 B4:3 A4:3 B4:2 '
                        'G#4:6 B4:2 E5:4 G#5:4 '
                        'A5:3 F#5:3 E5:2 D5:3 E5:3 F#5:2 '
                        'D5:6 F4:2 A4:6 -:2', LEAD, 11)
        s.harmony(L3, R3, b, 8)
        return b + 8

    def bridge(b):
        fills = ['..h...h...h...h.'] * 4 + ['h.h.h.h.h.h.h.h.'] * 2 + ['S...S...S...S.S.', 'S.S.S.S.SsSsSSSS']
        for i in range(8):
            s.chords(b + i, BRIDGE[i])
            s.comp(R2, b + i, 'x---------------', 6)
            s.drums(b + i, fills[i], ramp=(6, 9) if i == 6 else (8, 12))
        s.bass(b, '!F#2:8 -:4 C#2:2 E2:2 !F#2:8 -:4 A2:2 F#2:2 '
                  '!D2:8 -:4 A2:2 F#2:2 !D2:8 -:4 D2:2 C#2:2 '
                  '!B1:8 -:4 F#2:2 A2:2 !B1:8 -:2 B1:2 C#2:2 D2:2 '
                  '!E2:4 !E2:4 !E2:4 !E2:4 !E2:2 E2:2 !E2:2 E2:2 !E2:2 E2:2 !E2:1 E2:1 G#2:1 B2:1')
        s.put((L3,), b, 'C#5:8 A4:4 B4:4 C#5:6 E5:2 C#5:8 '
                        'A4:8 F#4:4 A4:4 C#5:6 D5:2 C#5:8 '
                        'D5:8 B4:4 D5:4 F#5:6 E5:2 D5:8 '
                        'E5:8 A4:4 B4:4 E5:4 F#5:4 G#5:8', LEAD, 11)
        s.echo(L3, R3, b, 8)
        return b + 8

    def final(b):
        s.chords(b, 'A')
        s.comp(R2, b, 'x-----------....', 7)
        s.bass(b, '!A1:12 -:4')
        s.put((L3,), b, 'A4:12 -:4', LEAD, 9)
        s.put((R3,), b, 'C#5:12 -:4', LEAD, 8)
        s.drums(b, 'O-..............')
        return b + 1

    b = 0
    for part in (intro, verse, chorus, verse, chorus, bridge, chorus, intro, final):
        b = part(b)
    return s


# =========================================================================
def lowlight():
    """Lowlight: E major, 76 BPM with swing. A slow song over a descending bass line."""
    s = Song('Lowlight', 76, swing=5)
    VERSE = ['E', 'Emaj7/D#', 'C#m7', 'C#m7/B', 'Amaj7', 'G#m7', 'F#m7', 'Bsus B']
    CHORUS = ['Amaj7', 'E/G#', 'F#m7', 'D B']
    WALK = ('!E2:6 E2:2 -:2 !E2:2 B2:2 E3:2 '
            '!D#2:6 D#2:2 -:2 !D#2:2 B2:2 D#3:2 '
            '!C#2:6 C#2:2 -:2 !C#2:2 G#2:2 C#3:2 '
            '!B1:6 B1:2 -:2 !B1:2 G#2:2 B2:2 '
            '!A1:6 A1:2 -:2 !A1:2 E2:2 A2:2 '
            '!G#1:6 G#1:2 -:2 !G#1:2 D#2:2 G#2:2 '
            '!F#1:6 F#1:2 -:2 !F#1:2 C#2:2 F#2:2 '
            '!B1:6 B1:2 -:2 !B1:2 F#2:1 A2:1 B2:1 D#3:1')

    def intro(b):
        for i in range(4):
            s.chords(b + i, VERSE[i])
            s.comp(R2, b + i, 'x-------x-------', 5 + (i > 1))
            s.arp(b + i, 7)
        s.bass(b + 2, '!C#2:8 -:4 G#2:2 C#3:2 !B1:8 -:2 B1:2 C#2:2 D#2:2')
        s.drums(b + 3, '..........h.h.sS')
        return b + 4

    def verse(b):
        for i in range(8):
            s.chords(b + i, VERSE[i])
            s.comp(R2, b + i, 'x-------x-------', 6)
            s.drums(b + i, 'h.h.h.hhS.h.h.h.' if i < 7 else 'h.h.h.hhS.h.S.sS')
        s.bass(b, WALK)
        s.put((L3,), b, '-:4 G#4:2 B4:2 E5:6 D#5:2 '
                        'D#5:6 B4:2 G#4:6 -:2 '
                        '-:4 E4:2 G#4:2 C#5:6 B4:2 '
                        'B4:6 G#4:2 E4:6 -:2 '
                        '-:4 A4:2 C#5:2 E5:4 F#5:2 G#5:2 '
                        'F#5:4 D#5:4 B4:6 -:2 '
                        'A4:3 C#5:3 E5:2 C#5:4 A4:4 '
                        'E5:8 D#5:6 -:2', LEAD, 11)
        s.echo(L3, R3, b, 8)
        return b + 8

    def chorus(b):
        beats = ['h.h.h.hhS.h.h.o-'] * 3 + ['h.h.h.hhS.h.S.o-'] + ['h.h.h.hhS.h.h.o-'] * 3 + ['h.h.h.hhS.sSS.sS']
        for i in range(8):
            s.chords(b + i, CHORUS[i % 4])
            s.comp(R2, b + i, 'x--x--x-x--x--x-', 7)
            s.drums(b + i, beats[i])
        s.bass(b, 2 * ('!A1:3 A1:3 A2:2 -:2 !A1:2 C#2:2 E2:2 '
                       '!G#1:3 G#1:3 G#2:2 -:2 !G#1:2 B1:2 E2:2 '
                       '!F#1:3 F#1:3 F#2:2 -:2 !F#1:2 A1:2 C#2:2 '
                       '!D2:3 D2:3 A2:2 !B1:2 B1:2 F#2:2 B2:2 '))
        s.put((L3,), b, 'C#5:4 E5:4 G#5:6 F#5:2 '
                        'E5:8 B4:4 G#4:4 '
                        'A4:4 C#5:4 E5:6 C#5:2 '
                        'D5:6 F#5:2 D#5:6 -:2 '
                        'C#5:4 E5:4 G#5:6 A5:2 '
                        'B5:8 G#5:4 E5:4 '
                        'A5:4 F#5:4 E5:4 C#5:4 '
                        'D5:8 D#5:6 -:2', LEAD, 11)
        s.harmony(L3, R3, b, 8)
        return b + 8

    def solo(b):
        for i in range(8):
            s.chords(b + i, VERSE[i])
            s.comp(R2, b + i, 'x-------x-------', 6)
            s.drums(b + i, 'h.hhh.hhS.h.h.hh' if i < 7 else 'h.hhh.hhS.sSS.SS')
        s.bass(b, WALK)
        s.put((L3,), b, 'B4:2 E5:2 G#5:2 B5:2 G#5:2 E5:2 F#5:2 G#5:2 '
                        'B5:4 G#5:2 F#5:2 D#5:4 E5:2 F#5:2 '
                        'G#5:2 E5:2 C#5:2 E5:2 G#5:4 B5:4 '
                        'A5:2 G#5:2 E5:2 C#5:2 B4:6 -:2 '
                        'C#5:2 E5:2 A5:2 G#5:2 E5:2 C#5:2 E5:2 G#5:2 '
                        'F#5:4 D#5:2 B4:2 D#5:4 F#5:2 G#5:2 '
                        'A5:6 G#5:2 F#5:2 E5:2 C#5:2 A4:2 '
                        'B4:2 E5:2 F#5:2 A5:2 B5:6 -:2', LEAD, 11)
        s.echo(L3, R3, b, 8)
        return b + 8

    def final(b):
        s.chords(b, 'E')
        s.comp(R2, b, 'x-----------....', 7)
        s.bass(b, '!E2:12 -:4')
        s.put((L3,), b, 'B4:12 -:4', LEAD, 9)
        s.put((R3,), b, 'G#4:12 -:4', LEAD, 8)
        s.drums(b, 'O-..............')
        return b + 1

    b = 0
    for part in (intro, verse, chorus, verse, solo, chorus, intro, final):
        b = part(b)
    return s


# =========================================================================
def longwave():
    """Longwave: C# minor, 122 BPM. A sixteenth-note ostinato that the song builds on."""
    s = Song('Longwave', 122)
    LOOP = ['C#m7', 'C#m7', 'Amaj7', 'Amaj7', 'F#m7', 'F#m7', 'G#m7', 'B']
    LIFT = ['Amaj7', 'B', 'C#m7', 'E/G#']
    # Chord shapes chosen so that only one or two notes move between chords.
    SHAPES = {(1, MIN7): [61, 64, 68, 71], (9, MAJ7): [61, 64, 68, 69], (6, MIN7): [61, 64, 66, 69],
              (8, MIN7): [59, 63, 66, 68], (11, MAJ): [59, 63, 66, 71], (4, MAJ): [59, 64, 68, 71]}
    RISE = (0, 2, 1, 2, 3, 2, 1, 2, 0, 2, 1, 2, 3, 2, 1, 3)
    FALL = (3, 2, 1, 2, 0, 2, 1, 2, 3, 2, 1, 2, 0, 2, 1, 2)
    BEAT = 'h.ohS.ohh.ohS.oh'
    DRIVE = ['!C#2:2 C#3:2 !C#2:2 C#3:2 !C#2:2 C#3:2 !C#2:2 B2:2',
             '!C#2:2 C#3:2 !C#2:2 C#3:2 !C#2:2 C#3:2 !C#2:2 G#2:1 B2:1',
             '!A1:2 A2:2 !A1:2 A2:2 !A1:2 A2:2 !A1:2 G#2:2',
             '!A1:2 A2:2 !A1:2 A2:2 !A1:2 A2:2 !A1:2 E2:1 G#2:1',
             '!F#1:2 F#2:2 !F#1:2 F#2:2 !F#1:2 F#2:2 !F#1:2 E2:2',
             '!F#1:2 F#2:2 !F#1:2 F#2:2 !F#1:2 F#2:2 !F#1:2 F#2:1 G2:1',
             '!G#1:2 G#2:2 !G#1:2 G#2:2 !G#1:2 G#2:2 !G#1:2 D#2:2',
             '!B1:2 B2:2 !B1:2 B2:2 !B1:2 B2:2 !B1:2 C2:2']
    THEME = ('C#5:6 E5:2 D#5:4 C#5:4 G#4:8 -:4 G#4:2 B4:2 '
             'C#5:6 E5:2 D#5:4 C#5:4 E5:8 -:4 C#5:2 E5:2 '
             'F#5:6 E5:2 C#5:4 A4:4 C#5:8 -:4 A4:2 C#5:2 '
             'D#5:6 F#5:2 D#5:4 B4:4 D#5:4 F#5:4 B5:6 -:2')
    ANSWER = ('C#5:6 E5:2 G#5:4 E5:4 G#5:8 -:4 E5:2 G#5:2 '
              'A5:6 G#5:2 E5:4 C#5:4 E5:8 -:4 C#5:2 E5:2 '
              'F#5:6 A5:2 G#5:4 F#5:4 E5:8 -:4 C#5:2 E5:2 '
              'D#5:6 F#5:2 G#5:4 B5:4 B5:4 A5:4 G#5:6 -:2')

    def ostinato(bar, loud, soft, pattern=RISE):
        for r in range(16):
            row = 16 * bar + r
            vol = loud if r in (0, 3, 6, 8, 11, 14) else soft
            s.rows[row][R2] = (SHAPES[s.harm[row]][pattern[r]], OST, vol) if vol > 0 else None

    def intro(b):
        for i in range(8):
            s.chords(b + i, LOOP[i])
            loud = [3, 4, 5, 6, 7, 7, 8, 8][i]
            ostinato(b + i, loud, max(1, loud - 3))
        s.bass(b + 4, '!F#1:14 -:2 !F#1:12 -:2 F#1:1 G1:1 !G#1:14 -:2 !B1:8 !B1:4 !B1:2 C2:2')
        for i in (4, 5, 6):
            s.drums(b + i, '..h...h...h...h.')
        s.drums(b + 7, '..h...h...h.sSSS', ramp=(7, 11))
        return b + 8

    def groove(b, bars=8):
        for i in range(bars):
            s.chords(b + i, LOOP[i])
            ostinato(b + i, 8, 5)
            s.bass(b + i, DRIVE[i])
            s.drums(b + i, BEAT if i < 7 else 'h.ohS.ohh.oSS.SS')
            s.comp(L3, b + i, 'x-------x-------', 5)
        return b + bars

    def theme(melody, second):
        def part(b):
            for i in range(8):
                s.chords(b + i, LOOP[i])
                ostinato(b + i, 7, 4)
                s.bass(b + i, DRIVE[i])
                s.drums(b + i, BEAT if i < 7 else 'h.ohS.ohh.oSS.SS')
            s.put((L3,), b, melody, LEAD, 11)
            if second == 'echo':
                s.echo(L3, R3, b, 8)
            else:
                s.harmony(L3, R3, b, 8)
            return b + 8
        return part

    def lift(b):
        for i in range(8):
            s.chords(b + i, LIFT[i % 4])
            ostinato(b + i, 8, 5, FALL)
            s.drums(b + i, 'hhohShohhhohShoh' if i < 7 else 'hhohShohhhoSS.SS')
        s.bass(b, '!A1:2 A2:2 !A1:2 A2:2 !A1:2 A2:2 !A1:2 A2:2 '
                  '!B1:2 B2:2 !B1:2 B2:2 !B1:2 B2:2 !B1:2 C2:2 '
                  '!C#2:2 C#3:2 !C#2:2 C#3:2 !C#2:2 C#3:2 !C#2:2 B2:2 '
                  '!G#1:2 G#2:2 !G#1:2 G#2:2 !G#1:2 G#2:2 !G#1:2 G#2:2 '
                  '!A1:2 A2:2 !A1:2 A2:2 !A1:2 A2:2 !A1:2 A2:2 '
                  '!B1:2 B2:2 !B1:2 B2:2 !B1:2 B2:2 !B1:2 C2:2 '
                  '!C#2:2 C#3:2 !C#2:2 C#3:2 !C#2:2 C#3:2 !C#2:2 B2:2 '
                  '!G#1:2 G#2:2 !G#1:2 G#2:2 !G#1:2 G#2:2 !G#1:2 B1:1 C2:1')
        s.put((L3,), b, '-:2 E5:2 G#5:2 E5:2 C#5:4 E5:4 '
                        '-:2 D#5:2 F#5:2 D#5:2 B4:4 F#5:4 '
                        '-:2 E5:2 G#5:2 B5:2 G#5:4 E5:4 '
                        'G#5:6 E5:2 B4:6 -:2 '
                        '-:2 E5:2 G#5:2 E5:2 C#5:4 A5:4 '
                        '-:2 F#5:2 A5:2 F#5:2 D#5:4 B5:4 '
                        '-:2 G#5:2 B5:2 G#5:2 E5:4 C#5:4 '
                        'B4:4 E5:4 G#5:6 -:2', LEAD, 11)
        s.harmony(L3, R3, b, 8)
        return b + 8

    def breakdown(b):
        for i in range(8):
            s.chords(b + i, LOOP[i])
            loud = [6, 6, 6, 6, 6, 7, 7, 8][i]
            ostinato(b + i, loud, loud - 3)
        for i in range(4):
            s.comp(L3, b + i, 'x---------------', 6)
        s.bass(b, '!C#2:12 -:4 !C#2:12 -:2 B1:2 !A1:12 -:4 !A1:12 -:2 G#1:2 '
                  '!F#1:8 !F#1:8 !F#1:4 !F#1:4 !F#1:4 !F#1:4 !G#1:4 !G#1:4 !G#1:4 !G#1:4 '
                  '!B1:2 !B1:2 !B1:2 !B1:2 !B1:2 !B1:2 !B1:1 !B1:1 !B1:1 !B1:1')
        s.put((L3,), b + 4, 'C#5:8 E5:8 F#5:8 A5:8 G#5:8 B5:8 B5:14 -:2', LEAD, 11)
        s.echo(L3, R3, b + 4, 4)
        s.drums(b + 4, '..h...h...h...h.')
        s.drums(b + 5, '..h...h...h...h.')
        s.drums(b + 6, 's...s...s...s.s.', ramp=(5, 8))
        s.drums(b + 7, 's.s.s.s.ssssSSSS', ramp=(6, 12))
        return b + 8

    def outro(b):
        groove(b, 4)
        for i in (4, 5):
            s.chords(b + i, LOOP[i])
            ostinato(b + i, 6, 3)
            s.bass(b + i, DRIVE[i])
            s.comp(L3, b + i, 'x-------x-------', 5)
        for i, loud in ((6, 5), (7, 3)):
            s.chords(b + i, LOOP[i])
            ostinato(b + i, loud, loud - 2)
        b += 8
        s.chords(b, 'C#m7')
        s.comp(L3, b, 'x-------------..', 6)
        s.bass(b, '!C#2:14 -:2')
        s.put((R2,), b, 'C#4:4 -:12', PLUCK, 8)
        s.put((R3,), b, 'G#4:14 -:2', LEAD, 8)
        return b + 1

    b = 0
    for part in (intro, groove, theme(THEME, 'echo'), theme(ANSWER, 'echo'), lift, breakdown,
                 theme(THEME, 'harmony'), theme(ANSWER, 'harmony'), lift, outro):
        b = part(b)
    return s


SONGS = {'TIDELINE': tideline, 'LOWLIGHT': lowlight, 'LONGWAVE': longwave}


def example(name):
    return ROOT / 'examples' / name.lower() / (name + '.ANT')


def show(pattern):
    for r, row in enumerate(pattern):
        print('  %X  ' % r + ' '.join(
            '--- --' if c is None else '=== --' if c == 'tie' else
            '%-2s%d %X%X' % (NAMES[c[0] % 12], c[0] // 12 - 1, c[1], c[2]) for c in row))


if __name__ == '__main__':
    for name, make in SONGS.items():
        song = make()
        data, patterns, order = song.encode()
        example(name).parent.mkdir(parents=True, exist_ok=True)
        example(name).write_bytes(data)
        seconds = len(order) * 16 * 15 / song.bpm
        off = [(NAMES[n % 12] + str(n // 12 - 1), round(c)) for n, c in song.tuning() if abs(c) > 10]
        print(f'{name}: {len(order)} bars, {len(patterns)} patterns, capacity {data[3592]}, '
              f'about {seconds:.0f} s, notes over 10 cents off: {off or "none"}')
        if name in sys.argv:                       # e.g. example_songs.py TIDELINE 6
            for p in range(min(len(patterns), int(sys.argv[-1]) if sys.argv[-1].isdigit() else 4)):
                print('pattern %02X' % p)
                show(patterns[p])
