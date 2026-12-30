"""Cross-check the offline tracker compiler against v035 and the Python codec."""

import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'tools'))
from audit_music_banks import trace
from build_audio_revision import DICTIONARY, decode, encode
from extract_music import segments
from tracker import ui
from tracker.build import build, template
from tracker.build_kit import EXAMPLES, projects
from tracker.build_native import build as build_native
from py65.devices.mpu6502 import MPU


class TrackerTests(unittest.TestCase):
    def test_bundle_includes_player_without_original_banks(self):
        html = build()
        self.assertIn('const player = ' + json.dumps(template()), html)
        self.assertEqual(sum(payload is None for _, payload in template()), 14)
        self.assertNotIn('<script src=', html)
        self.assertIn('function makeXex(', html)
        self.assertIn('function makeGrid(', html)
        self.assertIn('accept=".ant,.v35"', html)

    def js(self, code):
        if not shutil.which('node') or int(subprocess.check_output(
                ['node', '-p', 'process.versions.node.split(".")[0]'])) < 18:
            self.skipTest('Node 18+ required for tracker JavaScript tests')
        script = (ROOT / 'tools/tracker/music.js').read_text()
        script += '\nconst player = ' + json.dumps(template()) + ';\n' + code
        return subprocess.check_output(['node', '--input-type=module'], input=script.encode())

    def test_tame_impala_examples(self):
        files = projects()
        full = files['TRACKER.ANT']
        short = files['TRACKER1.ANT']
        self.assertEqual(full, files['LESSIKNO.ANT'])
        self.assertEqual((len(full), len(short)), (31241, 6665))
        for song, length in [(full, 160), (short, 32)]:
            self.assertEqual(song[:4], b'V037')
            self.assertEqual(song[5], length)
            self.assertEqual(song[3078:3078+length], bytes(range(length)))
            self.assertEqual(song[3590:3593], bytes([128, 0, length]))
        self.assertEqual(full[6:3078], short[6:3078])
        self.assertEqual(full[3270:3592], short[3270:3592])
        self.assertEqual(full[3593:6665], short[3593:])
        browser = (EXAMPLES / 'the-less-i-know-the-better.v035.json').read_text()
        self.js(f"""
            import assert from 'node:assert/strict';
            const p = validate({browser});
            const full = nativePackets(Uint8Array.from({list(full)}));
            const short = nativePackets(Uint8Array.from({list(short)}));
            assert.equal(p.bpm, 128);
            assert.equal(p.order.length, 160);
            assert.equal(p.patterns.length, 160);
            assert.equal(full.length, 59833 * 18);
            assert.deepEqual(full.slice(0, short.length), short);
            assert.equal(packets(p).length, full.length);
            assert.ok(makeXex(p, player).size > 0);
            assert.ok(makePlayerXex(full, p.title, p.bpm, player).size > 0);
        """)

    def test_example_songs_match_their_scores(self):
        from tracker import example_songs
        sizes, songs = {}, {}
        for name, make in example_songs.SONGS.items():
            data, patterns, order = make().encode()
            self.assertEqual(data, example_songs.example(name).read_bytes(), name)
            sizes[name] = (len(order), len(patterns), data[3592], len(data))
            songs[name] = list(data)
        self.assertEqual(sizes, {'TIDELINE': (57, 28, 32, 6665), 'LOWLIGHT': (49, 29, 32, 6665),
                                 'LONGWAVE': (81, 67, 160, 31241)})
        self.js(f"""
            import assert from 'node:assert/strict';
            const songs = {json.dumps(songs)};
            const ticks = {{TIDELINE: 26234, LOWLIGHT: 30861, LONGWAVE: 31780}};
            for (const [name, bytes] of Object.entries(songs)) {{
                const data = nativePackets(Uint8Array.from(bytes));
                assert.equal(data.length, ticks[name] * 18, name);
                // Keep the summed volume of each chip within its linear range.
                for (let i = 0; i < data.length; i += 18)
                    for (const chip of [[3, 5, 7], [12, 14, 16]])
                        assert.ok(chip.reduce((sum, r) => sum + (data[i+r] & 15), 0) <= 32, name);
            }}
        """)

    def test_export_matches_codec_and_runs_original_player(self):
        # Repeat enough bars to exercise bank switching. Include one silent
        # pattern so the repeat counter must split runs longer than 127 ticks.
        setup = """
            const p = song(true);
            p.patterns.push(blank());
            p.order = [4, ...Array(8).fill(p.order).flat()];
            p.title = 'Test';
        """
        raw = self.js(setup + 'process.stdout.write(packets(p));')
        xex = self.js(setup + 'process.stdout.write(Buffer.from(await makeXex(p,player).arrayBuffer()));')
        entries = list(segments(xex))
        original = list(segments((ROOT / 'assets/player/less-i-know-release-v035.xex').read_bytes()))
        self.assertEqual([(a,b) for a,b,_ in entries], [(a,b) for a,b,_ in original])
        for (addr, _, data), (_, _, old) in zip(entries, original):
            if addr not in (*DICTIONARY, 0x8000, 0x24bd, 0x3100, 0x3400, 0x3c00):
                self.assertEqual(data, old)
        tables = {a: d for a, _, d in entries}
        dictionary = [lo | mid << 8 | hi << 16 for lo, mid, hi in
                      zip(*(tables[a] for a in DICTIONARY))]
        banks = [d for a, _, d in entries if a == 0x8000]
        stream = b''.join(banks)
        packets = [raw[i:i+18] for i in range(0, len(raw), 18)]
        self.assertEqual(decode(stream, dictionary), packets)
        packed, expected = encode(packets)
        self.assertGreater(len(packed), 16384)
        self.assertEqual(expected, dictionary)
        self.assertEqual(stream, packed.ljust(len(stream), b'\xff'))
        self.assertEqual(trace(entries, banks)[0], len(packets))

    def test_browser_top_c_and_native_pitch_limit(self):
        self.js("""
            import assert from 'node:assert/strict';
            const p = song(false);
            p.patterns[0][0][0] = [96, 0, 9, 1];
            const restored = validate(JSON.parse(JSON.stringify(p)));
            assert.equal(restored.patterns[0][0][0][0], 96);
            const data = packets(restored);
            const hz = 440 * 2 ** ((96 - 69) / 12);
            assert.equal(data[0] + 256*data[2], Math.round(CLOCK/(2*hz) - 7));
            assert.ok(makeXex(restored, player).size > 0);
            for (const pitch of [23, 96.5, 97]) {
                p.patterns[0][0][0][0] = pitch;
                assert.throws(() => validate(p), /Invalid/);
            }
            const native = new Uint8Array(1542);
            native.set([86, 48, 51, 53, 24, 1, 95, 10]);  // V035, B6
            readNative(native);
            native[6] = 96;
            assert.throws(() => readNative(native), /Invalid note/);
        """)

    def test_note_timing_and_limits(self):
        self.js("""
            import assert from 'node:assert/strict';
            const p = song(false);
            p.bpm = 120;
            p.patterns[0][0][0] = [69,0,9,2];
            p.patterns[0][1][5] = [69,0,6,1];
            const data = packets(p);
            assert.equal(data.length, Math.round(2*RATE)*18);
            assert.equal(data[0]+256*data[2], Math.round(CLOCK/880)-7);
            assert.equal(data[3], 0xa9);
            assert.equal(data[8], 0x50);
            assert.equal(data[17], 0x50);
            assert.equal(data[16], 0);
            assert.equal(data[tickAt(1,120)*18+16], 0xa6);
            assert.equal(data[tickAt(2,120)*18+3], 0);
            p.order = Array(151).fill(0);
            assert.throws(() => packets(p), /5 minutes/);
            p.order = [2];
            assert.throws(() => validate(p), /Invalid/);
            assert.throws(() => pack(Uint8Array.from({length: 18*15000}, (_,i) => i)), /banks/);
        """)


