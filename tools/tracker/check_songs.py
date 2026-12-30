"""Play Tideline, Lowlight and Longwave in Atari800 and compare them with the compiler.

Run with `record` to capture each song's stereo output in real time and
write examples/<song>/<Song>.mp3. Recording needs ffmpeg.
"""

from array import array
from pathlib import Path
import os
import subprocess
import sys
from tempfile import TemporaryDirectory
from zipfile import ZipFile

from check_orbit import KEYS, KIT, ROOT, replay
from example_songs import SONGS, example

CONTROLS = (3, 5, 7, 12, 14, 16)   # volume registers of the six voices in a stereo packet
PLAY = 420                         # frame of the Space key, after the project has loaded


def compiled(path):
    script = Path(__file__).with_name('music.js').read_text() + """
        process.stdout.write(nativePackets(require('fs').readFileSync(process.argv[2])));
    """
    return subprocess.check_output(['node', '-', str(path)], input=script.encode())


def first_sound(packets):
    return next(i for i in range(0, len(packets), 18) if any(packets[i+c] & 15 for c in CONTROLS))


def prepare(work, name):
    with ZipFile(KIT) as kit:
        (work / 'TRACKER.XEX').write_bytes(kit.read('TRACKER.XEX'))
    (work / (name + '.ANT')).write_bytes(example(name).read_bytes())
    (work / 'emu.cfg').write_text('Atari 800 Emulator\nSTEREO_POKEY=1\n')
    return [(110, 'Ctrl+L ' + ' '.join(name) + ' Return'), (PLAY, 'Space')]


def check(name, model, expected):
    with TemporaryDirectory() as folder:
        work = Path(folder)
        frames = PLAY + len(expected)//72 + 60
        window = replay(work, model, prepare(work, name), frames)[PLAY*72:]
    start = first_sound(window) - first_sound(expected)
    if start < 0 or window[start:start+len(expected)] != expected:
        raise AssertionError(f'{model} {name} playback differs from compiler')
    print(f'{model} {name} matched {len(expected)//18} stereo ticks')


def record(name, model, expected):
    """Capture SDL audio to a file. The emulator runs in real time."""
    with TemporaryDirectory() as folder:
        work = Path(folder)
        frames = PLAY + len(expected)//72 + 60
        keys = {}
        for start, phrase in prepare(work, name):
            for index, key in enumerate(phrase.split()):
                for f in range(start + 10*index, start + 10*index + 3):
                    keys[f] = KEYS[key]
        (work / 'keys').write_text('Atari800 event recording, version: 1\n0\n' + ''.join(
            f'{keys.get(frame, -1)} 0 7\n255\n255\n1\n1\n1\n1\n00000000\n' for frame in range(frames)))
        raw = work / 'output.raw'
        cmd = [os.environ.get('ATARI800', 'atari800'), '-config', 'emu.cfg', '-no-autosave-config',
               model, '-pal', '-nobasic', '-xl-rev', 'altirra', '-Hdevicename', 'D', '-H1', str(work),
               '-hreadwrite', '-sound', '-audio16', '-dsprate', '44100', '-playback', 'keys',
               '-run', 'TRACKER.XEX']
        env = dict(os.environ, SDL_VIDEODRIVER='dummy', SDL_AUDIODRIVER='disk', SDL_DISKAUDIOFILE=str(raw))
        subprocess.run(cmd, cwd=work, env=env, capture_output=True, timeout=frames//50 + 120)
        pcm = raw.read_bytes()
    samples = array('h', pcm[:len(pcm) & ~3])
    peak = max(max(samples), -min(samples))
    # Keep the song only: it starts at the Space key, after boot, load and key clicks.
    first = next(i for i in range((PLAY - 40) * 1764, len(samples)) if abs(samples[i]) > 256) // 2
    last = next(i for i in range(len(samples) - 1, 0, -1) if abs(samples[i]) > 256) // 2
    start, end = first - 2205, min(len(samples) // 2, last + 22050)
    target = example(name).with_name(name.capitalize() + '.mp3')
    # Raise the peak to -1 dBFS.
    subprocess.run(['ffmpeg', '-loglevel', 'error', '-y', '-f', 's16le', '-ar', '44100', '-ac', '2',
                    '-i', '-', '-af', f'volume={0.891 * 32767 / peak:.3f}', '-map_metadata', '-1',
                    '-fflags', '+bitexact', '-b:a', '128k', str(target)],
                   input=pcm[4*start:4*end], check=True)
    print(f'{model} {name} recorded {(end - start)/44100:.1f} s, source peak {peak}, wrote {target.name}')


if __name__ == '__main__':
    chosen = [arg for arg in sys.argv[1:] if arg in SONGS] or list(SONGS)
    for name in chosen:
        data = SONGS[name]().encode()[0]
        if data != example(name).read_bytes():
            raise AssertionError(f'{name} example differs from its score')
        expected = compiled(example(name))
        models = ('-xl', '-xe', '-1088xe') if data[3592] == 32 else ('-xe', '-1088xe')
        if 'record' in sys.argv:
            record(name, models[0], expected)
        else:
            for model in models:
                check(name, model, expected)
