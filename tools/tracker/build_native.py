"""Build the native PAL stereo tracker as a standalone XEX."""

import os
from pathlib import Path
import struct
import subprocess
from tempfile import TemporaryDirectory

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
ORIGIN = 0x8000
SCREENS = (0x3000, 0x3400, 0x3800, 0x3c00)
CLOCK = 1773447


def screen_codes(s):
    if len(s) > 40:
        raise ValueError(s)
    return bytes(ord(c) - 32 for c in s.ljust(40))


def screens():
    pattern = [
        '     L1    L2    L3    R1    R2    R3',
        *([''] * 16),
        'ZSXDCVGBHNJM, NOTES   O/K OCT   I INST',
        'U/F VOL  TAB LINK  R MUTE  BS CUT  - TIE',
        'A APPLY  ENTER PICK  </> PAT  CTRL+C/V',
        'SPACE SONG   P LOOP    CTRL+S/L DISK',
    ]
    song = [
        '  POS  PT      POS  PT      POS  PT',
        *([''] * 16),
        'UP/DOWN POS   LEFT/RIGHT PAT   L END',
        'A REPEAT   BS REMOVE   RETURN EDIT',
        'T/Y TEMPO   B BPM/TICKS   S SWING',
        '0-9 SLOT  CTRL+S/L DISK  CTRL+D DEMO',
    ]
    sound = [
        '  WAVE            POKEY DISTORTION',
        '  FADE            VOLUME DECAY',
        '  RATE            TICKS PER STEP',
        '  END             HOLD OR REPEAT',
        '',
        '  STEP  VOL  PITCH   LEVEL',
        *[f'    {i+1}' for i in range(8)],
        '',
        '  PITCH IN SEMITONES   VOL 0-F',
        '',
        'UP/DOWN FIELD   LEFT/RIGHT CHANGE',
        'I NEXT INST   SHIFT+I PREV   P LOOP',
        'ZSXDCVGBHNJM, TEST     O/K OCTAVE',
        'CTRL+C/V COPY/PASTE   W BACK TO GRID',
    ]
    help_page = [
        ' TRANSPORT                 / TO RETURN',
        ' SPACE SONG / STOP',
        ' SHIFT+SPACE FROM POS  SHIFT+W FOLLOW',
        ' R MUTE   SHIFT+R SOLO   P LOOP',
        ' SONG  /  UP DOWN MOVE   < > JUMP 16',
        ' L END   SHIFT+A ASSIGN OPEN PATTERN',
        ' A REPEAT   BACKSPACE REMOVE',
        ' B BPM/TICKS   T/Y FASTER/SLOWER',
        ' S SWING 0-6    ENTER OPEN PATTERN',
        ' PATTERN  /  SHIFT + < > JUMP 16',
        ' CTRL+R STEP 1/2/4/8/0   TAB LINK',
        ' SHIFT+C/V COPY/PASTE VOICE',
        ' SHIFT -/+ TRANSPOSE VOICE',
        ' CTRL+K/J INSERT/DELETE CELL',
        ' EDIT  /  CTRL+Z/Y UNDO/REDO',
        ' CTRL+C/V COPY/PASTE PAT OR INST',
        ' I / SHIFT+I NEXT/PREV INSTRUMENT',
        ' DISK  /  Q THEN 0-9 SELECT SLOT',
        ' CTRL+S OVERWRITE   CTRL+L LOAD',
        ' CTRL+N NEW   CTRL+D EXAMPLE',
        ' * UNSAVED    U UNDO    R REDO',
    ]
    for active, page in enumerate((pattern, song, sound, help_page)):
        tabs = bytearray(screen_codes(' V037   Q SONG   W PATTERN   E INSTR  /'))
        for i in (range(16, 27), range(7, 15), range(28, 37), range(37, 40))[active]:
            tabs[i] |= 128
        rows = ['P00 I0 VA O3 +1  B128 S0 D0      MAX P00', '                POS 001/001 AT -- U0 R0', *page]
        assert len(rows) == 23
        screen = bytearray(tabs + b''.join(map(screen_codes, rows)))
        if page is help_page:
            for index in (0, 4, 9, 14, 17):
                start = (index + 3) * 40
                for i in range(start, start + len(page[index].split()[0]) + 2):
                    screen[i] |= 128
        yield bytes(screen)


def instruments():
    # Four parameter arrays, then eight levels and eight biased semitone
    # offsets per patch. The first three slots reproduce the v035 editor.
    wave = [0, 0, 1, 0, 1, 0, 2, 0] + [0]*8
    fade = [0, 1, 2, 1, 2, 0, 1, 0] + [0]*8
    rate = [2, 2, 2, 1, 1, 2, 2, 1] + [2]*8
    loop = [0, 0, 0, 0, 0, 1, 0, 1] + [0]*8
    shapes = [[15]*8 + [12]*8 for _ in range(16)]
    shapes[3][8:] = [24, 19, 14, 11, 8, 6, 4, 3]
    shapes[4][:8] = [15, 13, 11, 9, 7, 6, 5, 0]
    shapes[5][8:] = [12, 16, 19, 24, 19, 16, 12, 19]
    shapes[6][:8] = [9, 12, 15, 15, 14, 12, 10, 8]
    shapes[7][8:] = [12, 13, 13, 12, 12, 11, 11, 12]
    return bytes(wave + fade + rate + loop + sum(shapes, []))


