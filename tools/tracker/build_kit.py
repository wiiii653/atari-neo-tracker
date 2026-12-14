"""Bundle the editor, musician's guide, examples and offline exporter."""

from pathlib import Path
from zipfile import ZIP_DEFLATED, ZipFile, ZipInfo

ROOT = Path(__file__).resolve().parents[2]
KIT = ROOT / 'build/tracker-v042-dev.zip'
EXAMPLES = ROOT / 'examples/the-less-i-know-the-better'


def projects():
    return {name: (EXAMPLES / name).read_bytes() for name in ('LESSIKNO.ANT', 'TRACKER.ANT', 'TRACKER1.ANT')}


def build_kit():
    build = ROOT / 'build'
    files = {
        'LICENSE': (ROOT / 'LICENSE').read_bytes(),
        'LICENSING.md': (ROOT / 'LICENSING.md').read_bytes(),
        'TRACKER.XEX': (build / 'v035-tracker-native.xex').read_bytes(),
        'export.html': (build / 'v035-tracker.html').read_bytes(),
        'README.md': (ROOT / 'docs/GUIDE.md').read_bytes(),
        'ANT-FORMAT.md': (ROOT / 'docs/ANT-FORMAT.md').read_bytes(),
        'ECHO.ANT': (ROOT / 'examples/echo/ECHO.ANT').read_bytes(),
        'Echo.mp3': (ROOT / 'examples/echo/Echo.mp3').read_bytes(),
        'MANUAL.md': (ROOT / 'docs/MANUAL.md').read_bytes(),
        'Atari-Neo-Tracker-V042-Manual.pdf': (ROOT / 'docs/Atari-Neo-Tracker-V042-Manual.pdf').read_bytes(),
        'LESSIKNO-CREDITS.md': (EXAMPLES / 'LESSIKNO-CREDITS.md').read_bytes(),
        **projects(),
    }
    for name in ('ORBIT.ANT', 'ORBIT.XEX', 'Orbit.mp3'):
        files[name] = (ROOT / 'examples/orbit' / name).read_bytes()
    for path in sorted(EXAMPLES.glob('*.json')):
        files[path.name] = path.read_bytes()
    for path in sorted((ROOT / 'docs/screenshots').rglob('*.png')):
        files[path.relative_to(ROOT / 'docs').as_posix()] = path.read_bytes()
    # Ignore checkout times and host file modes when building the archive.
    with ZipFile(KIT, 'w') as kit:
        for name, data in files.items():
            entry = ZipInfo(name)
            entry.create_system = 3
            entry.external_attr = 0o100644 << 16
            kit.writestr(entry, data, compress_type=ZIP_DEFLATED)
    return KIT


if __name__ == '__main__':
    print(build_kit())
