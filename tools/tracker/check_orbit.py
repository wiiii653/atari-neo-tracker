"""Reproduce the Orbit lesson using only V042 keyboard input in PAL Atari800."""

import os
from pathlib import Path
import subprocess
from tempfile import TemporaryDirectory
from zipfile import ZipFile

from build_kit import KIT, ROOT

SONG = ROOT / 'examples/orbit/ORBIT.ANT'
KEYS = dict(zip('ABCDEFGHIJKLMNOPQRSTUVWXYZ', (
    0x3f, 0x15, 0x12, 0x3a, 0x2a, 0x38, 0x3d, 0x39, 0x0d, 0x01, 0x05, 0x00, 0x25,
    0x23, 0x08, 0x0a, 0x2f, 0x28, 0x3e, 0x2d, 0x0b, 0x10, 0x2e, 0x16, 0x2b, 0x17)))
KEYS.update({
    '1': 0x1f, 'Shift+E': 0x6a, '4': 0x18,
    'Shift+D': 0x7a, 'Shift+B': 0x55, 'Shift++': 0x46, 'Shift+U': 0x4b,
    'Esc': 0x1c, 'Shift+L': 0x40,
    '2': 0x1e, '3': 0x1a, ',': 0x20, '-': 0x0e, 'Up': 0x8e, 'Down': 0x8f,
    'Left': 0x86, 'Right': 0x87, 'Ctrl+R': 0xa8, 'Shift+I': 0x4d, 'Tab': 0x2c,
    'Ctrl+C': 0x92, 'Ctrl+V': 0x90, 'Ctrl+S': 0xbe, 'Ctrl+L': 0x80,
    'Return': 0x0c, 'Space': 0x21, 'Shift+>': 0x77, 'Ctrl+Z': 0x97, 'Ctrl+Y': 0xab,
})

# Each line corresponds to a step in the manual. The disk starts empty.
LESSON = """
K F F Z - - - B - - - N - - - B - - -
Right Right Right I I I U U Ctrl+R Ctrl+R Z Z Z Z
Right Shift+I Ctrl+R Down Down Down Down Tab O V V Tab Up Up Up Up E Down Left W
Right I I O F F F F Ctrl+R Ctrl+R Ctrl+R Ctrl+R Down Down M M M M Up Up
Ctrl+R Ctrl+R Ctrl+R Ctrl+R Left Left Left Shift+I Shift+I Shift+I U U U B C Z C B N B C
Ctrl+C 2 Ctrl+V V C X V N B V X
3 Ctrl+V B N , N B C X Z
Q B S S Down Down Left Left Down Left
Ctrl+S O R B I T Return
"""


def replay(work, model, events, frames):
    keys = {}
    for start, phrase in events:
        for index, key in enumerate(phrase.split()):
            for f in range(start + 10*index, start + 10*index + 3):
                keys[f] = KEYS[key]
    # Atari800 requires the checksum field. We compare disk and audio separately.
    (work / 'keys').write_text('Atari800 event recording, version: 1\n0\n' + ''.join(
        f'{keys.get(frame, -1)} 0 7\n255\n255\n1\n1\n1\n1\n00000000\n'
        for frame in range(frames)))
    trace = work / 'trace.bin'
    trace.unlink(missing_ok=True)
    cmd = [os.environ.get('ATARI800', 'atari800'), '-config', 'emu.cfg',
           '-no-autosave-config', model, '-pal', '-nobasic', '-xl-rev', 'altirra',
           '-turbo', '-nosound', '-Hdevicename', 'D', '-H1', str(work), '-hreadwrite',
           '-pokeyrec', '-pokeyrec-stereo', '-pokeyrec-interval', '78',
           '-pokeyrec-file', str(trace), '-playback', 'keys', '-run', 'TRACKER.XEX']
    env = dict(os.environ, SDL_VIDEODRIVER='dummy', SDL_AUDIODRIVER='dummy')
    result = subprocess.run(cmd, cwd=work, env=env, capture_output=True, timeout=60)
    if not trace.exists() or trace.stat().st_size != frames*4*18:
        raise RuntimeError(f'{model} incomplete Atari800 recording: {result.stderr[-500:]!r}')
    return trace.read_bytes()


