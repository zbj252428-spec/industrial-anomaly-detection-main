const fs = require('fs');
const vm = require('vm');
const path = 'C:/Users/34770/Doubao/chats/2026-11-30/new-chat-4/calculator.html';

const html = fs.readFileSync(path, 'utf8');
const m = html.match(/<script>([\s\S]*?)<\/script>/);
if (!m) { console.log('NO SCRIPT'); process.exit(1); }
const code = m[1];

function mkEl(name) {
  const el = {
    _name: name,
    textContent: '',
    innerHTML: '',
    className: '',
    style: {},
    children: [],
    attrs: {},
    listeners: {},
    classList: {
      add() {}, remove() {}, contains() { return false; }
    },
    addEventListener(t, fn) { (this.listeners[t] = this.listeners[t] || []).push(fn); },
    appendChild(c) { this.children.push(c); },
    setAttribute(k, v) { this.attrs[k] = v; },
    getAttribute(k) { return this.attrs[k]; },
    querySelector() { return mkEl('btn'); },
    closest() { return null; },
    select() {},
  };
  Object.defineProperty(el, 'scrollWidth', { get() { return (el.textContent || '').length * 10; } });
  el.scrollLeft = 0;
  return el;
}

const els = {};
['out','expr','pad','tapeList','tapeEmpty','tapeClear','toast'].forEach(id => els[id] = mkEl(id));

const docListeners = {};
const document = {
  getElementById(id) { return els[id]; },
  createElement(tag) { return mkEl(tag); },
  addEventListener(t, fn) { (docListeners[t] = docListeners[t] || []).push(fn); },
  body: { appendChild() {}, removeChild() {} },
  execCommand() { return true; },
};

const storage = {};
const localStorage = {
  getItem(k) { return storage[k] === undefined ? null : storage[k]; },
  setItem(k, v) { storage[k] = String(v); },
};

const sandbox = {
  document, localStorage, console,
  navigator: {},
  setTimeout, clearTimeout,
  Intl, JSON, Math, parseFloat, isNaN, isFinite, String, Array, Object,
};
vm.createContext(sandbox);
vm.runInContext(code, sandbox, { filename: 'calc.js' });

const kd = docListeners['keydown'];
if (!kd) { console.log('NO KEYDOWN HANDLER'); process.exit(1); }
const onKey = kd[0];

function press(k) { onKey({ key: k, preventDefault() {} }); }

const padHandler = (els.pad.listeners['click'] || [])[0];
function clickKey(k) {
  const btn = { getAttribute: (a) => (a === 'data-k' ? k : null) };
  padHandler({ target: { closest: () => btn } });
}
function seq(keys) { keys.split(' ').forEach(press); }
function out() { return els.out.textContent; }
function expr() { return els.expr.textContent; }

let pass = 0, fail = 0;
function eq(actual, expected, label) {
  if (String(actual) === String(expected)) { pass++; }
  else { fail++; console.log('FAIL [' + label + '] got=' + JSON.stringify(actual) + ' want=' + JSON.stringify(expected)); }
}

// 1 basic add
seq('Escape'); seq('7 * 3 Enter');
eq(out(), '21', '7*3');
eq(expr(), '7 × 3 =', 'expr 7*3');

// 2 float precision
seq('Escape'); seq('0 . 1 + 0 . 2 Enter');
eq(out(), '0.3', '0.1+0.2');

// 3 chain left to right
seq('Escape'); seq('2 + 3 * 4 Enter');
eq(out(), '20', '2+3*4 sequential');

// 4 divide by zero
seq('Escape'); seq('9 / 0 Enter');
eq(out(), '错误', 'div0');

// 5 recover after error
seq('5');
eq(out(), '5', 'recover after error');

// 6 grouping
seq('Escape'); seq('1 2 3 4 * 1 0 0 0 Enter');
eq(out(), '1,234,000', 'grouping');

// 7 AC
seq('Escape');
eq(out(), '0', 'ac');

// 8 backspace
seq('Escape'); seq('1 2 3 Backspace');
eq(out(), '12', 'backspace');

// 9 percent
seq('Escape'); seq('5 0 %');
eq(out(), '0.5', 'percent');

// 10 negate via click
seq('Escape'); seq('5'); clickKey('neg');
eq(out(), '-5', 'negate');

// 11 dot start
seq('Escape'); seq('. 5 + . 5 Enter');
eq(out(), '1', 'dot start');

// 12 repeat equals does nothing weird
seq('Escape'); seq('6 + 4 Enter Enter');
eq(out(), '10', 'double equals');

// 13 operator replace
seq('Escape'); seq('8 + - 2 Enter');
eq(out(), '6', 'replace operator');

// 14 long number shrink no crash
seq('Escape'); seq('9 9 9 9 9 9 9 9 9 9 9 9');
eq(out().replace(/,/g,'').length, 12, 'max 12 digits');

// 15 divide
seq('Escape'); seq('1 0 / 4 Enter');
eq(out(), '2.5', '10/4');

// 16 large exponential
seq('Escape'); seq('9 9 9 9 9 9 * 9 9 9 9 9 9 Enter');
console.log('large =>', out());

// 17 decimal trailing
seq('Escape'); seq('1 . 5 * 2 Enter');
eq(out(), '3', '1.5*2');

// 18 tape entries
eq(els.tapeList.children.length > 0, true, 'tape has items');

console.log('\nPASS=' + pass + ' FAIL=' + fail);

