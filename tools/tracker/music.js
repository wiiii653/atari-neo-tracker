// v035 stereo layout. Each chip has a joined 1.79 MHz pair and two 64 kHz voices.
const CLOCK = 1773447, RATE = 4 * CLOCK / 35568, ROWS = 16, BANK = 16384;
const instruments = ['Pulse', 'Pluck', 'Pad', 'Kick', 'Snare', 'Hat'];
const keys = 'zsxdcvgbhnjm,';
const names = 'C- C# D- D# E- F- F# G- G# A- A# B-'.split(' ');
const noteName = n => names[n % 12] + (Math.floor(n / 12) - 1);
const hex = n => n.toString(16).toUpperCase().padStart(2, '0');
const blank = () => Array.from({length: ROWS}, () => Array(6).fill(null));
const copy = obj => JSON.parse(JSON.stringify(obj));
const tickAt = (row, bpm) => Math.round(row * RATE * 15 / bpm);
const integer = (n, low, high) => Number.isInteger(n) && n >= low && n <= high;

// The browser piano includes the next C on comma, even in octave 6.
// JSON stores this pitch directly. Native ANT still ends at B6.
function validate(p) {
    const validCell = c => c === null || (Array.isArray(c) && c.length === 4 &&
        integer(c[0], 24, 96) && integer(c[1], 0, instruments.length - 1) &&
        integer(c[2], 1, 15) && integer(c[3], 1, ROWS));
    if (p?.version !== 1 || typeof p.title !== 'string' || p.title.length > 32 ||
        !integer(p.bpm, 40, 260) || !Array.isArray(p.patterns) ||
        !integer(p.patterns.length, 1, 256) || !Array.isArray(p.order) ||
        !integer(p.order.length, 1, 256) ||
        !p.order.every(i => integer(i, 0, p.patterns.length - 1)) ||
        !p.patterns.every(pattern => Array.isArray(pattern) && pattern.length === ROWS &&
            pattern.every(row => Array.isArray(row) && row.length === 6 && row.every(validCell)))) {
        throw Error('Invalid v035 project');
    }
    return p;
}

function song(demo) {
    const p = {version: 1, title: demo ? 'Night Drive' : 'Untitled', bpm: 124,
        patterns: [blank()], order: [0]};
    if (!demo) return p;
    for (let bar = 0; bar < 4; bar++) {
        const a = bar ? blank() : p.patterns[0];
        if (bar) { p.patterns.push(a); p.order.push(bar); }
        const root = [38, 34, 41, 36][bar];
        for (let r = 0; r < ROWS; r++) {
            if ([0, 3, 6, 8, 11, 14].includes(r))
                a[r][0] = [root + (r === 11 ? 12 : 0), 0, 8, 2];
            if (r % 4 === 0) a[r][1] = [48, 3, 11, 2];
            if (r % 8 === 4) a[r][4] = [60, 4, 9, 2];
            else if (r % 2 === 0) a[r][4] = [72, 5, r % 4 ? 5 : 3, 1];
            if (r % 8 === 0) a[r][3] = [root + 12, 2, 6, 8];
            if (r % 2 === 1) a[r][5] = [root + 24 + [0,7,12,7][r >> 1 & 3], 1, 5, 2];
        }
        [0, 3, 6, 10, 12].forEach((r, i) => {
            a[r][2] = [[69, 72, 74, 77, 76][(i + bar) % 5], 1, 8, 3];
        });
    }
    return p;
}

