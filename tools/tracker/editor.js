const $ = id => document.getElementById(id);
const statusText = text => $('status').textContent = text;
const labels = ['L1','L2','L3','R1','R2','R3'];
const colors = ['#68eece','#ffb77d','#bda2ff','#68d7ff','#ff97a8','#e6df87'];
const presets = [[0,8,2,2],[3,10,2,3],[1,8,3,4],[2,6,8,3],[5,6,1,5],[1,6,2,4]];
let project = song(true), position = 0, row = 0, channel = 0;
let saved = JSON.stringify(project), undo = [], redo = [];
let loop = false, running = false, playing = -1, playRow = -1;
const muted = new Set();
const pattern = () => project.patterns[project.order[position]];
const cell = () => pattern()[row][channel];
const dirty = () => JSON.stringify(project) !== saved;
const snapshot = () => ({project:copy(project), position, row, channel});
function change(fn, message = 'Edited • Save to keep your changes') {
    undo.push(snapshot());
    if (undo.length > 64) undo.shift();
    redo = [];
    fn();
    draw();
    statusText(message);
}
function restore(from, to) {
    if (!from.length) return;
    stop();
    to.push(snapshot());
    ({project, position, row, channel} = from.pop());
    draw();
    statusText(dirty() ? 'Unsaved changes' : 'Saved state');
}
function load(p) {
    validate(p);
    if (dirty() && !confirm('Discard unsaved changes?')) return;
    stop();
    project = p;
    position = row = channel = 0;
    saved = JSON.stringify(p);
    undo = []; redo = [];
    muted.clear();
    draw();
    statusText('Ready • ' + p.title);
}
function download(blob, extension, title = project.title) {
    const link = document.createElement('a');
    link.download = (title.replace(/[^a-z0-9_-]+/gi, '-') || 'song') + extension;
    link.href = URL.createObjectURL(blob);
    link.click();
    setTimeout(() => URL.revokeObjectURL(link.href), 30000);
}
$('save').onclick = () => {
    try {
        const data = JSON.stringify(validate(project));
        download(new Blob([data], {type:'application/json'}), '.v035.json');
        saved = data;
        statusText('Project downloaded');
    } catch (e) { statusText('Cannot save project • ' + e.message); }
};
$('export').onclick = () => {
    try {
        download(makeXex(project,player), '.xex');
        statusText('Stereo XEX downloaded • Use Save for an editable copy');
    } catch (e) { statusText(e.message); }
};
$('native-export').onclick = () => $('native-file').click();
$('native-file').onchange = async () => {
    try {
        const file = $('native-file').files[0];
        if (!file) return;
        if (![1542, v36Size, nativeSize, extendedSize].includes(file.size)) throw Error('Invalid native project');
        const project = new Uint8Array(await file.arrayBuffer());
        const data = nativePackets(project);
        const title = file.name.replace(/\.(ant|v35)$/i, '').slice(0,32);
        download(makePlayerXex(data, title, project[nativeTempo] || Math.round(RATE * 15 / project[4]), player), '.xex', title);
        statusText('Native project exported with the v035 player');
    } catch (e) { statusText(e.message); }
    finally { $('native-file').value = ''; }
};
$('new').onclick = () => load(song(false));
$('demo').onclick = () => load(song(true));
$('open').onclick = () => $('file').click();
$('file').onchange = async () => {
    try {
        const f = $('file').files[0];
        if (!f) return;
        if (f.size > 1000000) throw Error('Project too large');
        load(JSON.parse(await f.text()));
    } catch (e) { statusText('Cannot open file • ' + e.message); }
    finally { $('file').value = ''; }
};
window.onbeforeunload = e => { if (dirty()) { e.preventDefault(); e.returnValue = true; } };
$('title').onchange = () => change(() => project.title = $('title').value.trim() || 'Untitled');
$('bpm').onchange = () => {
    stop();
    change(() => project.bpm = Math.max(40, Math.min(260, Math.round(+$('bpm').value))));
};
$('undo').onclick = () => restore(undo,redo);
$('redo').onclick = () => restore(redo,undo);