def example():
    """Three editable patterns for the A B A C song order."""
    patterns = bytearray(3 * 192)

    def put(row, channel, note, instrument, volume, length=1):
        offset = (pattern * 16 + row) * 12 + channel * 2
        patterns[offset] = note
        patterns[offset+1] = instrument * 16 + volume
        for hold in range(1, length):
            patterns[offset+12*hold] = 1

    for pattern, root in enumerate((38, 34, 36)):
        for row in (0, 3, 6, 8, 10, 14):
            put(row, 0, root + (12 if row in (6, 14) else 0), 1, 10)
        for row in range(0, 16, 4):
            put(row, 3, 38, 3, 12)
            put(row+2, 1, 77, 4, 6)
        for row in (4, 12):
            put(row, 4, 60, 2, 10)
        for row in (1, 9):
            put(row, 5, root+24, 5, 5, 3)
        for i, row in enumerate((0, 3, 6, 10, 13)):
            lead = (69, 72, 74, 77, 76)[(i+pattern) % 5]
            put(row, 2, lead, 7 if i == 2 else 1, 7, 2)
    return patterns


def tables():
    # Quarter PAL frame ticks per sixteenth note, in 16.16 fixed point.
    durations = [round(4 * CLOCK * 15 * 65536 / (35568 * bpm)) if bpm >= 40 else 0
                 for bpm in range(251)]
    tables = {name: [(v >> shift) & 255 for v in durations]
              for name, shift in [('duration_lo', 0), ('duration_hi', 8), ('duration_whole', 16)]}
    for name, divisor in [('hundreds', 100), ('tens', 10), ('units', 1)]:
        tables[name] = [16 + n // divisor % 10 for n in range(251)]
    for name, divisor in [('hex_hi', 16), ('hex_lo', 1)]:
        tables[name] = [ord(f'{n // divisor % 16:X}') - 32 for n in range(160)]
    tables['levels'] = [0x7e if row >= 7 - level // 2 else 0
                        for level in range(16) for row in range(8)]
    for joined, name in ((True, 'joined'), (False, 'short'), (False, 'noise')):
        maximum = 65535 if joined else 255
        divisors = []
        for note in range(24, 96):
            hz = 440 * 2 ** ((note - 69) / 12)
            if name == 'noise':
                hz *= 3
            divider = CLOCK / (2 * hz * (1 if joined else 28))
            divisors.append(min(maximum, max(0, int(divider - (7 if joined else 1) + 0.5))))
        tables[name + '_lo'] = [d & 255 for d in divisors]
        if joined:
            tables[name + '_hi'] = [d >> 8 for d in divisors]
    tables['note_letters'] = [ord('CCDDEFFGGAAB'[n % 12]) - 32 for n in range(24, 96)]
    tables['note_marks'] = [3 if n % 12 in (1, 3, 6, 8, 10) else 13 for n in range(24, 96)]
    tables['note_octaves'] = [16 + n // 12 - 1 for n in range(24, 96)]
    return ''.join(f'{name}: .byte {",".join(map(str, values))}\n'
                   for name, values in tables.items())


def record(start, data):
    return struct.pack('<HH', start, start + len(data) - 1) + data


def build():
    with TemporaryDirectory() as directory:
        work = Path(directory)
        defaults = instruments()
        assert len(defaults) == 320
        (work / 'presets.bin').write_bytes(defaults)
        (work / 'example.bin').write_bytes(example())
        (work / 'tables.inc').write_text(tables())
        subprocess.run([os.environ.get('CA65', 'ca65'), '-I', work, '--bin-include-dir', work,
                        HERE / 'native.s',
                        '-o', work / 'tracker.o'], check=True)
        subprocess.run([os.environ.get('LD65', 'ld65'), '-t', 'none', '-S', hex(ORIGIN),
                        '-D', '__STACKSTART__=0xbc00', '-D', '__STACKSIZE__=0',
                        work / 'tracker.o', '-o', work / 'tracker.bin'], check=True)
        code = (work / 'tracker.bin').read_bytes()
    if ORIGIN + len(code) > 0xbc00:
        raise ValueError('Tracker code exceeds available RAM')
    pages = b''.join(record(addr, data) for addr, data in zip(SCREENS, screens()))
    return b'\xff\xff' + record(ORIGIN, code) + pages + record(0x2e0, struct.pack('<H', ORIGIN))


if __name__ == '__main__':
    output = ROOT / 'build/v035-tracker-native.xex'
    output.parent.mkdir(exist_ok=True)
    output.write_bytes(build())
    print(output)
