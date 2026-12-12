"""Bundle the editor, musician's guide, examples and offline exporter."""

from pathlib import Path
from zipfile import ZIP_DEFLATED, ZipFile, ZipInfo

ROOT = Path(__file__).resolve().parents[2]
EXAMPLES = ROOT / 'examples/the-less-i-know-the-better'


def projects():
    return {name: (EXAMPLES / name).read_bytes() for name in ('TRACKER.ANT', 'TRACKER1.ANT')}


def build_kit():
    build = ROOT / 'build'
    output = build / 'tracker-v040.zip'
    files = {
        'TRACKER.XEX': (build / 'v035-tracker-native.xex').read_bytes(),
        'export.html': (build / 'v035-tracker.html').read_bytes(),
        'README.md': (ROOT / 'docs/GUIDE.md').read_bytes(),
        'ANT-FORMAT.md': (ROOT / 'docs/ANT-FORMAT.md').read_bytes(),
        **projects(),
    }
    for path in sorted(EXAMPLES.glob('*.json')):
        files[path.name] = path.read_bytes()
    for path in sorted((ROOT / 'docs/screenshots').glob('*.png')):
        files['screenshots/' + path.name] = path.read_bytes()
    # Ignore checkout times and host file modes when building the archive.
    with ZipFile(output, 'w') as kit:
        for name, data in files.items():
            entry = ZipInfo(name)
            entry.create_system = 3
            entry.external_attr = 0o100644 << 16
            kit.writestr(entry, data, compress_type=ZIP_DEFLATED)
    return output


if __name__ == '__main__':
    print(build_kit())
