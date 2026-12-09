const $ = id => document.getElementById(id);
const out = (id, text, bad) => { const box = $(id); box.textContent = text; box.className = 'out' + (bad ? ' bad' : ''); };

// Tabs
document.querySelectorAll('nav button').forEach(button => button.onclick = () => {
  document.querySelectorAll('nav button').forEach(other => other.classList.toggle('on', other === button));
  document.querySelectorAll('section').forEach(sec => sec.hidden = sec.id !== button.dataset.t);
  updateKeyboard(button.dataset.t);
  if (button.dataset.t === 'graph') plot();
});

// Talking to the Python backend
async function callApi(path, data) {
  try {
    const res = await fetch('/api/' + path, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(data)
    });
    const reply = await res.json();
    if (!res.ok) return { error: reply.error || 'Something went wrong.' };
    return reply;
  } catch (e) {
    return { error: 'Cannot reach the server.' };
  }
}

async function showResult(boxId, path, data) {
  const reply = await callApi(path, data);
  if (reply.error) out(boxId, reply.error, true);
  else out(boxId, reply.result);
}

// Theme support
function isDarkTheme() {
  const forced = document.documentElement.getAttribute('data-theme');
  if (forced === 'dark') return true;
  if (forced === 'light') return false;
  return Boolean(window.matchMedia && window.matchMedia('(prefers-color-scheme: dark)').matches);
}

function syncThemeButton() {
  const btn = $('theme-toggle');
  if (!btn) return;
  const dark = isDarkTheme();
  btn.textContent = dark ? '☀️' : '🌙';
  btn.title = dark ? 'Switch to light theme' : 'Switch to dark theme';
}

const savedTheme = localStorage.getItem('mathlab-theme');
if (savedTheme === 'dark' || savedTheme === 'light') {
  document.documentElement.setAttribute('data-theme', savedTheme);
}
syncThemeButton();

if ($('theme-toggle')) {
  $('theme-toggle').onclick = () => {
    const next = isDarkTheme() ? 'light' : 'dark';
    document.documentElement.setAttribute('data-theme', next);
    localStorage.setItem('mathlab-theme', next);
    syncThemeButton();
    if (!$('graph').hidden) plot();
  };
}

// Graph
function renderPlotImage(container, imageSrc) {
  const img = document.createElement('img');
  img.src = imageSrc;
  img.alt = 'Function graph';
  container.replaceChildren(img);
}

async function plot() {
  $('gerr').textContent = '';
  if (!$('plot').querySelector('img')) {
    const loading = document.createElement('div');
    loading.className = 'plot-loading';
    loading.textContent = 'Plotting graph…';
    $('plot').replaceChildren(loading);
  }
  const reply = await callApi('graph', {
    formulas: [$('f1').value, $('f2').value, $('f3').value],
    xmin: $('xmin').value,
    xmax: $('xmax').value,
    dark: isDarkTheme()
  });
  if (reply.error) {
    $('gerr').textContent = reply.error;
    $('plot').replaceChildren();
    return;
  }
  const { image, empty = [] } = reply.result;
  if (empty.length) {
    $('gerr').textContent = 'Nothing to draw for ' + empty.join(', ') + ' between x min and x max.';
  }
  renderPlotImage($('plot'), image);
}

async function showGraph() {
  await plot();
  closeKeyboard();
  $('plot').scrollIntoView({ behavior: 'smooth', block: 'nearest' });
}

// Calculator
let deg = true;
$('degbtn').onclick = () => { deg = !deg; $('degbtn').textContent = deg ? 'DEG' : 'RAD'; };
async function calc() {
  const text = $('cin').value.trim();
  if (!text) return;
  const reply = await callApi('calc', { expression: text, degrees: deg });
  const line = document.createElement('div');
  line.textContent = text + '  =  ' + (reply.error || reply.result);
  $('chist').prepend(line);
  $('cin').value = '';
}

// Other tools
function doGcd() { showResult('gout', 'gcd', { numbers: $('gin').value }); }
function doPrime() { showResult('pout', 'prime', { number: $('pin').value }); }
function doQuad() { showResult('qout', 'quad', { a: $('qa').value, b: $('qb').value, c: $('qc').value }); }
function doFrac() { showResult('fout', 'frac', { top: $('fn').value, bottom: $('fd').value }); }
function doStats() { showResult('sout', 'stats', { numbers: $('stin').value }); }
function doBase() { showResult('bout', 'base', { value: $('bin').value, base: $('bfrom').value }); }


// Virtual keyboard
const keyboard = $('kb');
let activeBox = null;

const modeForTab = { graph: 'graph', calc: 'calc', gcd: 'num', prime: 'num', quad: 'num', frac: 'num', stats: 'num', base: 'hex' };

