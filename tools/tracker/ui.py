"""Generate the native editor's ANTIC 4 character set and 40-column panels."""

# One octal digit per three-pixel scanline. The fourth pixel is the gutter.
# PF0 shades the text, PF1 is ink, PF2 is silver, PF3 picks out hot keys.
TYPE = {
    ' ': '00000', '!': '22202', '"': '55000', '#': '57575', '$': '37653',
    '%': '51245', '&': '25253', "'": '22000', '(': '12221', ')': '42224',
    '*': '05250', '+': '02720', ',': '00024', '-': '00700', '.': '00002',
    '/': '11244', '0': '75557', '1': '26227', '2': '71747', '3': '71317',
    '4': '55711', '5': '74717', '6': '34757', '7': '71122', '8': '75757',
    '9': '75716', ':': '02020', ';': '02024', '<': '12421', '=': '07070',
    '>': '42124', '?': '71202', '@': '25743', 'A': '25755', 'B': '65656',
    'C': '34443', 'D': '65556', 'E': '74647', 'F': '74644', 'G': '34553',
    'H': '55755', 'I': '72227', 'J': '11152', 'K': '55655', 'L': '44447',
    'M': '57755', 'N': '65555', 'O': '25552', 'P': '65644', 'Q': '25573',
    'R': '65655', 'S': '34216', 'T': '72222', 'U': '55557', 'V': '55552',
    'W': '55575', 'X': '55255', 'Y': '55222', 'Z': '71247',
}
# The upper bit in ANTIC 4 selects PF3 in place of PF2. Selected fields
# additionally need an opaque background so they stay clear in monochrome.
CAPS = '0123456789ABCDEFGHIJKLMNOPQRSTUVWXYZ#-. +/?'
LEFT, RIGHT, GAP, DIV, RUN, POINT = range(59, 65)
LOGO, LOGO2, DOT, RULE, BAR, STOP, LOOP, NOTE = range(65, 73)
UP, DOWN, LINK, DISK = range(73, 77)
CAP = 77
LEVEL = 120
BRIGHT = 128


def char(c):
    return ord(c) - 32


def cap(c):
    return CAP + CAPS.index(c) + BRIGHT


def glyph(c, inset=False):
    rows = [0] + [int(v) * 2 for v in TYPE[c]] + [0, 0]
    # Keep accidentals raised and leave a gutter before the octave.
    if c == '#':
        rows = [10, 14, 10, 14, 10, 0, 0, 0]
    result = []
    for y, row in enumerate(rows):
        value = 0
        for bit in (8, 4, 2, 1):
            if row & bit:
                pixel = 3
            elif inset:
                pixel = 2 if y != 7 else 1
            else:
                pixel = 1 if rows[y-1] & bit else 0
            value = value * 4 + pixel
        result.append(value)
    return bytes(result)


def font():
    chars = [glyph(chr(i + 32)) for i in range(59)]
    chars += [
        [0xb0]*8, [0x1a]*8, [0x10]*8, [0x18]*8,
        [0, 0xc0, 0xf0, 0xfc, 0xf0, 0xc0, 0x40, 0],
        [0, 0, 0xc0, 0x3c, 0xc0, 0, 0, 0],
        [0, 3, 3, 0x33, 0xf3, 0xf3, 0x51, 0],
        [0, 0, 0xc, 0xcc, 0xcf, 0xcf, 0x45, 0],
        [0, 0, 0, 0x10, 0, 0, 0, 0],
        [0, 0, 0, 0xff, 0x55, 0, 0, 0],
        [0, 0xfc, 0xfc, 0xfc, 0xfc, 0xfc, 0x54, 0],
        [0, 0, 0xfc, 0xfc, 0xfc, 0x54, 0, 0],
        [0, 0x30, 0xfc, 0xc, 0xcc, 0xfc, 0x50, 0],
        [0, 0x3c, 0x30, 0x30, 0xf0, 0xf0, 0x50, 0],
        [0, 0x30, 0xfc, 0x30, 0x30, 0x30, 0, 0],
        [0, 0x30, 0x30, 0x30, 0xfc, 0x30, 0, 0],
        [0, 0, 0xcc, 0xfc, 0xcc, 0, 0, 0],
        [0, 0xfc, 0xcc, 0xfc, 0xcc, 0xfc, 0x54, 0],
    ]
    assert len(chars) == CAP
    chars.extend(glyph(c, True) for c in CAPS)
    assert len(chars) == LEVEL
    for height in range(1, 9):
        chars.append([0] * (8-height) + [0xfc] * height)
    return b''.join(map(bytes, chars))


def tables():
    selection = [cap(chr(i+32)) if chr(i+32) in CAPS else i | BRIGHT
                 for i in range(59)]
    selection += [0] * (DOT - len(selection)) + [cap('.'), cap('-')]
    envelope = [BAR if n >= 16-2*y else LEVEL+3 if n == 15-2*y else DOT
                for n in range(16) for y in range(8)]
    return {'selection': selection, 'envelope': envelope,
            'vu_low': [DOT] + [LEVEL + min(8, n) - 1 for n in range(1, 16)],
            'vu_high': [0]*9 + [BRIGHT + LEVEL + n - 9 for n in range(9, 16)]}