function insert(kind) {
    stop();
    change(() => {
        let id = project.order[position];
        if (kind !== 'repeat') {
            id = project.patterns.push(kind === 'clone' ? copy(pattern()) : blank()) - 1;
        }
        project.order.splice(++position, 0, id);
        row = 0;
    });
}
for (const kind of ['add','clone','repeat']) $(kind).onclick = () => insert(kind);
$('remove').onclick = () => {
    stop();
    change(() => {
        project.order.splice(position,1);
        position = Math.min(position, project.order.length-1);
    });
};
$('pattern').onchange = () => {
    stop();
    change(() => project.order[position] = +$('pattern').value);
};
function options(id, values, names = values) {
    $(id).replaceChildren(...values.map((v,i) => new Option(names[i],v)));
}
options('sound', Object.keys(instruments), instruments.map((name,i) => hex(i)+'  '+name));
options('advance',[0,1,2,4,8]);
$('advance').value = 1;
const cells = [], headers = [], numbers = [];
function button(parent, text, click) {
    const b = document.createElement('button');
    b.textContent = text;
    b.onclick = click;
    parent.append(b);
    return b;
}
function index() { return row*6+channel; }
function makeGrid() {
    const grid = $('grid');
    grid.append(document.createElement('strong'));
    labels.forEach((name, ch) => {
        const b = button(grid,name,() => {
            if (muted.has(ch)) muted.delete(ch); else muted.add(ch);
            draw();
        });
        b.className = 'channel';
        b.style.setProperty('--ink',colors[ch]);
        b.title = 'Mute / unmute preview';
        const sub = document.createElement('small');
        sub.textContent = ch % 3 ? '8 BIT' : '16 BIT';
        b.append(sub);
        headers.push(b);
    });
    for (let r = 0; r < ROWS; r++) {
        const num = document.createElement('strong');
        num.textContent = hex(r);
        grid.append(num);
        numbers.push(num);
        labels.forEach((name,ch) => {
            const b = button(grid,'', event => {
                // A pointer selection returns shortcuts to the pattern editor.
                if (event.detail > 0) b.blur();
                select(r,ch);
                if (cell()) audition(cell());
            });
            b.style.setProperty('--ink',colors[ch]);
            b.setAttribute('aria-label', name+' row '+hex(r));
            cells.push(b);
        });
    }
}
function select(r,ch) {
    row = (r+ROWS)%ROWS;
    channel = (ch+6)%6;
    draw();
    cells[index()].scrollIntoView({block:'nearest',inline:'nearest'});
}
function highlight() {
    numbers.forEach((b,r) => b.className = (r%4 ? '' : 'beat ') +
        (playing === position && playRow === r ? 'now' : ''));
    cells.forEach((b,i) => b.className = numbers[Math.floor(i/6)].className +
        (index() === i ? ' cursor' : '') + (muted.has(i%6) ? ' muted' : ''));
    Array.from($('chain').children).forEach((b,i) => b.classList.toggle('playing',playing === i));
}
function draw() {
    if (document.activeElement !== $('title')) $('title').value = project.title;
    if (document.activeElement !== $('bpm')) $('bpm').value = project.bpm;
    const secs = Math.ceil(project.order.length*240/project.bpm);
    $('time').textContent = Math.floor(secs/60) + ':' + String(secs%60).padStart(2,'0');
    $('time').style.color = project.order.length*240/project.bpm > 300 ? '#ff967e' : '';
    $('undo').disabled = !undo.length;
    $('redo').disabled = !redo.length;
    $('remove').disabled = project.order.length === 1;
    $('repeat').disabled = project.order.length >= 256;
    $('add').disabled = $('clone').disabled = $('repeat').disabled || project.patterns.length >= 256;
    options('pattern',Object.keys(project.patterns),project.patterns.map((_,i) => 'P '+hex(i)));
    $('pattern').value = project.order[position];
    $('chain').replaceChildren();
    project.order.forEach((id,i) => {
        const b = button($('chain'),hex(id),() => {
            stop();
            position = i;
            draw();
        });
        b.setAttribute('aria-pressed',position === i);
        b.title = 'Position '+(i+1)+' • Pattern '+hex(id);
    });
    const chain = $('chain'), active = chain.children[position];
    if (active.offsetLeft < chain.offsetLeft + chain.scrollLeft ||
        active.offsetLeft + active.offsetWidth > chain.offsetLeft + chain.scrollLeft + chain.clientWidth)
        chain.scrollLeft = active.offsetLeft - chain.offsetLeft - chain.clientWidth/2;
    $('grid').firstChild.textContent = hex(project.order[position]);
    headers.forEach((b,ch) => b.classList.toggle('muted', muted.has(ch)));
    pattern().forEach((line,r) => line.forEach((c,ch) => {
        const b = cells[r*6+ch];
        b.innerHTML = c ? '<span>'+noteName(c[0])+'<i>'+hex(c[1])+' '+hex(c[2])[1]+'</i></span>' :
            '<span class="dots">··· ·· ·</span>';
        b.title = c ? instruments[c[1]]+' • volume '+c[2]+' • '+c[3]+' rows' : 'Empty';
    }));
    highlight();
    $('step').textContent = labels[channel]+' / ROW '+hex(row);
    $('pitch').textContent = cell() ? noteName(cell()[0]) : '---';
    $('pitch').style.color = colors[channel];
    const pref = presets[channel];
    if (cell()) pref.splice(0,3,...cell().slice(1));
    [$('sound').value,$('volume').value,$('gate').value] = pref;
    options('octave', channel%3 ? [3,4,5,6] : [1,2,3,4,5,6]);
    $('octave').value = pref[3];
    $('apply').disabled = $('clear').disabled = !cell();
    displaySettings();
}
function displaySettings() {
    $('level').textContent = $('volume').value;
    $('rows').textContent = $('gate').value;
    $('range').textContent = 'C'+$('octave').value+' – C'+(+$('octave').value+1);
}
for (const id of ['sound','volume','gate','octave']) $(id).oninput = () => {
    presets[channel] = ['sound','volume','gate','octave'].map(k => +$(k).value);
    displaySettings();
    if (cell()) statusText('Apply to update the selected note, or enter a new note');
};
function enter(note) {
    const c = [note,...presets[channel].slice(0,3)];
    audition(c);
    change(() => {
        pattern()[row][channel] = c;
        row = (row + +$('advance').value) % ROWS;
    });
}
$('apply').onclick = () => {
    const c = [cell()[0],...presets[channel].slice(0,3)];
    change(() => pattern()[row][channel] = c);
    audition(c);
};
function clearNote() {
    change(() => {
        pattern()[row][channel] = null;
        row = (row + +$('advance').value) % ROWS;
    });
}
$('clear').onclick = clearNote;
const pianoKeys = [];
let whites = 0;
Array.from(keys).forEach((key,i) => {
    const b = button($('piano'),key.toUpperCase(),() => {
        enter((+$('octave').value+1)*12+i);
        b.classList.add('active');
        setTimeout(() => b.classList.remove('active'),120);
    });
    if (names[i%12].endsWith('#')) {
        b.className = 'black';
        b.style.left = (whites*12.5)+'%';
    } else whites++;
    pianoKeys.push(b);
});
// Return focus to the note keyboard after adjusting the instrument.
document.addEventListener('change', e => {
    if (e.target.matches('select,input[type=range]')) e.target.blur();
});
document.onkeydown = e => {
    if (e.target.matches('input,select')) {
        if (e.key === 'Enter' || e.key === 'Escape') e.target.blur();
        return;
    }
    if (e.target.matches('button')) {
        // Leave Space to native button activation, including keyup.
        if (e.key === ' ') return;
        if (e.key === 'Escape') {
            e.target.blur();
            return;
        }
    }
    if (e.altKey) return;
    const k = e.key.toLowerCase();
    if (e.ctrlKey || e.metaKey) {
        if (k === 'z') (e.shiftKey ? $('redo') : $('undo')).click();
        else if (k === 's') $('save').click();
        else return;
    } else if (k.startsWith('arrow')) {
        select(row+(k==='arrowdown')-(k==='arrowup'), channel+(k==='arrowright')-(k==='arrowleft'));
    } else if (k === 'delete' || k === 'backspace') clearNote();
    else if (k === ' ') { if (!e.repeat) $('play').click(); }
    else if (keys.includes(k)) { if (!e.repeat) pianoKeys[keys.indexOf(k)].click(); }
    else return;
    e.preventDefault();
};

