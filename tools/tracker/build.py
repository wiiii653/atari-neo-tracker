"""Bundle the offline tracker with the standalone stereo player from v035."""

import base64
import hashlib
import json
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT / 'tools'))
from extract_music import segments


def template():
    source = (ROOT / 'assets/player/less-i-know-release-v035.xex').read_bytes()
    if hashlib.sha256(source).hexdigest() != '6d5d9cf3004f9003ede8d91aa4891a100f672c5a0e9429a6ecf20d1f5fef0ff0':
        raise ValueError('Expected the original v035 player')
    # Preserve record order including the INIT after each bank. Leave out the
    # original music entirely. The browser fills all fourteen slots on export.
    records = []
    for start, end, data in segments(source):
        bank = (start, end) == (0x8000, 0xbfff)
        records.append([start, None if bank else base64.b64encode(data).decode()])
    if sum(data is None for _, data in records) != 14:
        raise ValueError('Unexpected v035 bank layout')
    return records


def build():
    html = (HERE / 'index.html').read_text()
    html = html.replace('/* STYLE */', (HERE / 'style.css').read_text())
    html = html.replace('/* PLAYER */', json.dumps(template()))
    for name in ('music', 'editor'):
        html = html.replace(f'/* {name} */', (HERE / f'{name}.js').read_text())
    return html


if __name__ == '__main__':
    output = ROOT / 'build/v035-tracker.html'
    output.parent.mkdir(exist_ok=True)
    output.write_text(build())
    print(output.as_uri())
