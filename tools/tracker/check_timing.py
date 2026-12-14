"""Measure live-edit timing in PAL Atari800 at one stereo sample per scanline."""

import os
from pathlib import Path
import subprocess
from tempfile import TemporaryDirectory
from zipfile import ZipFile

from build_kit import KIT

LINES = 312
PERIOD = 78
FRAME_BYTES = LINES * 18
PLAY = 350
START = PLAY + 10
FRAMES = 1200
CONTROLS = (3, 5, 7, 12, 14, 16)


def fixture(song, expanded):
    """Make every voice change volume every tick, including row boundaries."""
    patterns = [159, 32, 1, 96] if expanded else [31, 16, 1, 0]
    song[4:6] = bytes([12, len(patterns)])
    song[3078:3082] = bytes(patterns)
    song[3590:3592] = bytes(2)
    for pattern in patterns:
        base = 6 + 192*pattern if pattern < 16 else 3593 + 192*(pattern - 16)
        for row in range(16):
            for channel in range(6):
                cell = base + row*12 + channel*2
                song[cell:cell+2] = bytes([48 + row + channel, 0x1f])
    # Instrument 1. No fade, one tick per step, loop the eight levels.
    song[3287], song[3303], song[3319] = 0, 0, 1
    song[3350:3358] = bytes(range(8, 16))
    return song