const sciKeys = [
  ['sin', 'sin()', 1], ['cos', 'cos()', 1], ['tan', 'tan()', 1],
  ['asin', 'asin()', 1], ['acos', 'acos()', 1], ['atan', 'atan()', 1],
  ['log', 'log()', 1], ['ln', 'ln()', 1], ['√', 'sqrt()', 1], ['abs', 'abs()', 1],
  ['x', 'x', 0, 'only-graph'], ['mod', ' mod ', 0, 'only-calc'], ['n!', '!', 0],
  ['x²', '^2', 0], ['xʸ', '^', 0], ['π', 'pi', 0], ['e', 'e', 0], ['(', '(', 0], [')', ')', 0]
];

const padKeys = [
  ['7', '7'], ['8', '8'], ['9', '9'], ['÷', '/'], ['⌫', 'back'],
  ['4', '4'], ['5', '5'], ['6', '6'], ['×', '*'], ['C', 'clear'],
  ['1', '1'], ['2', '2'], ['3', '3'], ['−', '-'], ['◀', 'left'],
  ['0', '0'], ['.', '.'], [',', ','], ['+', '+'], ['▶', 'right']
];

const hexKeys = ['A', 'B', 'C', 'D', 'E', 'F'];

function makeKey(label, text, back, extraClass) {
  const key = document.createElement('button');
  key.type = 'button';
  key.className = 'k' + (extraClass ? ' ' + extraClass : '');
  key.textContent = label;
  key.dataset.text = text;
  key.dataset.back = back || 0;
  return key;
}

sciKeys.forEach(item => keyboard.querySelector('.sci').append(makeKey(item[0], item[1], item[2], item[3])));
padKeys.forEach(item => keyboard.querySelector('.pad').append(makeKey(item[0], item[1])));
hexKeys.forEach(letter => keyboard.querySelector('.hexrow').append(makeKey(letter, letter)));

// Phones and tablets only use the on-screen keys, so the phone keyboard stays closed.
// Laptops can type with the real keyboard too.
const isTouchDevice = window.matchMedia('(pointer: coarse)').matches;
const mathBoxes = document.querySelectorAll('section:not(#ai) input');

if (isTouchDevice) {
  mathBoxes.forEach(box => {
    box.readOnly = true;
    box.inputMode = 'none';
  });
}

// Which characters the real keyboard may type in each mode
const badChars = {
  graph: /[^0-9a-zA-Z+\-*\/^().,!% ]/g,
  calc: /[^0-9a-zA-Z+\-*\/^().,!% ]/g,
  num: /[^0-9+\-.,\s]/g,
  hex: /[^0-9a-fA-F\-]/g
};

function isAllowed(character) {
  const rule = badChars[keyboard.dataset.mode];
  return !character.match(rule);
}

mathBoxes.forEach(box => {
  box.addEventListener('keydown', e => {
    if (e.key === 'Enter') {
      box.closest('section').querySelector('.go').click();
      return;
    }
    if (e.ctrlKey || e.metaKey || e.altKey) return;
    if (e.key.length !== 1) return;
    if (!isAllowed(e.key)) e.preventDefault();
  });

  box.addEventListener('input', () => {
    const mode = keyboard.dataset.mode;
    let cleaned = box.value.replace(badChars[mode], '');
    if (mode === 'graph' || mode === 'calc') cleaned = cleaned.toLowerCase();
    if (cleaned !== box.value) {
      const spot = box.selectionStart;
      box.value = cleaned;
      box.setSelectionRange(spot, spot);
    }
  });
});

$('qin').addEventListener('keydown', e => {
  if (e.key === 'Enter') ask();
});

function openKeyboard() {
  keyboard.classList.add('open');
  document.body.style.paddingBottom = keyboard.offsetHeight + 'px';
}

function closeKeyboard() {
  keyboard.classList.remove('open');
  document.body.style.paddingBottom = '';
}

function toggleKeyboard() {
  if (keyboard.classList.contains('open')) {
    closeKeyboard();
  } else {
    if (!activeBox) {
      const visibleInput = document.querySelector('section:not([hidden]):not(#ai) input');
      if (visibleInput) activeBox = visibleInput;
    }
    if (activeBox) openKeyboard();
  }
}

function updateKeyboard(tabId) {
  const mode = modeForTab[tabId];
  if (!mode) {
    activeBox = null;
    closeKeyboard();
    return;
  }
  keyboard.dataset.mode = mode;
  $('kbgo').textContent = mode === 'calc' ? '=' : 'Go';
  activeBox = document.querySelector('#' + tabId + ' input');
  if (isTouchDevice) {
    openKeyboard();
  } else {
    closeKeyboard();
  }
}

function insertText(text, back) {
  if (!activeBox) return;
  const start = activeBox.selectionStart;
  const end = activeBox.selectionEnd;
  activeBox.value = activeBox.value.slice(0, start) + text + activeBox.value.slice(end);
  const spot = start + text.length - back;
  activeBox.setSelectionRange(spot, spot);
  activeBox.focus();
}