class XeMemory(list):
    """Minimal 130XE CPU bank window for testing CIO and PORTB restoration."""

    def __init__(self):
        super().__init__([0] * 65536)
        self[0xd301] = 255
        self.banks = [bytearray(0x4000) for _ in range(4)]

    def __getitem__(self, address):
        if isinstance(address, int) and 0x4000 <= address < 0x8000:
            port = super().__getitem__(0xd301)
            if not port & 16:
                return self.banks[port >> 2 & 3][address - 0x4000]
        return super().__getitem__(address)

    def __setitem__(self, address, value):
        if isinstance(address, int) and 0x4000 <= address < 0x8000:
            port = super().__getitem__(0xd301)
            if not port & 16:
                self.banks[port >> 2 & 3][address - 0x4000] = value
                return
        super().__setitem__(address, value)


class NativeTrackerTests(unittest.TestCase):
    js = TrackerTests.js
    PROJECT = 0x4400
    ORDER = 6 + 16 * 192
    WAVES = ORDER + 192
    SHAPES = WAVES + 64
    TEMPO = SHAPES + 256
    SIZE = TEMPO + 3 + 16 * 192

    @classmethod
    def setUpClass(cls):
        for env, default in [('CA65', 'ca65'), ('LD65', 'ld65')]:
            if not shutil.which(os.environ.get(env, default)):
                raise unittest.SkipTest('cc65 required for the native tracker build')
        cls.xex = build_native()

    def setUp(self):
        self.boot()

    def boot(self, memory=None):
        self.mpu = MPU(memory=memory)
        self.mem = self.mpu.memory
        for start, end, data in segments(self.xex):
            self.mem[start:end+1] = data
        self.mpu.pc = self.mem[0x2e0] | self.mem[0x2e1] << 8
        # Stub the OS VBI tail (restore Y, X, A and return from NMI).
        self.mem[0x222:0x224] = [0x00, 0xf0]
        self.mem[0xf000:0xf006] = [0x68, 0xa8, 0x68, 0xaa, 0x68, 0x40]
        self.mem[0x350] = 255
        self.files = {}
        self.path = b'D1:TRACKER.ANT'
        self.open_errors = {}
        self.directory_records = []
        self.write_error = None
        self.close_error = False
        self.corrupt_read = None
        self.rename_failures = set()
        self.fail_delete = False
        self.filenames = []
        self.run_cpu(105000 if memory is not None else 65000)

    @property
    def disk(self):
        return self.files[self.path]

    @disk.setter
    def disk(self, value):
        self.files[self.path] = value

    def run_cpu(self, count):
        for _ in range(count):
            if self.mpu.pc == 0xe45c:  # SETVBV
                self.assertEqual(self.mpu.a, 6)
                self.mem[0x222:0x224] = [self.mpu.y, self.mpu.x]
                self.mpu.pc = self.mpu.stPopWord() + 1
                continue
            if self.mpu.pc != 0xe456:
                self.mpu.step()
                continue
            # Emulate Atari DOS byte transfers, including a short second read.
            if isinstance(self.mem, XeMemory):
                self.assertEqual(self.mem[0xd301], 255)
            command = self.mem[0x352]
            addr = self.mem[0x354] | self.mem[0x355] << 8
            size = self.mem[0x358] | self.mem[0x359] << 8
            self.mpu.y = 1
            if command == 3:
                self.offset = 0
                self.assertEqual(self.mem[0x350], 255)
                self.mem[0x350] = 15  # even a failed OPEN can claim the IOCB
                self.path = bytes(self.mem[addr:addr+20]).split(b"\x9b")[0]
                self.filenames.append(self.path)
                if self.path in self.open_errors:
                    self.mpu.y = self.open_errors[self.path]
                elif self.mem[0x35a] == 6:
                    self.assertEqual(self.path, b'D1:*.*')
                elif self.mem[0x35a] == 8:
                    self.assertTrue(self.path.endswith((b'.ANT', b'.TMP')))
                    self.assertNotIn(self.path, self.files, 'write-open would truncate an existing file')
                    self.disk = b''
                elif self.path not in self.files:
                    self.mpu.y = 170
            elif command in (32, 33):
                self.assertEqual(self.mem[0x350], 255)
                spec = bytes(self.mem[addr:addr+29]).split(b"\x9b")[0]
                if command == 32:
                    old, name = spec.split(b',')
                    new = b'D1:' + name
                    if (old, new) in self.rename_failures or old not in self.files:
                        self.mpu.y = 144
                    else:
                        self.assertNotIn(new, self.files)
                        self.files[new] = self.files.pop(old)
                        self.path = new
                elif self.fail_delete or spec not in self.files:
                    self.mpu.y = 144
                else:
                    del self.files[spec]
            elif command == 12:
                if self.close_error and self.mem[0x35a] == 8:
                    self.mpu.y = 162
                self.mem[0x350] = 255
            elif command == 11:
                if self.write_error is not None:
                    self.mpu.y = self.write_error
                else:
                    self.disk = self.disk[:self.offset] + bytes(self.mem[addr:addr+size])
                    self.offset += size
            elif command == 5:
                self.assertEqual(self.path, b'D1:*.*')
                if self.offset == len(self.directory_records):
                    self.mpu.y = 136
                else:
                    record = self.directory_records[self.offset]
                    self.assertLessEqual(len(record), size)
                    self.mem[addr:addr+len(record)] = record
                    self.offset += 1
            elif command == 7:
                data = self.disk[self.offset:self.offset+size]
                if self.corrupt_read is not None and self.offset <= self.corrupt_read < self.offset+len(data):
                    data = bytearray(data)
                    data[self.corrupt_read - self.offset] ^= 1
                self.mem[addr:addr+len(data)] = data
                self.offset += len(data)
                if len(data) < size:
                    self.mpu.y = 136
                elif self.offset == len(self.disk):
                    self.mpu.y = 3  # successful final read on Atari800
            self.mpu.pc = self.mpu.stPopWord() + 1

    def interrupt(self, tick):
        """Enter the same DLI or immediate VBI vector used by the Atari OS."""
        m = self.mpu
        phase = tick % 4
        self.assertEqual(self.mem[0xd40e], 0xc0)
        self.mem[0xd40b] = (9, 48, 87, 126)[phase]
        vector = 0x222 if phase == 3 else 0x200
        registers = m.pc, m.sp, m.a, m.x, m.y
        before = m.processorCycles
        m.stPushWord(m.pc)
        m.stPush(m.p)
        m.p |= m.INTERRUPT
        if phase == 3:
            for reg in (m.a, m.x, m.y):
                m.stPush(reg)
        m.pc = self.mem[vector] + 256*self.mem[vector+1]
        while m.sp != registers[1]:
            m.step()
            if m.processorCycles - before > 5500:
                self.fail('Audio interrupt failed to return within its CPU budget')
        self.assertEqual((m.pc, m.sp, m.a, m.x, m.y), registers)
        return m.processorCycles - before

    def keys(self, *codes):
        for code in codes:
            self.mem[0x2fc] = code
            budget = 160000 if code in (0x2b, 0x0c) else 6200
            if code in (0x6a, 0x90, 0x96, 0xa5, 0x46, 0x4e, 0x4b, 0x78):
                budget = 16000  # staged block edit
            if code == 0x7a:
                budget = 180000  # scan all 160 patterns in the worst case
            if code == 0x95:
                budget = 100000  # directory scan and render
            if isinstance(self.mem, XeMemory) and code in (0x2b, 0x0c):
                budget = 640000
            self.run_cpu(budget)
            self.assertEqual(self.mem[0x2fc], 255)

    def project(self):
        return bytes(self.mem[self.PROJECT:self.PROJECT+self.SIZE])

    def test_antic_panels_and_selection(self):
        self.assertEqual(self.mem[0x2f4], 0x20)
        self.assertEqual(bytes(self.mem[0x2000:0x2400]), ui.font())
        for base, page in zip((0x3000, 0x3400, 0x3800, 0x3c00), ui.screens()):
            self.assertEqual(len(page), 1000)
            self.assertEqual(bytes(self.mem[base+960:base+1000]), page[960:])
        # LMS instructions switch the title, editor panel and footer together.
        dl = self.mem[0x230] + 256*self.mem[0x231]
        for key, base in [(0x2f, 0x3400), (0x2a, 0x3800), (0x26, 0x3c00),
                          (0x26, 0x3800), (0x2e, 0x3000)]:
            self.keys(key)
            addresses = []
            pc = dl
            while self.mem[pc] != 0x41:
                self.assertLess(pc, dl+64)
                if self.mem[pc] & 0x7f == 0x44:
                    addresses.append(self.mem[pc+1] + self.mem[pc+2]*256)
                pc += 3 if self.mem[pc] & 64 else 1
            self.assertEqual(addresses, [base, 0x3028, base+120, base+800, 0x3000+920])
            self.assertEqual(dl // 1024, (pc+2) // 1024)
        self.keys(0x3e, 0x0e, 0x8e, 0x8e)  # C sharp, tie, cursor on note
        self.run_cpu(24000)
        note = 0x3000 + 4*40 + 3
        self.assertEqual(self.mem[note:note+5], list(map(ui.cap, 'C#30A')))
        self.assertEqual(self.mem[note+40:note+45], [0, ui.RULE, ui.RULE, ui.RULE, 0])
        self.assertEqual(self.mem[note+80:note+85], [0, 0, ui.DOT, 0, 0])

    def test_instrument_graph_tracks_field_and_level(self):
        self.keys(0x2a, *([0x8f]*4), 0x86)
        self.run_cpu(24000)
        graph = 0x3800 + 6*40 + 21
        self.assertEqual(self.mem[graph], ui.DOT | ui.BRIGHT)
        self.assertEqual(self.mem[graph+40], ui.BAR | ui.BRIGHT)
        self.assertEqual(self.mem[graph+2], ui.LEVEL+3)
        self.keys(0x8f, 0x8f)
        self.run_cpu(24000)
        self.assertEqual(self.mem[graph], ui.DOT)
        self.assertEqual(self.mem[graph+2], (ui.LEVEL+3) | ui.BRIGHT)

    def current_file(self):
        self.run_cpu(18000)
        return bytes(c + 32 for c in self.mem[0x3000+945:0x3000+960]).rstrip()

    def test_directory_picker_filters_scrolls_and_keeps_save_confirmation(self):
        original = self.project()
        self.files[b'D1:LEGACY.V35'] = original
        self.files[b'D1:LAST.ANT'] = original
        self.directory_records = [
            b'  PLAYER  XEX 063\x9b',
            b' :FOLDER  ANT 004\x9b',
            b'  SHORT\x9b',
            b'* LEGACY  V35 023\x9b',
            *[f'  SONG{i:02}  ANT 023'.encode() + b'\x9b' for i in range(16)],
            b'  LAST    ANT 023\x9b',
            b'999 FREE SECTORS\x9b',
        ]
        self.keys(0x80, 0x95)
        self.assertEqual(self.mem[0x350], 255)
        self.keys(0x0c)
        self.assertEqual(self.current_file(), b'D1:LEGACY.V35')

        self.keys(0x80, 0x95, *([0x8f] * 19), 0x0c)
        self.assertEqual(self.current_file(), b'D1:LAST.ANT')

        self.keys(0xbe, 0x95, *([0x8f] * 19), 0x0c)
        self.assertEqual(self.filenames[-1], b'D1:*.*')
        self.keys(0x0c)
        self.assertEqual(self.filenames[-1], b'D1:LAST.ANT')
        self.keys(0x23)  # decline overwrite
        self.assertEqual(self.files[b'D1:LAST.ANT'], original)

    def test_directory_picker_keeps_antic_in_base_ram(self):
        self.boot(XeMemory())
        self.keys(0x36)  # Previous pattern from 0 wraps to XE pattern 159.
        self.assertEqual(self.mem[0x2400], 159)
        self.directory_records = [b'  ORBIT   ANT 023\x9b']
        self.keys(0x80, 0x95)
        display_list = self.mem[0x230] | self.mem[0x231] << 8
        self.assertEqual(self.mem[display_list + 5], 0x60)
        for _ in range(5000):
            self.mpu.step()
            self.assertEqual(self.mem[0xd301], 0xff, 'XE bank mapped during file picker')
        self.keys(0x1c, 0x1c)
        self.assertEqual(self.mem[display_list + 5], 0x30)
        self.assertEqual(self.mem[0x2400], 159)

    def test_directory_failure_returns_to_typed_filename(self):
        original = self.project()
        self.files[b'D1:ONLY.ANT'] = original
        self.open_errors[b'D1:*.*'] = 146  # directory mode unavailable
        self.keys(0x80, 0x95)
        self.assertEqual(self.mem[0x350], 255)
        self.keys(0x1c, 0x08, 0x23, 0x00, 0x2b, 0x0c)  # Esc, ONLY, Return
        self.assertEqual(self.current_file(), b'D1:ONLY.ANT')
        self.assertEqual(self.project(), original)

    def test_custom_name_editing_and_overwrite(self):
        # Ignore a leading digit, accept shifted A, backspace B, enforce 8.3.
        self.keys(0x17, 0xbe, 0x1e, 0x7f, 0x15, 0x34, *([0x1f]*7), 0x12, 0x0c)
        path = b'D1:A1111111.ANT'
        self.assertEqual(self.filenames, [path, path, path])
        original = self.files[path]
        self.assertEqual(self.current_file(), path)
        self.keys(0x16, 0xbe, 0x12, 0x1c)  # cancel Save As
        self.assertEqual(self.current_file(), path)
        self.assertNotEqual(self.project(), original)
        self.keys(0xbe, 0x0c, 0xab, 0x23)  # Ctrl+Y must not confirm
        self.assertEqual(self.files[path], original)
        self.keys(0xbe, 0x0c, 0x2b)
        self.assertEqual(self.files[path], self.project())
        self.assertNotEqual(self.files[path], original)
        self.keys(0xbe, 0x12, 0x34, 0x0c, 0x15, 0x22, 0x3f, 0x23, 0x2d, 0x0c)
        self.assertEqual(self.current_file(), b'D1:B.ANT')
        self.assertEqual(self.disk, self.files[path])

    def test_legacy_filename_fallback_and_migration(self):
        legacy, modern = b'D1:Z.V35', b'D1:Z.ANT'
        old = projects()['TRACKER1.ANT']
        self.files[legacy] = old
        self.keys(0x80, 0x17, 0x0c)
        self.assertEqual(self.filenames, [modern, legacy])
        self.assertEqual(self.current_file(), legacy)
        self.assertEqual(self.project(), old)
        self.keys(0xbe, 0x0c)
        self.assertEqual(self.current_file(), modern)
        self.assertEqual(self.files[modern], old)
        self.files[modern] = old + b'x'
        self.keys(0x17)
        edited = self.project()
        self.assertNotEqual(edited, old)
        self.keys(0x80, 0x0c, 0x2b)
        self.assertEqual(self.filenames[-1], modern)
        self.assertEqual(self.project(), edited)
        self.keys(0x80, 0x2c, 0x0c, 0x2b)
        self.assertEqual(self.filenames[-1], legacy)
        self.assertEqual(self.project(), old)
        self.assertEqual(self.files[legacy], old)

    def test_disk_full_during_overwrite_allows_save_as(self):
        self.keys(0x17, 0xbe, 0x0c)  # save a note to TRACKER.ANT
        self.keys(0x16, 0xbe, 0x0c)  # add a note and request overwrite
        edited = self.project()
        self.assertNotEqual(self.disk, edited)
        original = self.disk
        self.write_error = 162  # CIO disk full after write-open
        self.keys(0x2b)
        self.assertEqual(self.mem[0x2400+11], 5)  # DISK ERROR
        self.assertNotEqual(self.mem[0x2400+70], 0)  # still dirty
        self.assertEqual(self.project(), edited)
        self.assertEqual(self.files, {b'D1:TRACKER.ANT': original})
        self.write_error = None
        self.keys(0xbe, 0x3f, 0x0c)
        self.assertEqual(self.files[b'D1:A.ANT'], edited)
        self.assertEqual(self.mem[0x2400+70], 0)

    def test_verified_replace_and_rename_recovery(self):
        ant, tmp, bak = (b'D1:TRACKER.' + ext for ext in (b'ANT', b'TMP', b'BAK'))
        self.keys(0x17, 0xbe, 0x0c)
        old = self.disk
        self.keys(0x16)
        new = self.project()
        for attr, error in [('close_error', True), ('corrupt_read', self.SIZE-1),
                            ('rename_failures', {(ant, bak)}), ('rename_failures', {(tmp, ant)})]:
            with self.subTest(attr=attr, error=error):
                default = getattr(self, attr)
                setattr(self, attr, error)
                self.keys(0xbe, 0x0c, 0x2b)
                self.assertEqual(self.files, {ant: old})
                self.assertEqual(self.mem[0x240b], 5)
                self.assertEqual(self.project(), new)
                self.assertTrue(self.mem[0x2446])
                setattr(self, attr, default)
        for collision in [tmp, bak]:
            self.files[collision] = b'keep this file'
            self.keys(0xbe, 0x0c, 0x2b)
            self.assertEqual(self.mem[0x240b], 19)
            self.assertEqual(self.files.pop(collision), b'keep this file')
            self.assertEqual(self.files[ant], old)
        self.rename_failures = {(tmp, ant), (bak, ant)}
        self.keys(0xbe, 0x0c, 0x2b)
        self.assertEqual(self.files, {bak: old, tmp: new})
        self.assertEqual(self.mem[0x240b], 18)
        self.assertTrue(self.mem[0x2446])
        self.assertEqual(self.project(), new)
        self.files = {ant: old}
        self.rename_failures.clear()
        self.fail_delete = True
        self.keys(0xbe, 0x0c, 0x2b)
        self.assertEqual(self.mem[0x240b], 20)
        self.assertEqual(self.files, {ant: new, bak: old})
        self.assertFalse(self.mem[0x2446])

    def test_load_disables_stereo_link_only_on_success(self):
        self.disk = projects()['TRACKER1.ANT']
        other = self.disk[12:14]
        self.keys(0x2c, 0x80, 0x15, 0x0c)  # missing B
        self.assertEqual(self.mem[0x2425], 1)
        self.keys(0x80, 0x0c, 0x16)
        self.assertEqual(self.mem[0x2425], 0)
        self.assertEqual(self.project()[6], 50)
        self.assertEqual(self.project()[12:14], other)

    def test_capacity_follows_undo_redo_and_saved_order(self):
        self.boot(XeMemory())
        self.keys(0x77, 0x77, 0x17, 0x97, 0xbe, 0x0c)
        small = self.disk
        self.assertEqual(len(small), self.SIZE)
        self.assertEqual(small[self.TEMPO+2], 32)
        self.keys(0xab, 0xbe, 0x0c, 0x2b)
        large = self.disk
        self.assertEqual((len(large), large[self.SIZE]), (31241, 48))
        # An unused high pattern still matters after later order edits.
        self.keys(0x2f, 0x7f, 0x97)
        self.assertEqual(self.project()[self.TEMPO+2], 160)
        self.keys(0x97, 0x2f, 0x7f)
        self.assertEqual(self.project()[self.ORDER], 32)
        self.keys(0x97)
        self.assertEqual(self.project(), small)
        self.keys(0xab)
        self.assertEqual(self.project()[self.TEMPO+2], 160)
        self.assertEqual(self.project()[self.ORDER], 32)
        self.keys(0x97, 0x2e, 0x1f, 0x17, 0xab)
        self.assertEqual(self.project()[self.TEMPO+2], 32)

    def test_verify_last_xe_byte_before_replacing(self):
        self.boot(XeMemory())
        self.keys(0x36, 0x17, 0xbe, 0x0c)
        old = self.disk
        self.corrupt_read = len(old)-1
        self.keys(0x16, 0xbe, 0x0c, 0x2b)
        self.assertEqual(self.files, {b'D1:TRACKER.ANT': old})
        self.assertEqual(self.mem[0x240b], 5)
        self.assertTrue(self.mem[0x2446])
        # Wait for the next keyboard poll. Drawing an XE pattern can
        # temporarily map a bank after the failed save has returned.
        for _ in range(2000):
            if self.mem[self.mpu.pc:self.mpu.pc+3] == [0xad, 0xfc, 0x02]:  # LDA CH
                break
            self.run_cpu(1)
        else:
            self.fail('Editor did not return to the keyboard poll')
        self.assertEqual(self.mem[0xd301], 255)

    def test_disk_errors_keep_active_name_and_project(self):
        self.keys(0x17, 0xbe, 0x3f, 0x0c)
        original = self.project()
        self.filenames.clear()
        path = b'D1:B.ANT'
        self.open_errors[path] = 144  # device error, never try a write or .V35
        self.keys(0xbe, 0x15, 0x0c, 0x80, 0x15, 0x0c)
        self.assertEqual(self.filenames, [path, path])
        self.assertEqual(self.current_file(), b'D1:A.ANT')
        self.keys(0x80, 0x12, 0x0c)
        self.assertEqual(self.filenames[-2:], [b'D1:C.ANT', b'D1:C.V35'])
        self.assertEqual(self.current_file(), b'D1:A.ANT')
        self.assertEqual(self.project(), original)
        self.assertEqual(self.files, {b'D1:A.ANT': original})

    def test_legacy_and_invalid_loads(self):
        self.keys(0x17, 0xbe, 0x0c)
        original = self.disk
        for bad in (original[:-1], original + bytes(1), bytes(1542), original[:self.ORDER] + bytes([32]) +
                    original[self.ORDER+1:], original[:self.TEMPO-1] + bytes([25]) + original[self.TEMPO:]):
            self.disk = bad
            self.keys(0x80, 0x0c)
            self.assertEqual(self.project(), original)
        self.disk = b'V035' + original[4:1542]
        self.keys(0x8e, 0x34, 0x80, 0x0c, 0x2b)
        self.assertEqual(self.project(), original)
        self.assertEqual(self.compile(self.disk), self.compile(original))

    def test_migrate_v036_and_cancel_dirty_load(self):
        self.keys(0xba, 0x0c, 0x2a, 0x87, 0xbe, 0x0c)
        original = self.disk
        self.disk = b'V036' + original[4:self.ORDER+48] + original[self.WAVES:self.TEMPO]
        self.keys(0x87, 0x80, 0x0c, 0x23)
        self.assertNotEqual(self.project(), original)
        self.keys(0x80, 0x0c, 0x2b)
        self.assertEqual(self.project(), original)
        self.assertEqual(self.compile(self.disk), self.compile(original))

    def test_clone_protects_hidden_assignments_and_unarranged_music(self):
        self.keys(0xba, 0x0c, 0x37, 0x92)  # demo, copy pattern 01
        self.mem[self.PROJECT + 3593 + 191] = 4  # unassigned 10 has data
        original = self.project()
        self.keys(0x2f, 0x8f, 0x8f, 0x7a)
        clone = bytearray(original)
        clone[self.ORDER+2] = 17  # hidden entries still name 00..0F
        clone[3785:3977] = original[6:198]
        self.assertEqual(self.project(), clone)
        self.assertEqual((self.mem[0x2400], self.mem[0x2426]), (17, 0))
        self.assertEqual(self.compile(clone), self.compile(original))
        self.keys(0x97)
        self.assertEqual(self.project(), original)
        self.assertEqual(self.mem[0x2400], 0)
        self.keys(0xab)
        self.assertEqual(self.project(), clone)
        self.keys(0x90)  # clipboard still has pattern 01
        self.assertEqual(self.project()[3785:3977], original[198:390])
        self.keys(0x97, 0x97)
        self.assertEqual(self.project(), original)

    def test_clone_capacity_and_full_bank(self):
        self.mem[self.PROJECT+6:self.PROJECT+8] = [48, 10]
        self.mem[self.PROJECT+self.ORDER:self.PROJECT+self.ORDER+32] = range(32)
        original = self.project()
        self.keys(0x2f, 0x7a)
        self.assertEqual(self.mem[0x240b], 21)
        self.assertEqual(self.project(), original)
        self.assertEqual((self.mem[0x2446], self.mem[0x244a]), (0, 0))
        self.boot(XeMemory())
        self.mem[self.PROJECT:self.PROJECT+self.SIZE] = original
        self.keys(0x2f, 0x21, 0x7a)
        self.assertEqual(self.mem[0x2445], 0)
        self.assertEqual(self.project()[self.TEMPO+2], 160)
        self.assertEqual(self.project()[self.ORDER], 32)
        self.assertEqual(self.mem.banks[0][:192], original[6:198])
        self.keys(0x97)
        self.assertEqual(self.project(), original)
        self.assertEqual(self.mem.banks[0][:192], bytes(192))
        self.keys(0xab, 0xbe, 0x0c)
        self.assertEqual(self.disk[6665:6857], original[6:198])
        self.assertEqual(self.disk[self.ORDER], 32)
        self.assertEqual(len(self.disk), 31241)

    def test_clone_between_xe_banks_and_reused_history(self):
        self.boot(XeMemory())
        self.mem[self.PROJECT+self.TEMPO+2] = 160
        self.mem[self.PROJECT+self.ORDER:self.PROJECT+self.ORDER+97] = [32, *range(96)]
        self.mem.banks[0][190:192] = bytes([48, 10])
        self.keys(0x2f, 0x7a)
        self.assertEqual(self.mem.banks[1][:192], self.mem.banks[0][:192])
        self.assertEqual(self.project()[self.ORDER], 96)
        self.keys(0x97, 0xab)
        self.assertEqual(self.mem.banks[1][190:192], bytes([48, 10]))
        self.keys(*([0x17]*8), *([0x97]*8), *([0xab]*8))
        self.assertEqual(self.project()[self.ORDER], 96)

    def test_block_cut_mix_and_paste_in_both_directions(self):
        m = self.mem
        m[self.PROJECT+6:self.PROJECT+10] = [48, 0x3a, 0, 0]
        m[self.PROJECT+18:self.PROJECT+22] = [1, 0, 53, 0x25]
        m[self.PROJECT+198+2:self.PROJECT+198+4] = [60, 0x76]
        original = self.project()
        self.keys(0x21, 0x87, 0x8f, 0x55, 0x86, 0x8e)  # mark backwards
        self.run_cpu(24000)
        self.assertEqual(m[0x2445], 0)
        self.assertEqual(m[0x3000+4*40+11], ui.char('.') | ui.BRIGHT)
        self.assertEqual(m[0x3000+5*40+9], ui.char('F') | ui.BRIGHT)
        self.keys(0x96)  # Ctrl+X
        self.assertEqual(self.project()[6:22], bytes(16))
        self.keys(0x97)
        self.assertEqual(self.project(), original)
        self.keys(0x37, 0xa5)
        mixed = bytearray(original)
        mixed[198:200] = original[6:8]
        mixed[210:214] = original[18:22]
        self.assertEqual(self.project(), mixed)
        self.keys(0x90)
        mixed[200:202] = bytes(2)
        self.assertEqual(self.project(), mixed)
        self.keys(0x97, 0x97)
        self.assertEqual(self.project(), original)
        self.keys(0x8e, 0x90)  # too tall at row F
        self.assertEqual(m[0x240b], 23)
        self.keys(0x8f, 0x86, 0x90)  # too wide at R3
        self.assertEqual(m[0x240b], 23)
        self.assertEqual(self.project(), original)
        self.assertEqual(m[0x244b], 2)
        self.keys(0x86, 0x8e, 0x8e, 0x90)  # exactly fits R2..R3 E..F
        self.assertEqual(self.project()[374:378], original[6:10])
        self.assertEqual(self.project()[386:390], original[18:22])

    def test_block_rejects_pitch_and_volume_overflow_atomically(self):
        m = self.mem
        m[self.PROJECT+6:self.PROJECT+12] = [48, 0x4a, 95, 0x1f, 55, 0x65]
        m[self.PROJECT+18:self.PROJECT+22] = [1, 0, 0, 0]
        original = self.project()
        self.keys(0x55, 0x87, 0x8f, 0x46)
        self.assertEqual(m[0x240b], 16)
        self.keys(0x4b)
        self.assertEqual(m[0x240b], 24)
        self.assertEqual(self.project(), original)
        self.assertEqual((m[0x2446], m[0x244a]), (0, 0))
        self.keys(0x78, 0x4e)
        self.assertEqual(self.project()[6:12], bytes([47, 0x49, 94, 0x1e, 55, 0x65]))
        self.assertEqual(self.project()[18:22], original[18:22])
        self.keys(0x97, 0x97, 0x46, 0x4b)
        self.assertEqual(self.project(), original)
        self.assertEqual(m[0x244b], 2)
        self.keys(0x86, 0x8e, 0x55, 0x87, 0x1c, 0x78)
        self.assertEqual(self.project()[6:10], bytes([48, 0x4a, 95, 0x1e]))

    def test_block_survives_load_and_empty_operations_keep_xl_capacity(self):
        self.boot(XeMemory())
        original = self.project()
        self.disk = original
        self.keys(0x36, 0x46, 0x78, 0x55, 0x96)
        self.assertEqual(self.project(), original)
        self.assertEqual(self.mem[0x2446], 0)
        self.keys(0x17, 0x0e, 0x8e, 0x55, 0x8e, 0x92, 0x80, 0x0c, 0x2b, 0x90)
        self.assertEqual(self.project()[6:20], bytes([48, 10]) + bytes(10) + bytes([1, 0]))
        self.keys(0x97)
        self.assertEqual(self.project(), original)

    def test_stereo_echo_preserves_ties_instruments_and_clipboard(self):
        for voice in range(6):
            with self.subTest(voice=voice):
                self.boot()
                offset = 6+2*voice
                for index, pair in enumerate(([60, 0x7f], [1, 0], [0, 0], [51, 0xf2])):
                    start = self.PROJECT+offset+12*index
                    self.mem[start:start+2] = pair
                original = self.project()
                self.keys(*([0x87]*voice), 0x92, 0x55, 0x8f, 0x8f, 0x8f, 0xa8, 0x6a)
                answer = bytearray(original)
                for index, pair in enumerate(([60, 0x7c], [1, 0], [0, 0], [51, 0xf1])):
                    start = 6+2*((voice+3)%6)+12*(index+2)
                    answer[start:start+2] = bytes(pair)
                self.assertEqual(self.project(), answer)
                self.assertEqual(bytes(self.mem[0x2500:0x25c0]), original[6:198])
                self.assertEqual(self.mem[0x244a], 1)
                self.keys(0x97)
                self.assertEqual(self.project(), original)
                self.keys(0xab)
                self.assertEqual(self.project(), answer)

    def test_stereo_echo_rejects_collision_overrun_and_detached_ties(self):
        m = self.mem
        m[self.PROJECT+6:self.PROJECT+8] = [48, 10]
        m[self.PROJECT+18:self.PROJECT+20] = [1, 0]
        self.keys(0x6a)
        self.assertEqual(m[0x240b], 26)
        self.keys(0x55, 0x8f, 0x87, 0x6a)
        self.assertEqual(m[0x240b], 26)  # two voices
        self.keys(0x86)
        for offset, note in [(36, 55), (48, 1)]:
            m[self.PROJECT+offset:self.PROJECT+offset+2] = [note, 8]
            before = self.project()
            self.keys(0x6a)
            self.assertEqual(m[0x240b], 27)
            self.assertEqual(self.project(), before)
            m[self.PROJECT+offset:self.PROJECT+offset+2] = [0, 0]
        self.keys(0x1c, 0x55, 0x6a)
        self.assertEqual(m[0x240b], 26)  # begins with tie
        self.keys(0x1c, 0x8e, 0x55, 0x8e, 0x6a)
        self.assertEqual(m[0x240b], 23)  # reaches past row F
        self.assertEqual((m[0x2446], m[0x244a]), (0, 0))
        self.keys(0xa8, 0xa8, 0xa8, 0xa8, 0x6a)  # STEP 0 doubles in place
        self.assertEqual(self.project()[12:14], bytes([48, 7]))
        self.assertEqual(self.project()[24:26], bytes([1, 0]))

    def test_rehearsal_range_wrap_cancel_and_shorten(self):
        self.keys(0xba, 0x0c, 0x2f, 0x8f, 0x40, 0x8f, 0x40)
        original = self.project()
        self.run_cpu(24000)
        self.assertEqual(bytes(v + 32 for v in self.mem[0x339b:0x33a8]), b'LOOP  002-003')
        def next_position():
            self.mem[0x2408:0x240a] = [15, 23]
            self.interrupt(1)
            self.interrupt(2)
            self.run_cpu(6200)
            return self.mem[0x2428]
        self.assertEqual([next_position() for _ in range(4)], [2, 1, 2, 1])
        self.assertEqual(self.project(), original)
        self.keys(0x1c)
        self.assertEqual([next_position(), next_position()], [2, 3])
        self.keys(0x21, 0x8e, 0x8e, 0x40, 0x8f, 0x40, 0x00)  # L shortens to 2
        self.assertEqual(next_position(), 0)
        self.keys(0x97)
        self.assertEqual([next_position() for _ in range(3)], [1, 2, 3])
        self.keys(0x21, 0x40, 0x40, 0x21, 0x21)
        self.assertEqual([next_position(), next_position()], [1, 2])
        self.assertEqual(self.project(), original)

    def test_lane_operations_and_undo(self):
        self.keys(0xa8, 0x17, 0x16, 0x52, 0x87, 0x50, 0x46)
        self.assertEqual(self.project()[6:34:12], bytes([48, 0, 50]))
        self.assertEqual(self.project()[8:36:12], bytes([49, 0, 51]))
        self.keys(0x97, 0xab, *([0x8e]*4), 0x85)
        self.assertEqual(self.project()[8:48:12], bytes([0, 49, 0, 51]))
        self.keys(0x81, 0x97, 0x97)
        self.assertEqual(self.project()[8:36:12], bytes([49, 0, 51]))
        self.keys(0x4e, 0xab)  # a new edit discards redo
        self.assertEqual(self.project()[8:36:12], bytes([48, 0, 50]))

    def test_undo_across_views_and_history_wrap(self):
        self.keys(*([0x17]*10), *([0x97]*9))
        self.assertEqual(self.project()[6:198:12], bytes([48, 48] + [0]*14))
        self.keys(*([0xab]*8))
        notes = self.project()
        self.keys(0x2a, 0x87, 0x2f, 0x3f, 0x15, 0x3e)
        changed = self.project()
        self.assertEqual(changed[self.TEMPO:self.TEMPO+3], bytes([128, 1, 32]))
        self.keys(*([0x97]*4))
        self.assertEqual(self.project(), notes)
        self.keys(*([0xab]*4))
        self.assertEqual(self.project(), changed)

    def test_interrupted_xe_pattern_swap_is_atomic(self):
        self.boot(XeMemory())
        m = self.mem
        # Copy C-3 at volume A, then loop D-3 at volume 9 in pattern 159.
        self.keys(0x17, 0x92, 0x36, 0x8e, 0x38, 0x16, 0x0a)
        bank = m.banks[1]
        start = 63*192
        self.assertEqual(bank[start:start+2], bytes([50, 9]))
        for key, new, old_volume in [(0x90, 48, 9), (0x97, 50, 10), (0xab, 48, 9)]:
            # Interrupt exactly between writing the note and its timbre.
            m[0x2fc] = key
            for _ in range(10000):
                self.mpu.step()
                if bank[start] == new:
                    break
            self.assertEqual(bank[start:start+2], bytes([new, old_volume]))
            self.assertEqual(m[0xd301], 0xe7)
            editor_state = m[0x80:0x88], m[0xd301]
            m[0x2408:0x240a] = [15, 23]  # next render latches row zero
            self.interrupt(3)
            self.interrupt(0)
            self.assertEqual((m[0x80:0x88], m[0xd301]), editor_state)
            self.assertEqual(m[0xd203], 0xa0 | old_volume)
            self.run_cpu(10000)
            self.assertEqual(bank[start+1], 19 - old_volume)
            m[0x2408:0x240a] = [15, 23]
            self.interrupt(1)
            self.interrupt(2)
            self.assertEqual(m[0xd203], 0xa0 | (19 - old_volume))

    def test_interrupt_during_patch_paste_uses_old_wave(self):
        # Copy the noise instrument into the currently sounding pure tone.
        self.keys(0x17, 0x0a, 0x2a, 0x0d, 0x0d, 0x92, 0x4d, 0x4d)
        self.mem[0x2fc] = 0x90
        for _ in range(5000):
            self.mpu.step()
            if self.mem[self.PROJECT+self.WAVES] == 1:
                break
        self.assertEqual(self.mem[self.PROJECT+self.WAVES], 1)
        self.interrupt(1)
        self.interrupt(2)
        self.assertEqual(self.mem[0xd203], 0xaa)
        self.run_cpu(5000)
        self.interrupt(3)
        self.interrupt(0)
        self.assertEqual(self.mem[0xd203] & 0xf0, 0x80)

    def test_interrupt_during_order_edit_uses_previous_order(self):
        self.keys(0x17, 0x2f, 0x21)
        self.mem[0x2fc] = 0x87  # change order entry 0 from pattern 0 to 1
        for _ in range(5000):
            self.mpu.step()
            if self.mem[self.PROJECT+self.ORDER] == 1:
                break
        self.assertEqual(self.mem[self.PROJECT+self.ORDER], 1)
        self.mem[0x2408:0x240a] = [15, 23]
        self.interrupt(3)
        self.interrupt(0)
        self.assertEqual(self.mem[0xd203], 0xaa)
        self.run_cpu(5000)
        self.mem[0x2408:0x240a] = [15, 23]
        self.interrupt(1)
        self.interrupt(2)
        self.assertEqual(self.mem[0xd203], 0)

    def test_tempo_limits_preserve_clean_state_and_redo(self):
        faster, slower = 0x2d, 0x2b
        for offset, limit, blocked, allowed, changed in (
                (self.TEMPO, 250, faster, slower, 249),
                (self.TEMPO, 40, slower, faster, 41),
                (4, 12, faster, slower, 13),
                (4, 75, slower, faster, 74)):
            with self.subTest(limit=limit):
                self.boot()
                self.mem[self.PROJECT + offset] = limit
                original = self.project()
                self.keys(0x2f, blocked)  # Song, then T or Y
                self.assertEqual(self.project(), original)
                self.assertEqual(self.mem[0x2446], 0)  # clean
                self.assertEqual(self.mem[0x244a], 0)  # no undo entry
                self.keys(allowed)
                self.assertEqual(self.project()[offset], changed)
                self.assertEqual(self.mem[0x2446], 1)
                self.keys(0x97, blocked)  # undo and try to cross the limit
                self.assertEqual(self.project(), original)
                self.assertEqual(self.mem[0x244b], 1)
                self.keys(0xab)  # redo the real edit
                self.assertEqual(self.project()[offset], changed)

    def test_song_starts_following_and_can_be_unlinked_during_playback(self):
        pattern, position, follow = 0x2400, 0x2427, 0x2445
        self.keys(0xba, 0x0c)  # built-in order 0, 1, 0, 2
        song = self.project()
        self.keys(0x37, 0x21)  # browse pattern 1, then play from the start
        self.assertEqual((self.mem[follow], self.mem[pattern]), (1, 0))

        def next_bar():
            self.mem[0x2408:0x240a] = [15, 23]  # final tick of row 15
            self.interrupt(1)
            self.interrupt(2)
            self.run_cpu(6200)

        next_bar()
        self.assertEqual((self.mem[position], self.mem[pattern]), (1, 1))
        self.keys(0x6e)  # Shift+W leaves the editor on bar 2
        next_bar()
        self.assertEqual((self.mem[follow], self.mem[position], self.mem[pattern]), (0, 1, 1))
        self.keys(0x61)  # Shift+Space restarts at the selected position
        self.assertEqual((self.mem[follow], self.mem[position]), (1, 1))
        next_bar()
        self.assertEqual((self.mem[position], self.mem[pattern]), (2, 0))
        self.keys(0x6e, 0x21, 0x0a)  # disable, stop, loop this pattern
        self.assertEqual(self.mem[follow], 0)
        self.keys(0x21, 0x21)  # stop the loop, start song again
        self.assertEqual((self.mem[follow], self.mem[position]), (1, 0))
        self.assertEqual(self.project(), song)

    def test_last_position_tempo_and_solo(self):
        self.keys(0x36, 0x2c, 0x17, 0x68, 0x2f, 0x8e, 0x7f, 0x15, 0x3e, 0x61)
        song = self.project()
        self.assertEqual((song[5], song[self.ORDER+191]), (192, 31))
        self.assertEqual(song[self.TEMPO+3+15*192], 48)
        for i in range(24):
            self.interrupt(i)
            self.run_cpu(1600)
            self.assertEqual((self.mem[0xd203], self.mem[0xd213]), (0xaa, 0))
        self.interrupt(24)
        self.run_cpu(1600)
        self.assertEqual(self.mem[0xd203], 0)

    def test_xe_bank_swap_and_failed_load(self):
        self.boot(XeMemory())
        self.keys(0x36, 0x17, 0x2f, 0x7f, 0xbe, 0x0c)
        original = self.disk
        self.assertEqual(len(original), 31241)
        self.assertEqual((original[self.ORDER], original[-192]), (159, 48))
        self.assertEqual(self.compile(original)[3], 0xaa)
        self.keys(0x2e, 0x8e, 0x16, 0x80, 0x0c, 0x2b)
        self.keys(0xbe, 0x0c, 0x2b)
        self.assertEqual(self.disk, original)
        # Fail only at the very last page, after overwriting the same
        # pattern in the inactive bank. Saving must still use the old pair.
        self.disk = original[:-192] + bytes([51]) + original[-191:-2] + bytes([4, 0])
        self.keys(0x80, 0x0c, 0xbe, 0x0c, 0x2b)
        self.assertEqual(self.disk, original)
        self.boot()
        self.disk = original
        self.keys(0x80, 0x0c)
        self.assertEqual(self.mem[0x2400+11], 15)
        self.assertEqual(self.project()[self.TEMPO+2], 32)

    def test_editable_example_and_file_slots(self):
        self.keys(0xba, 0x0c, 0x2f, 0x1f, 0xbe, 0x0c)
        self.assertEqual(self.disk[5], 4)
        self.assertEqual(self.disk[self.ORDER:self.ORDER+4], bytes([0, 1, 0, 2]))
        self.assertEqual(self.filenames[-1], b'D1:TRACKER1.ANT')
        self.keys(0x32, 0x0c, 0x17, 0xbe, 0x0c)
        self.assertEqual(self.disk[6], 48)
        self.assertEqual(self.filenames[-1], b'D1:TRACKER.ANT')

    def test_instrument_edit_and_preview(self):
        self.keys(0x2a, 0x87, 0x8f, 0x87, 0x17)  # E, noise, slow fade, audition
        self.assertEqual(self.mem[0xd203], 0x8a)
        self.assertEqual(self.project()[6], 0)
        self.keys(0x92, 0x4d, 0x90)  # copy instrument 0 to F
        self.keys(0x87, 0x2e, 0x17, 0x8e, 0x0d, 0x38, 0x3f)  # assign 0 instead of F
        project = self.project()
        self.assertEqual(project[6:8], bytes([48, 9]))
        self.assertEqual(project[self.WAVES+15], 1)
        self.assertEqual(project[self.WAVES+16], 1)
        self.assertEqual(project[self.WAVES+31], 2)

    def test_pattern_copy_and_order_edit(self):
        self.keys(0x17, 0x92, 0x37, 0x90, 0x8e, 0x16)  # copy 0 to 1, change C to D
        self.keys(0x2f, 0x3f, 0x87, 0x3f)  # Q, repeat, next pattern, repeat
        self.assertEqual(self.project()[self.ORDER:self.ORDER+3], bytes([0, 1, 1]))
        self.keys(0x34, 0x0c, 0x8e, 0x12)  # delete last, open position 2, replace D
        project = self.project()
        self.assertEqual(project[5], 2)
        self.assertEqual((project[6], project[198]), (48, 52))
        self.keys(0xa3, 0x2e)  # W cancels new song
        self.assertEqual(self.project(), project)
        self.keys(0xa3, 0x0c)
        self.assertEqual(self.project()[5:8], bytes([1, 0, 0]))

    def compile(self, project):
        setup = 'const project = Uint8Array.of(' + ','.join(map(str, project)) + ');'
        return self.js(setup + 'process.stdout.write(nativePackets(project));')

    def test_native_editor_disk_and_player_export(self):
        mem = self.mem
        self.assertEqual((mem[0xd208], mem[0xd218]), (0x50, 0x50))
        self.keys(0x2c, 0x17)  # Tab, linked C-3
        self.keys(0x8e, 0x87, 0x0d, 0x16)  # D-3, decay
        self.keys(0x8e, 0x87, 0x0d, 0x12)  # E-3, noise
        self.keys(0x86, 0x86, *([0x0e]*10))  # hold the first pair for 11 rows
        self.keys(0x8f, 0x8f, 0x8f, 0x8f, 0x8f, 0x0c)  # row zero, pick instrument
        self.keys(0x2a, 0x8f, 0x8f, 0x86, 0x8f, 0x87)  # two ticks, loop
        self.keys(0x8f, 0x86, 0x8f, 0x87)  # first step level E, pitch +1
        self.keys(0x2f, 0x3f, 0x8e, 0x87, 0xbe, 0x0c)  # order [1, 0], save
        self.assertEqual(self.disk[:6], b'V037\x18\x02')
        self.assertEqual(self.disk[6:18], bytes([48, 10, 50, 26, 52, 42] * 2))
        self.assertEqual(self.disk[self.SHAPES:self.SHAPES+9], bytes([14] + [15]*7 + [13]))
        self.keys(0x2e, 0x34)
        self.assertEqual((mem[0x4406], mem[0x440c]), (0, 0))
        self.keys(0x80, 0x0c, 0x2b)
        self.assertEqual(self.project(), self.disk)

        mem[0xd200:0xd208] = [0] * 8
        mem[0xd210:0xd218] = [0] * 8
        self.keys(0x21)
        output = bytearray()
        for tick in range(32 * 24):
            self.interrupt(tick)
            self.run_cpu(1500)
            output.extend(mem[0xd200:0xd209] + mem[0xd210:0xd219])
        self.assertEqual(output, self.compile(self.disk))
        setup = 'const project = Uint8Array.of(' + ','.join(map(str, self.disk)) + ');'
        xex = self.js(setup + """
            const xex = makePlayerXex(nativePackets(project), 'Native test', 125, player);
            process.stdout.write(Buffer.from(await xex.arrayBuffer()));
        """)
        entries = list(segments(xex))
        banks = [data for start, _, data in entries if start == 0x8000]
        self.assertEqual(trace(entries, banks)[0], 32 * 24)