// A note retriggers its column. Blank rows let the previous gate finish.
// Patterns start clean so a repeated pattern always sounds the same.
function renderRow(pattern, row, bpm, offset = 0) {
    const at = r => tickAt(offset + r, bpm);
    const start = at(row), count = at(row + 1) - start;
    const data = new Uint8Array(count * 18);
    for (let t = 0; t < data.length; t += 18) data[t+8] = data[t+17] = 0x50;
    for (let ch = 0; ch < 6; ch++) {
        let r = row;
        while (r >= 0 && !pattern[r][ch]) r--;
        if (r < 0) continue;
        const [note, inst, vol, length] = pattern[r][ch];
        const gate = at(r + length) - at(r);
        const joined = ch % 3 === 0, base = ch < 3 ? 0 : 9;
        const reg = base + [0,4,6][ch % 3];
        const pitch = 440 * 2 ** ((note - 69) / 12);
        for (let k = 0; k < count; k++) {
            const age = start + k - at(r);
            if (age >= gate) break;
            const s = age / RATE;
            let freq = pitch, env = 1, mode = 0xa0;
            switch (inst) {
                case 1: env = Math.exp(-12*s); break;
                case 2: env = Math.min(1, (age+1)/14, (gate-age)/16); break;
                case 3:
                    freq = pitch * (0.53 + 2.5 * Math.exp(-45*s));
                    env = Math.exp(-14*s);
                    break;
                case 4: case 5:
                    freq = pitch * (inst === 4 ? 3 : 12);
                    mode = 0x80;
                    env = Math.exp(-(inst === 4 ? 22 : 52)*s);
                    break;
            }
            const divisor = Math.round(CLOCK / (2 * freq * (joined ? 1 : 28)) - (joined ? 7 : 1));
            const d = Math.max(0, Math.min(joined ? 65535 : 255, divisor));
            const i = k*18 + reg;
            data[i] = d & 255;
            if (joined) data[i+2] = d >> 8;
            data[i + (joined ? 3 : 1)] = mode | Math.round(vol * env);
        }
    }
    return data;
}

function packets(p) {
    validate(p);
    const ticks = tickAt(p.order.length * ROWS, p.bpm);
    if (ticks > Math.round(300 * RATE)) throw Error('The v035 timer supports up to 5 minutes. Shorten the order or raise BPM.');
    const data = new Uint8Array(18 * ticks);
    p.order.forEach((id, i) => {
        for (let r = 0; r < ROWS; r++)
            data.set(renderRow(p.patterns[id], r, p.bpm, i*ROWS), 18*tickAt(i*ROWS+r, p.bpm));
    });
    return data;
}

// Browser counterpart of tools/build_audio_revision.py encode(), including
// the full first packet needed when SELECT restarts the original player.
function pack(data) {
    const masks = [], freq = new Map();
    for (let i = 0; i < data.length; i += 18) {
        let m = 0;
        for (let j = 0; j < 18; j++) if (data[i+j] !== data[i+j-18]) m |= 1 << j;
        masks.push(m);
        if (m) freq.set(m, (freq.get(m) || 0) + 1);
    }
    const dict = Array.from(freq.keys()).sort((a,b) => freq.get(b)-freq.get(a)).slice(0,127);
    const out = [];
    for (let i = 0; i < masks.length; i++) {
        const m = masks[i];
        if (!m) {
            let repeat = 1;
            while (repeat < 127 && masks[i+repeat] === 0) repeat++;
            out.push(127 + repeat);
            i += repeat-1;
            continue;
        }
        const code = dict.indexOf(m);
        if (code < 0) out.push(127, m & 255, m >> 8 & 255, m >> 16);
        else out.push(code);
        for (let j = 0; j < 18; j++) if (m & (1 << j)) out.push(data[18*i+j]);
    }
    out.push(255);
    if (out.length > 14*BANK) throw Error('Song exceeds the 14 v035 banks. Shorten the order.');
    return {dict, stream: Uint8Array.from(out)};
}

// The native format keeps each 16-row pattern once. A song references
// these patterns by number, and note cells reference shared instruments.
const nativeOrder = 6 + 16 * ROWS * 12;
const v36Size = nativeOrder + 48 + 320;
const nativeTempo = nativeOrder + 192 + 320;
const extraPatterns = nativeTempo + 3;
const nativeSize = extraPatterns + 16 * 192;
const extendedSize = nativeSize + 128 * 192;
const nativePattern = id => id < 16 ? 6 + id*192 : extraPatterns + (id-16)*192;
const nativeModes = [0xa0, 0x80, 0xc0, 0x20, 0x40, 0x60, 0xe0, 0x00];