function deleteBack() {
  if (!activeBox) return;
  let start = activeBox.selectionStart;
  let end = activeBox.selectionEnd;
  if (start === end && start > 0) {
    start -= 1;
    if (activeBox.value[start] === '(' && activeBox.value[end] === ')') end += 1;
  }
  activeBox.value = activeBox.value.slice(0, start) + activeBox.value.slice(end);
  activeBox.setSelectionRange(start, start);
  activeBox.focus();
}

function moveCursor(step) {
  if (!activeBox) return;
  const spot = Math.max(0, Math.min(activeBox.value.length, activeBox.selectionStart + step));
  activeBox.setSelectionRange(spot, spot);
  activeBox.focus();
}

keyboard.addEventListener('mousedown', e => e.preventDefault());

keyboard.addEventListener('click', e => {
  const key = e.target.closest('.k');
  if (!key) return;
  const text = key.dataset.text;
  if (text === 'back') deleteBack();
  else if (text === 'clear') { activeBox.value = ''; activeBox.focus(); }
  else if (text === 'left') moveCursor(-1);
  else if (text === 'right') moveCursor(1);
  else insertText(text, Number(key.dataset.back));
});

$('kbgo').onclick = () => {
  if (activeBox) activeBox.closest('section').querySelector('.go').click();
};
$('kbhide').onclick = closeKeyboard;

document.addEventListener('focusin', e => {
  if (e.target.matches('section:not(#ai) input')) {
    activeBox = e.target;
    openKeyboard();
  }
});

// AI help
const hist = [];
function msg(cls, text) {
  const d = document.createElement('div');
  d.className = 'm ' + cls;
  d.textContent = text;
  $('chat').append(d);
  $('chat').scrollTop = 1e9;
  return d;
}
async function ask() {
  const q = $('qin').value.trim();
  if (!q) return;
  $('qin').value = '';
  hist.push({ role: 'user', content: q });
  msg('user', q);
  const w = msg('ai', 'Thinking…');
  try {
    const res = await fetch('/api/chat', {
      method: 'POST', headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ messages: hist })
    });
    const d = await res.json();
    if (!res.ok) throw new Error(d.error || res.status);
    hist.push({ role: 'assistant', content: d.reply });
    w.textContent = d.reply;
    if (window.renderMathInElement) renderMathInElement(w, { delimiters: [{ left: '$$', right: '$$', display: true }, { left: '$', right: '$', display: false }] });
    if (d.plots && d.plots.length) {
      d.plots.slice(0, 3).forEach((p, i) => $('f' + (i + 1)).value = p.expression);
      $('xmin').value = d.plots[0].xmin; $('xmax').value = d.plots[0].xmax;
      const b = document.createElement('button');
      b.className = 'alt'; b.textContent = 'Open graph';
      b.onclick = () => document.querySelector('[data-t=graph]').click();
      w.append(document.createElement('br'), b);
    }
  } catch (e) {
    w.textContent = 'AI help is unavailable right now (' + e.message + '). Make sure the Flask server with /api/chat is running.';
  }
  $('chat').scrollTop = 1e9;
}

// Interactive example chips
document.querySelectorAll('.chip[data-ex]').forEach(chip => {
  chip.addEventListener('click', () => {
    const ex = chip.dataset.ex;
    if (ex === 'graph') {
      $('f1').value = chip.dataset.f1 || '';
      $('f2').value = chip.dataset.f2 || '';
      $('f3').value = chip.dataset.f3 || '';
      $('xmin').value = chip.dataset.xmin || '-10';
      $('xmax').value = chip.dataset.xmax || '10';
      plot();
    } else if (ex === 'calc') {
      $('cin').value = chip.dataset.val || '';
      calc();
    } else if (ex === 'gcd') {
      $('gin').value = chip.dataset.val || '';
      doGcd();
    } else if (ex === 'prime') {
      $('pin').value = chip.dataset.val || '';
      doPrime();
    } else if (ex === 'quad') {
      $('qa').value = chip.dataset.a || '1';
      $('qb').value = chip.dataset.b || '0';
      $('qc').value = chip.dataset.c || '0';
      doQuad();
    } else if (ex === 'frac') {
      $('fn').value = chip.dataset.n || '1';
      $('fd').value = chip.dataset.d || '1';
      doFrac();
    } else if (ex === 'stats') {
      $('stin').value = chip.dataset.val || '';
      doStats();
    } else if (ex === 'base') {
      $('bin').value = chip.dataset.val || '';
      $('bfrom').value = chip.dataset.base || '10';
      doBase();
    } else if (ex === 'ai') {
      $('qin').value = chip.dataset.q || '';
      ask();
    }
  });
});

// Render static textbook formulas with KaTeX
if (window.renderMathInElement) {
  renderMathInElement(document.body, {
    delimiters: [
      { left: '$$', right: '$$', display: true },
      { left: '$', right: '$', display: false }
    ]
  });
}

document.querySelector('nav button').click();