def record(work, model, commands, frames=FRAMES, interval=1):
    # Atari800 key replay requires a checksum field. The oracle here is the
    # actual stereo trace, independent of the emulator's screen palette.
    events = {100: 0x80, 112: 0x0c, 295: 0x92, 320: 0x90, PLAY: 0x21}  # load, copy, paste, play
    events.update(commands)
    keys = {t+i: code for t, code in events.items() for i in range(3)}
    (work / 'keys').write_text('Atari800 event recording, version: 1\n0\n' + ''.join(
        f'{keys.get(frame, -1)} 0 7\n255\n255\n1\n1\n1\n1\n00000000\n'
        for frame in range(frames)))
    trace = work / 'registers.bin'
    trace.unlink(missing_ok=True)
    cmd = [os.environ.get('ATARI800', 'atari800'), '-config', 'emu.cfg',
           '-no-autosave-config', model, '-pal', '-nobasic', '-xl-rev', 'altirra',
           '-turbo', '-nosound', '-Hdevicename', 'D', '-H1', str(work),
           '-pokeyrec', '-pokeyrec-stereo', '-pokeyrec-interval', str(interval),
           '-pokeyrec-file', str(trace), '-playback', 'keys', '-run', 'TRACKER.XEX']
    env = dict(os.environ, SDL_VIDEODRIVER='dummy', SDL_AUDIODRIVER='dummy')
    result = subprocess.run(cmd, cwd=work, env=env, capture_output=True, timeout=60)
    if not trace.exists() or trace.stat().st_size != frames * FRAME_BYTES // interval:
        raise RuntimeError(f'Incomplete Atari800 recording ({result.returncode}): '
                           + result.stderr.decode(errors='replace')[-600:])
    return trace.read_bytes()[PLAY * FRAME_BYTES // interval:]


def check_cadence(data):
    for channel, reg in enumerate(CONTROLS):
        # Mask the POKEY distortion nibble so a live wave edit is allowed.
        levels = data[(START-PLAY)*FRAME_BYTES+reg::18].translate(bytes(i & 15 for i in range(256)))
        changes = [i for i in range(1, len(levels)) if levels[i] != levels[i-1]]
        if len(changes) != (FRAMES - START)*4:
            raise AssertionError(f'Voice {channel+1}: {len(changes)} ticks')
        for earlier, later in zip(changes, changes[1:]):
            if later - earlier != PERIOD:
                raise AssertionError(f'Voice {channel+1}: {later-earlier} lines at {later}')


def repeat(codes):
    # Eleven frames walks through all row phases at the test tempo.
    return {380 + 11*i: codes[i % len(codes)] for i in range(72)}


def verify(work, model):
    baseline = record(work, model, {})
    check_cadence(baseline)
    for label, sequence in [('paste', [0x90]), ('undo/redo', [0x97, 0xab]),
                            ('other bank', [0x37, 0x92, 0x90, 0x97, 0xab, 0x36]),
                            ('patch', [0x2a, 0x0d, 0x92, 0x90, 0x97, 0xab, 0x4d, 0x2e])]:
        observed = record(work, model, repeat(sequence))
        if observed != baseline:
            index = next(i for i, pair in enumerate(zip(observed, baseline)) if pair[0] != pair[1])
            raise AssertionError(f'{model} {label}: stereo mismatch on scanline {index//18}')
    # Change L1 pitch, then the active instrument, then the song order.
    # Require audible differences, and unchanged cadence on *every* channel.
    edits = [0x46, 0x4e, 0x2a, 0x0d, 0x87, 0x86, 0x4d, 0x2f, 0x3f, 0x34, 0x2e]
    live = record(work, model, repeat(edits))
    if live[3::18] == baseline[3::18] or live[0::18] == baseline[0::18]:
        raise AssertionError(f'{model} pitch or waveform edit was not applied')
    check_cadence(live)
    # Rehearse all four active bars while marking a two-voice block,
    # transposing it and undoing the change. The two Shift+L events
    # restart the clock, so measure from the new playback boundary.
    range_events = {PLAY: 0x2f, PLAY+10: 0x40, PLAY+20: 0x8f,
                    PLAY+30: 0x8f, PLAY+40: 0x8f, PLAY+50: 0x40,
                    PLAY+60: 0x2e}
    range_events.update({450+i*11: code for i, code in enumerate(
        [0x55, 0x87, 0x8f, 0x46, 0x4e, 0x97, 0xab, 0x86] * 8)})
    loop = record(work, model, range_events, frames=FRAMES+50)
    check_cadence(loop[50*FRAME_BYTES:])
    print(f'{model} passed: {(FRAMES-START)*4} ticks per voice, {PERIOD} lines apart')


def check_full_song(work, project):
    """Compare a full banked song under edit load to the offline compiler."""
    (work / 'TRACKER.ANT').write_bytes(project)
    script = Path(__file__).with_name('music.js').read_text() + """
        const input = require('node:fs').readFileSync('TRACKER.ANT');
        process.stdout.write(nativePackets(input));
    """
    expected = subprocess.check_output(['node', '-'], input=script.encode(), cwd=work)
    # Copy/paste, undo/redo across pattern, patch and lane views. Navigate
    # to the next channel and pattern at the end of each cycle.
    commands = [0x92, 0x90, 0x97, 0xab, 0x2a, 0x92, 0x90, 0x97, 0xab,
                0x0d, 0x2e, 0x52, 0x50, 0x97, 0xab, 0x87, 0x37]
    # Follow can move to another pattern between a copy and a paste.
    # Exercise it with navigation and copy, then use Shift+W to keep
    # the original live-edit stress test's copy/paste targets paired.
    navigation = [0x92, 0x2a, 0x0d, 0x92, 0x2f, 0x2e, 0x52, 0x87, 0x37]
    for label, sequence in [('Follow', navigation), ('live edits', commands)]:
        events = {360+i*9: sequence[i % len(sequence)] for i in range(1650)}
        if sequence is commands:
            events[PLAY+5] = 0x6e  # Shift+W
        observed = record(work, '-xe', events, PLAY+100+len(expected)//72, PERIOD)
        # Allow for keyboard dispatch delay. The opening note starts at
        # zero volume, so include the distortion bits when synchronizing.
        offset = next(i for i in range(0, len(observed), 18)
                      if any(observed[i+reg] for reg in CONTROLS))
        if observed[offset:offset+len(expected)] != expected:
            raise AssertionError(f'Full-song register mismatch during {label}')
        print(f'{label} passed, {len(expected)//18} stereo ticks with {len(events)} key events')


def main():
    with TemporaryDirectory() as directory, ZipFile(KIT) as kit:
        work = Path(directory)
        (work / 'emu.cfg').write_text('Atari 800 Emulator\nSTEREO_POKEY=1\n')
        (work / 'TRACKER.XEX').write_bytes(kit.read('TRACKER.XEX'))
        for model in ('-xl', '-xe', '-1088xe'):
            expanded = model != '-xl'
            name = 'TRACKER.ANT' if expanded else 'TRACKER1.ANT'
            (work / 'TRACKER.ANT').write_bytes(fixture(bytearray(kit.read(name)), expanded))
            verify(work, model)
        check_full_song(work, kit.read('TRACKER.ANT'))


if __name__ == '__main__':
    main()