// Render short stereo buffers from exactly the register bytes used for export.
// Square wave and noise are approximations, not a cycle-accurate POKEY model.
let audio, timer, nextTime, nextRow, nextPosition, phases, queue = [];
const sources = new Set();
function context() {
    audio ??= new AudioContext();
    if (audio.state === 'suspended') audio.resume();
    return audio;
}
function schedule(bytes, time, phase, preview) {
    const ctx = context(), rate = ctx.sampleRate;
    const buffer = ctx.createBuffer(2, Math.round(bytes.length / 18 * rate/RATE), rate);
    for (let ch = 0; ch < 6; ch++) {
        if (!preview && muted.has(ch)) continue;
        const samples = buffer.getChannelData(ch < 3 ? 0 : 1);
        const joined = ch%3 === 0;
        let noise = 1;
        for (let i = 0; i < bytes.length/18; i++) {
            const j = i*18 + (ch<3 ? 0 : 9) + [0,4,6][ch%3];
            const ctrl = bytes[j + (joined ? 3 : 1)];
            if (!(ctrl & 15)) continue;
            const period = joined ? bytes[j]+bytes[j+2]*256+7 : (bytes[j]+1)*28;
            const delta = CLOCK/(period*rate);
            const end = Math.round((i+1)*rate/RATE);
            for (let s = Math.round(i*rate/RATE); s < end; s++) {
                phase[ch] += delta;
                if (phase[ch] >= 2) phase[ch] %= 2;
                if ((ctrl & 0xf0) === 0x80) {
                    if (phase[ch]%1 < delta) noise = Math.random()*2-1;
                    samples[s] += noise*(ctrl&15)/48;
                } else samples[s] += (phase[ch]<1 ? 1 : -1)*(ctrl&15)/64;
            }
        }
    }
    const source = ctx.createBufferSource();
    source.buffer = buffer;
    source.connect(ctx.destination);
    source.start(time);
    if (!preview) {
        sources.add(source);
        source.onended = () => sources.delete(source);
    }
    return buffer.duration;
}
function audition(c) {
    if (running) return;
    const a = blank();
    a[0][channel] = c;
    schedule(renderRow(a,0,Math.min(project.bpm,80)),0,Array(6).fill(0),true);
}
function stop() {
    running = false;
    clearInterval(timer);
    sources.forEach(s => s.stop());
    sources.clear();
    queue = [];
    playing = playRow = -1;
    $('play').textContent = loop ? '▶ Play loop' : '▶ Play song';
    highlight();
}
function pump() {
    const now = audio.currentTime;
    if (nextTime < now && nextPosition < project.order.length) nextTime = now;
    while (nextTime < now + 0.075 && nextPosition < project.order.length) {
        const a = project.patterns[project.order[nextPosition]];
        queue.push([nextTime,nextPosition,nextRow]);
        nextTime += schedule(renderRow(a,nextRow,project.bpm,nextPosition*ROWS),nextTime,phases,false);
        if (++nextRow === ROWS) {
            nextRow = 0;
            if (!loop) nextPosition++;
        }
    }
    while (queue.length && queue[0][0] <= now) {
        const [,pos,r] = queue.shift();
        playing = pos; playRow = r;
        if (position !== pos) { position = pos; draw(); }
        else highlight();
    }
    if (nextPosition >= project.order.length && now >= nextTime) stop();
}
$('loop').onclick = () => {
    loop = !loop;
    $('loop').setAttribute('aria-pressed',loop);
    $('play').textContent = running ? '■ Stop' : loop ? '▶ Play loop' : '▶ Play song';
};
$('play').onclick = () => {
    if (running) return stop();
    nextTime = context().currentTime + 0.03;
    nextPosition = loop ? position : 0;
    nextRow = 0;
    phases = Array(6).fill(0);
    running = true;
    $('play').textContent = '■ Stop';
    pump();
    timer = setInterval(pump,20);
};
makeGrid();
draw();
statusText('Example loaded • Press Space to play, or New to start a song');