function readNative(project) {
    const signature = String.fromCharCode(...project.slice(0,4));
    const legacy = signature === 'V035' && project.length === 1542;
    const v36 = signature === 'V036' && project.length === v36Size;
    const capacity = legacy ? 8 : v36 ? 16 : project[nativeTempo+2];
    const modern = signature === 'V037' && ((project.length === nativeSize && capacity === 32)
        || (project.length === extendedSize && capacity === 160));
    const bpm = modern ? project[nativeTempo] : 0;
    const swing = modern ? project[nativeTempo+1] : 0;
    if ((!legacy && !v36 && !modern) || (bpm && !integer(bpm,40,250)) || swing > 6 ||
        !integer(project[4],12,75) || !integer(project[5],1,legacy ? 8 : v36 ? 48 : 192))
        throw Error('Invalid native project');
    for (let id = 0; id < capacity; id++) {
        const base = nativePattern(id);
        for (let i = base; i < base+192; i += 2) {
            const note = project[i], sound = project[i+1];
            if (!legacy && note === 1) continue;
            if (note && (!integer(note,24,95) || (legacy && sound >= 0x30) || !(sound & 15)))
                throw Error('Invalid note in native project');
        }
    }
    const nativeSounds = nativeOrder + (v36 ? 48 : 192);
    const nativeShapes = nativeSounds + 64;
    const order = legacy ? Array.from({length:8}, (_, i) => i) : project.slice(nativeOrder, nativeSounds);
    if (order.some(id => id >= capacity)) throw Error('Invalid native pattern number');
    const patches = Array.from({length:legacy ? 3 : 16}, (_, id) => {
        if (legacy) return {mode: id === 2 ? 0x80 : 0xa0, fade:id, rate:0, loop:0,
            levels:Array(8).fill(15), pitches:Array(8).fill(12)};
        const base = nativeSounds + id;
        const mode = nativeModes[project[base]], fade = project[base+16];
        const rate = project[base+32], loop = project[base+48];
        const start = nativeShapes + id*16;
        const levels = project.slice(start, start+8), pitches = project.slice(start+8, start+16);
        if (mode === undefined || fade > 2 || rate > 3 || loop > 1 ||
            levels.some(v => v > 15) || pitches.some(v => v > 24))
            throw Error('Invalid native instrument');
        return {mode, fade, rate, loop, levels, pitches};
    });
    return {order, patches, bpm, swing};
}