class Panel:
    def __init__(self, active):
        self.data = bytearray(960)
        self.put(0, 0, [BRIGHT+LOGO, BRIGHT+LOGO2])
        self.put(0, 3, 'V042', True)
        for tab, (x, label) in enumerate([(16, 'W PATTERN'), (8, 'Q SONG'),
                                          (27, 'E INST'), (34, '/ HELP')]):
            self.put(0, x, list(map(cap, label)) if active == tab else label)
        self.put(1, 1, 'PAT 00   INS 0  VOL 0  OCT 0  STEP 0')
        self.put(2, 1, 'POS 001/001  AT -- BPM128  SW 0   D0')
        self.put(23, 18, 'U0 R0')
        for y in range(3, 20):
            self.put(y, 0, [LEFT])
            self.put(y, 39, [RIGHT])

    def put(self, y, x, text, bright=False):
        if isinstance(text, str):
            text = [char(c) | (BRIGHT if bright else 0) for c in text]
        assert 0 <= y < 24 and 0 <= x <= 40 - len(text), (y, x, text)
        self.data[y*40+x:y*40+x+len(text)] = bytes(text)

    def column(self, x, first, last, code=GAP):
        for y in range(first, last+1):
            self.put(y, x, [code])

    def hints(self, pairs):
        for i, (key, action) in enumerate(pairs):
            y, x = 20 + i % 3, 1 + 14 * (i // 3)
            self.put(y, x, key, True)
            self.put(y, x + len(key) + 1, action)
        self.column(28, 20, 22, DIV)
        self.put(20, 31, 'L    R', True)


def screens():
    grid = Panel(0)
    for i, name in enumerate(('L1', 'L2', 'L3', 'R1', 'R2', 'R3')):
        grid.put(3, 4 + 6*i, name, True)
        if i:
            grid.column(2 + 6*i, 3, 19, DIV if i == 3 else GAP)
    grid.hints([('SPACE', 'PLAY'), ('P', 'LOOP'), ('SH E', 'ECHO'),
                ('SH B', 'BLOCK'), ('O/K', 'OCTAVE'), ('U/F', 'VOLUME')])

    song = Panel(1)
    for x in (0, 13, 26):
        song.put(3, x+2, 'POS   PAT', True)
        if x:
            song.column(x, 3, 19, DIV)
    song.hints([('A', 'REPEAT'), ('SH D', 'CLONE'), ('L', 'SET END'),
                ('T/Y', 'TEMPO'), ('B', 'BPM/TICK'), ('SH L', 'LOOP')])

    sound = Panel(2)
    for y, name in enumerate(('WAVE', 'FADE', 'RATE', 'END')):
        sound.put(3+y, 2, name)
    sound.column(18, 3, 19, DIV)
    sound.put(8, 2, 'STEP  VOL  TUNE', True)
    sound.put(3, 21, 'VOLUME ENVELOPE', True)
    for i in range(8):
        sound.put(9+i, 4, str(i+1))
        sound.put(15, 21+i*2, str(i+1))
    sound.put(18, 2, 'TUNE  +/-12 ST')
    sound.put(18, 21, 'LEVEL  0 TO F')
    sound.hints([('I', 'NEXT INST'), ('O/K', 'OCTAVE'), ('P', 'LOOP'),
                 ('UP/DN', 'FIELD'), ('L/R', 'CHANGE'), ('Z-M', 'AUDITION')])

    help_screen = Panel(3)
    help_screen.column(20, 3, 19, DIV)
    for y, x, title, rows in [
        (3, 2, 'TRANSPORT', ['SPACE PLAY/STOP', 'P LOOP  R MUTE', 'SH R SOLO',
          'SH SPACE POSITION', 'SH W FOLLOW', 'SH E STEREO ECHO', 'SH L RANGE IN/OUT']),
        (11, 2, 'PATTERN', ['Z-M NOTES  - TIE', 'ENTER PICK/A SET', 'TAB LINK  BS CUT',
          'SH C/V VOICE', 'SH -/+ TRANSPOSE', '^K/J INS/DEL', 'SH B BLOCK  ESC', 'SH U/F VOLUME']),
        (3, 22, 'SONG', ['L END  A REPEAT', 'SH A SET PAT', 'SH D CLONE', 'BS REMOVE',
          'ENTER OPEN PAT', '<> JUMP 16', '0-9 DISK SLOT']),
        (11, 22, 'EDIT + DISK', ['^Z/Y UNDO/REDO', '^C/V COPY/PASTE', '^X CUT  ^M MIX',
          '^S SAVE AS', '^L LOAD/^B FILES', '^N NEW  ^D DEMO', '^R STEP  <> PAT', 'I/SH I INST']),
    ]:
        help_screen.put(y, x, list(map(cap, title)))
        for i, line in enumerate(rows):
            help_screen.put(y+i+1, x, line.replace('^', 'C-'))
    help_screen.put(20, 2, 'C- CTRL      SH SHIFT       / BACK', True)
    credit = 'VIBECODED BY OGNJEN, DECEMBER 2026'
    x = (40 - len(credit)) // 2
    help_screen.put(22, x, credit)
    help_screen.put(22, x + credit.index('OGNJEN'), 'OGNJEN', True)
    # ANTIC fetches a shared 160-pixel rule from each unused screen tail.
    edges = ([0xaa]*40, [0xbf]+[0xff]*38+[0xfa],
             [0x95]+[0x55]*38+[0x5a], [0x55]*40)
    for page, edge in zip((grid, song, sound, help_screen), edges):
        yield bytes(page.data) + bytes(edge)