def verify_variation(work, model, song):
    """Page 11. Make bar three independent, edit L3 and rehearse 002-003."""
    events = [
        (110, 'Ctrl+L O R B I T Return'),
        (310, 'Q Down Down Shift+D Right Right Shift+B ' + 'Down '*7 +
              'Shift++ Shift++ Shift+U Esc Q Up Shift+L Down Shift+L'),
        (980, 'Space Ctrl+S O R B I T V A R Return'),
    ]
    trace = replay(work, model, events, 1350)
    expected = bytearray(song)
    expected[3078+2] = 16
    expected[3593:3785] = song[6:198]
    for row in range(0, 8, 2):
        lead = 3593 + 12*row + 4
        expected[lead] += 2
        expected[lead+1] += 1
    if (work / 'ORBITVAR.ANT').read_bytes() != expected:
        raise AssertionError(f'{model} page 11 variation differs from score')
    # Recompile just the two bars. The second pass retains the last
    # frequency in silent channels until they play their first note.
    compiler = Path(__file__).with_name('music.js').read_text() + """
        const s = require('fs').readFileSync('ORBITVAR.ANT');
        s[5] = 2;
        s.copyWithin(3078, 3079, 3081);
        process.stdout.write(nativePackets(s));
    """
    loop = subprocess.check_output(['node', '-'], cwd=work, input=compiler.encode())
    start = 310 + (len(events[1][1].split()) - 1)*10
    window = trace[start*72:980*72]
    first = next((i for i in range(0, len(window), 18) if window[i+3] & 15), None)
    if first is None or first > 720 or window[first:first+len(loop)] != loop:
        raise AssertionError(f'{model} rehearsal does not match bars 2 and 3')
    second = window[first+len(loop):first+2*len(loop)]
    if any(second[i::18] != loop[i::18] for i in (3, 5, 7, 12, 14, 16)):
        raise AssertionError(f'{model} rehearsal failed to wrap')
    print(f'{model} Orbit variation saved, two passes of {len(loop)//18} stereo ticks')


def verify(model):
    with TemporaryDirectory() as directory, ZipFile(KIT) as kit:
        work = Path(directory)
        (work / 'emu.cfg').write_text('Atari 800 Emulator\nSTEREO_POKEY=1\n')
        (work / 'TRACKER.XEX').write_bytes(kit.read('TRACKER.XEX'))
        replay(work, model, [(110, LESSON)], 1600)
        song = (work / 'ORBIT.ANT').read_bytes()
        if song != SONG.read_bytes() or kit.read('ORBIT.ANT') != song:
            raise AssertionError(f'{model} composition differs from the lesson project')
        verify_variation(work, model, song)
        playback = replay(work, model, [
            (110, 'Ctrl+L O R B I T Return'), (310, 'Space'),
            (755, 'Space'), (790, 'Ctrl+S C O P Y Return')], 960)
        if (work / 'COPY.ANT').read_bytes() != song:
            raise AssertionError(f'{model} load / save mismatch')
        compiler = Path(__file__).with_name('music.js').read_text() + """
            process.stdout.write(nativePackets(require('fs').readFileSync('ORBIT.ANT')));
        """
        expected = subprocess.check_output(['node', '-'], cwd=work, input=compiler.encode())
        # Allow keyboard dispatch to take a few ticks. Compare from the first
        # active bass tick, including every register on both chips.
        window = playback[310*72:755*72]
        first = next((i for i in range(0, len(window), 18) if window[i+3] & 15), None)
        if (first is None or first > 10*72 or len(expected) != 1496*18 or
                window[first:first+len(expected)] != expected):
            raise AssertionError(f'{model} stereo playback mismatch')
        # Load with Link enabled, then change only L1 and overwrite. The
        # right-hand kick must survive. Do this twice to catch stale files.
        for key, note in [('X', 50), ('C', 52)]:
            replay(work, model, [(110, 'Tab Ctrl+L C O P Y Return'),
                                 (330, key + ' Ctrl+S Return'), (420, 'Y')], 710)
            edited = bytearray(song)
            edited[6:8] = bytes([note, 10])
            if (work / 'COPY.ANT').read_bytes() != edited:
                raise AssertionError(f'{model} linked load or overwrite failed')
            if (work / 'COPY.BAK').exists() or (work / 'COPY.TMP').exists():
                raise AssertionError(f'{model} leftover save files')
        if model != '-xl':
            replay(work, model, [(110, 'Shift+> Shift+> Z Ctrl+Z Ctrl+S X L Return'),
                                 (400, 'Ctrl+Y Ctrl+S X E Return')], 1050)
            xl = (work / 'XL.ANT').read_bytes()
            xe = (work / 'XE.ANT').read_bytes()
            if (len(xl), xl[3592], len(xe), xe[3592], xe[6665]) != (6665, 32, 31241, 160, 48):
                raise AssertionError(f'{model} undo/redo project capacity mismatch')
            replay(work, '-xl', [(110, 'Ctrl+L X L Return'), (310, 'Ctrl+S S M A L L Return')], 650)
            if (work / 'SMALL.ANT').read_bytes() != xl:
                raise AssertionError(f'{model} compact project did not reopen on 800XL')
        print(f'{model} passed, {len(LESSON.split())} keys, {len(song)} bytes, '
              f'{len(expected)//18} stereo ticks')


if __name__ == '__main__':
    for machine in ('-xl', '-xe', '-1088xe'):
        verify(machine)