function nativePackets(project) {
    const {order, patches, bpm, swing} = readNative(project);
    const speed = project[4], bars = project[5];
    // Match the native 16.16 accumulator including its initial half tick.
    const duration = Math.round((bpm ? RATE * 15 / bpm : speed) * 65536);
    const boundary = row => Math.floor((32768 + row * duration) / 65536) + (row % 2) * swing;
    const ticks = boundary(bars * ROWS);
    if (ticks > Math.round(300 * RATE)) throw Error('Player limit is 5 minutes. Shorten the song or raise tempo.');
    const data = new Uint8Array(ticks * 18);
    const registers = new Uint8Array(18);
    registers[8] = registers[17] = 0x50;
    const voices = Array.from({length:6}, () => ({}));
    let offset = 0;
    for (let row = 0; row < bars * ROWS; row++) {
        const source = nativePattern(order[Math.floor(row / ROWS)]) + row % ROWS * 12;
        for (let ch = 0; ch < 6; ch++) {
            const i = source + ch*2;
            const note = project[i];
            if (note === 1 && row % ROWS) continue;
            voices[ch] = {note: note === 1 ? 0 : note, sound: project[i+1], age: 0};
        }
        for (let tick = 0; tick < boundary(row+1) - boundary(row); tick++) {
            for (let ch = 0; ch < 6; ch++) {
                const {note, sound} = voices[ch];
                const age = voices[ch].age++;
                const voice = ch % 3, joined = voice === 0;
                const reg = (ch < 3 ? 0 : 9) + [0,4,6][voice];
                const control = reg + (joined ? 3 : 1);
                if (!note) {
                    registers[control] = 0;
                    continue;
                }
                const patch = patches[sound >> 4];
                const index = age >> patch.rate;
                const step = patch.loop ? index % 8 : Math.min(index, 7);
                const tuned = Math.min(95, Math.max(24, note + patch.pitches[step] - 12));
                const pitch = 440 * 2 ** ((tuned - 69) / 12) * (patch.mode === 0x80 && !joined ? 3 : 1);
                const divider = Math.round(CLOCK / (2 * pitch * (joined ? 1 : 28)) - (joined ? 7 : 1));
                const d = Math.max(0, Math.min(joined ? 65535 : 255, divider));
                const attenuation = 15 - patch.levels[step] + (patch.fade ? age >> 1 : 0)
                    + (patch.fade === 2 ? age >> 2 : 0);
                registers[reg] = d & 255;
                if (joined) registers[reg+2] = d >> 8;
                registers[control] = patch.mode | Math.max(0, (sound & 15) - attenuation);
            }
            data.set(registers, offset);
            offset += registers.length;
        }
    }
    return data;
}

function makeXex(p, template) {
    return makePlayerXex(packets(p), p.title, p.bpm, template);
}

function makePlayerXex(data, title, bpm, template) {
    const ticks = data.length / 18;
    const {dict, stream} = pack(data);
    const seconds = Math.ceil(ticks / RATE - 0.5 / RATE);
    const duration = String(Math.floor(seconds/60)).padStart(2,'0') + ':' + String(seconds%60).padStart(2,'0');
    const digits = Array.from(duration, c => c.charCodeAt(0)-32);
    let bank = 0;
    const chunks = [Uint8Array.of(255,255)];
    for (const [addr, raw] of template) {
        const b = raw === null ? new Uint8Array(BANK).fill(255) :
            Uint8Array.from(atob(raw), c => c.charCodeAt(0));
        if (raw === null) {
            b.set(stream.subarray(bank*BANK, (bank+1)*BANK));
            bank++;
        } else if ([0x2e00,0x2e80,0x2f00].includes(addr)) {
            b.fill(0);
            const shift = 8 * ((addr-0x2e00) / 0x80);
            dict.forEach((m,i) => b[i] = m >> shift);
        } else if (addr === 0x3400) {
            function line(row, text) {
                const s = text.toUpperCase().replace(/[^ -_]/g,'?').slice(0,40);
                b.fill(0, row*40, row*40+40);
                b.set(Array.from(s, c => c.charCodeAt(0)-32), row*40+Math.floor((40-s.length)/2));
            }
            line(1, 'V035 TRACKER');
            line(2, title);
            line(5, '');
            b.set(digits, 218);
            line(7, bpm + ' BPM / STEREO POKEY');
        } else if (addr === 0x3100) {
            // Countdown reset loads five screen codes as immediate operands.
            digits.forEach((v,i) => b[0x1a+5*i] = v);
        } else if (addr === 0x3c00) {
            const view = new DataView(b.buffer);
            for (let i = 0; i < seconds; i++)
                view.setUint16(2*i, ticks - Math.round((seconds-i-1)*RATE), true);
        } else if (addr === 0x24bd) {
            for (let i = 1; i <= 32; i++) {
                const tick = Math.round(ticks*i/32);
                for (let j = 0; j < 3; j++) b[0x273a-addr+j*33+i] = tick >> (8*j);
            }
        }
        const end = addr + b.length - 1;
        chunks.push(Uint8Array.of(addr,addr>>8,end,end>>8), b);
    }
    return new Blob(chunks, {type:'application/octet-stream'});
}
