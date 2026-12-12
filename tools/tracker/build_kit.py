"""Bundle the editor, two editable demo projects and the offline exporter."""

from pathlib import Path
from zipfile import ZIP_DEFLATED, ZipFile

ROOT = Path(__file__).resolve().parents[2]


def projects():
    demo = (ROOT / 'assets/music/tracker/TRACKER.V35').read_bytes()
    # The 64K edition keeps all patches and the first 32 bars. The inactive
    # order entries must also point into the smaller pattern bank.
    assert len(demo) == 31241 and demo[:4] == b'V037'
    assert demo[3078:3238] == bytes(range(160))
    short = bytearray(demo[:6665])
    short[5] = short[3592] = 32
    short[3078:3270] = bytes(range(32)) * 6
    return {'TRACKER.V35': demo, 'TRACKER1.V35': bytes(short)}


if __name__ == '__main__':
    build = ROOT / 'build'
    output = build / 'tracker-v038.zip'
    with ZipFile(output, 'w', compression=ZIP_DEFLATED) as kit:
        kit.write(build / 'v035-tracker-native.xex', 'TRACKER.XEX')
        kit.write(build / 'v035-tracker.html', 'export.html')
        kit.write(ROOT / 'README.md', 'README.md')
        for filename, data in projects().items():
            kit.writestr(filename, data)
    print(output)
