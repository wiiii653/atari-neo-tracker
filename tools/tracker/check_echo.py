"""Recreate Echo with native keyboard edits and verify the saved stereo replies."""

from pathlib import Path
import subprocess
from tempfile import TemporaryDirectory
from zipfile import ZipFile

from check_orbit import KIT, ROOT, replay

SCORE = ROOT / 'examples/echo/ECHO.ANT'


def score_keys():
    """Each phrase starts on row 0. A dot advances without writing a note."""
    keys = []

    def press(phrase):
        keys.extend(phrase.split())

    def phrase(notes):
        assert len(notes) == 16
        for note in notes:
            press('Down' if note == '.' else note)

    # 116 BPM, swing 1. Four independent patterns in the default order.
    press('Q B S ' + 'Y '*12 + 'Down Down Down L W')
    press('K F F F')  # L1, instrument 0, C2
    for bar, root, fifth in [('1', 'Z', 'B'), ('2', 'N', 'C'),
                             ('3', 'V', 'Z'), ('4', 'B', 'X')]:
        press(bar)
        phrase(root + '--.' + fifth + '-.' + root + '--.' + fifth + root + '-..')

    # L2, instrument 1, C4. Select rows 0..D after entering each phrase.
    # Change STEP to 2 for the echo, then back to 1 for the next bar.
    press('Right O O I U U')
    for bar, melody in [('1', 'C-.B-.M.,--.B...'), ('2', 'N-.C-.B.,--.N...'),
                        ('3', 'V-.N-.,.B--.C...'), ('4', 'X-.B-.N.M--.B...')]:
        press(bar)
        phrase(melody)
        press('Shift+B Up Up Up Ctrl+R Shift+E Ctrl+R Ctrl+R Ctrl+R Ctrl+R Down Down Down')

    # L3 snare, R1 kick and R3 hats.
    press('Right I K')
    for bar in '1234':
        press(bar)
        phrase('....V.......V..V' if bar == '4' else '....V.......V...')
    press('Right I U U')
    for bar in '1234':
        press(bar)
        phrase('Z...Z...Z..ZZ...' if bar == '4' else 'Z...Z...Z...Z...')
    press('Right Right I O O F F F F F F')
    for bar in '1234':
        press(bar)
        phrase('..M...M...M...MM' if bar in '24' else '..M...M...M...M.')
    press('Ctrl+S E C H O Return')
    return ' '.join(keys)


def compose(work, model):
    with ZipFile(KIT) as kit:
        (work / 'TRACKER.XEX').write_bytes(kit.read('TRACKER.XEX'))
    (work / 'emu.cfg').write_text('Atari 800 Emulator\nSTEREO_POKEY=1\n')
    keys = score_keys()
    replay(work, model, [(110, keys)], 400+10*len(keys.split()))
    data = (work / 'ECHO.ANT').read_bytes()
    if data[5] != 4 or data[3590:3593] != bytes([116, 1, 32]):
        raise AssertionError(f'{model} arrangement or tempo mismatch')
    for bar in range(4):
        offset = 6+192*bar
        for row in range(14):
            lead = offset+12*row+2
            reply = offset+12*(row+2)+8
            note, sound = data[lead:lead+2]
            expected = bytes([note, sound-3 if note >= 24 else 0])
            if data[reply:reply+2] != expected:
                raise AssertionError(f'{model} echo mismatch in bar {bar+1} row {row}')
    # Reboot and load the saved score through D1. Test the exported
    # packets independently of the keyboard composition above.
    trace = replay(work, model, [(110, 'Ctrl+L E C H O Return'), (300, 'Space')], 770)
    script = Path(__file__).with_name('music.js').read_text() + """
        process.stdout.write(nativePackets(require('fs').readFileSync('ECHO.ANT')));
    """
    expected = subprocess.check_output(['node', '-'], cwd=work, input=script.encode())
    window = trace[300*72:]
    first = next((i for i in range(0, 720, 18) if window[i+3] & 15), None)
    if first is None or window[first:first+len(expected)] != expected:
        raise AssertionError(f'{model} Echo playback differs from compiler')
    print(f'{model} Echo matched {len(expected)//18} stereo ticks')
    return data


if __name__ == '__main__':
    with ZipFile(KIT) as kit:
        if kit.read('ECHO.ANT') != SCORE.read_bytes():
            raise AssertionError('The kit has a different Echo score')
    for model in ('-xl', '-xe', '-1088xe'):
        with TemporaryDirectory() as folder:
            if compose(Path(folder), model) != SCORE.read_bytes():
                raise AssertionError(f'{model} Echo differs from example')
            print(f'{model} Echo saved with {len(score_keys().split())} keys')
