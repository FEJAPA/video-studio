// Watches a drawn scene the way a viewer would and lists what is broken, before it is recorded.
//   node scene_check.mjs <scene.html> --video <s> [--words captions.json] [--captions 1000-1300|none] [--size 1080x1920] [--sheet out.png]
// Prints JSON: problems (fix) and warnings (fix or keep on purpose), each with the time and the element.
// The sheet shows one frame per finding with the element framed in red.
//
// Mark what is intentional on the element (it also covers its children):  data-ok="frame overlap contrast small read band"
// State what must happen, and it is checked against the drawing (and against the voice, with --words):
//   window.expect = [{see: '.price', by: 1.2}, {see: '.tag', word: 'invisível'}, {see: '.a', before: '.b'}]
import {spawnSync} from 'node:child_process';
import fs from 'node:fs';
import os from 'node:os';
import path from 'node:path';
import {SAME, blank, differ, launch, openPage} from './lib/browser.mjs';

const [src, ...rest] = process.argv.slice(2);
const opt = (k, d) => (rest.includes(k) ? rest[rest.indexOf(k) + 1] : d);
const seconds = Number(opt('--video', '0'));
if (!src || !seconds) {
  console.error('usage: node scene_check.mjs <scene.html> --video <seconds> [--words captions.json] [--captions 1000-1300|none] [--sheet out.png]');
  process.exit(2);
}
const [width, height] = opt('--size', '1080x1920').split('x').map(Number);
const vertical = width === 1080 && height === 1920;
const band = !vertical || opt('--captions', '1000-1300') === 'none' ? null : opt('--captions', '1000-1300').split('-').map(Number);
const safe = vertical ? {x0: 80, x1: 940, y0: 250, y1: 1440} : null;
if (opt('--words') && !fs.existsSync(opt('--words'))) {
  console.error(`not found: ${opt('--words')}`);
  process.exit(2);
}
const words = opt('--words') ? [JSON.parse(fs.readFileSync(opt('--words'), 'utf8').replace(/^\uFEFF/, ''))].flatMap((w) => w.words ?? w) : null;

// In the page: every visible block of text with its box, colour and what covers it.
const survey = () => {
  const W = innerWidth;
  const H = innerHeight;
  const name = (el) => (el.id ? `#${el.id}` : `${el.tagName.toLowerCase()}${[...el.classList].slice(0, 2).map((c) => `.${c}`).join('')}`);
  const okOf = (el) => {
    let s = '';
    for (let e = el; e; e = e.parentElement) s += ` ${e.dataset?.ok ?? ''}`;
    return s.split(/\s+/).filter(Boolean);
  };
  const out = [];
  const media = [...document.querySelectorAll('img,video,canvas,svg')].some((e) => {
    const r = e.getBoundingClientRect();
    return r.width * r.height > 2000 && r.right > 0 && r.bottom > 0 && r.left < W && r.top < H && e.checkVisibility({opacityProperty: true, visibilityProperty: true});
  });
  if (!document.getElementById('__probe')) {
    const s = document.createElement('style');
    s.id = '__probe';
    s.textContent = '*{pointer-events:auto!important}';
    document.head.append(s);
  }
  // a block = the nearest ancestor that is not inline; words split into spans stay one block
  const blocks = new Map();
  const walk = document.createTreeWalker(document.body, NodeFilter.SHOW_TEXT);
  while (walk.nextNode()) {
    const n = walk.currentNode;
    const el = n.parentElement;
    if (/^(SCRIPT|STYLE|TITLE)$/.test(el.tagName) || el.closest('svg')) continue;
    let b = el;
    while (b.parentElement && b.parentElement !== document.body && /^inline/.test(getComputedStyle(b).display)) b = b.parentElement;
    if (!n.nodeValue.trim()) blocks.get(b)?.push(n); // the space between two word spans
    else blocks.set(b, [...(blocks.get(b) ?? []), n]);
  }
  for (const [b, nodes] of blocks) {
    window.__ids ??= new Map();
    if (!window.__ids.has(b)) window.__ids.set(b, window.__ids.size);
    let box = null;
    let text = '';
    let seen = 0;
    let area = 0;
    let covered = 0;
    let probes = 0;
    let coverer = '';
    let size = Infinity;
    let color = null;
    let gradient = false;
    let weight = 400;
    for (const n of nodes) {
      const el = n.parentElement;
      if (!n.nodeValue.trim()) {
        text += ' ';
        continue;
      }
      const c = getComputedStyle(el);
      let alpha = c.visibility === 'hidden' ? 0 : 1;
      let clip = {l: -1e6, t: -1e6, r: 1e6, b: 1e6};
      for (let e = el; e && e !== document.documentElement; e = e.parentElement) {
        const s = getComputedStyle(e);
        alpha *= Number(s.opacity);
        if (e !== document.body && (s.overflowX !== 'visible' || s.overflowY !== 'visible')) {
          const r = e.getBoundingClientRect();
          clip = {l: Math.max(clip.l, r.left), t: Math.max(clip.t, r.top), r: Math.min(clip.r, r.right), b: Math.min(clip.b, r.bottom)};
        }
      }
      if (alpha < 0.5) continue;
      const range = document.createRange();
      range.selectNodeContents(n);
      const rects = [...range.getClientRects()].filter((r) => r.width > 1 && r.height > 1);
      const own = el.offsetHeight ? el.getBoundingClientRect().height / el.offsetHeight : 1;
      for (const r of rects) {
        const v = {l: Math.max(r.left, clip.l), t: Math.max(r.top, clip.t), r: Math.min(r.right, clip.r), b: Math.min(r.bottom, clip.b)};
        area += r.width * r.height;
        if (v.r <= v.l || v.b <= v.t) continue;
        seen += (v.r - v.l) * (v.b - v.t);
        box = box ? {l: Math.min(box.l, v.l), t: Math.min(box.t, v.t), r: Math.max(box.r, v.r), b: Math.max(box.b, v.b)} : {...v};
        for (const f of [0.1, 0.35, 0.65, 0.9]) {
          const x = v.l + (v.r - v.l) * f;
          const y = (v.t + v.b) / 2;
          if (x < 0 || y < 0 || x >= W || y >= H) continue;
          probes += 1;
          const top = document.elementFromPoint(x, y);
          if (!top || b.contains(top) || top.contains(el)) continue;
          const s = getComputedStyle(top);
          const solid = /^(IMG|VIDEO|CANVAS)$/.test(top.tagName) || s.backgroundImage !== 'none' || !/, 0\)$|transparent/.test(s.backgroundColor);
          if (!solid || !top.checkVisibility({opacityProperty: true, visibilityProperty: true})) continue;
          covered += 1;
          coverer = name(top);
        }
      }
      if (!rects.length) continue;
      text += n.nodeValue;
      const px = parseFloat(c.fontSize) * own;
      if (px < size) size = px;
      weight = Number(c.fontWeight);
      const fill = c.webkitTextFillColor || c.color;
      if (/, 0\)$/.test(fill) || c.webkitBackgroundClip === 'text') gradient = true;
      color = {fill, alpha};
    }
    text = text.replace(/\s+/g, ' ').trim();
    if (!box || !text) continue;
    out.push({id: window.__ids.get(b), sel: name(b), text, ok: okOf(b), box, cut: area ? 1 - seen / area : 0, covered: probes ? covered / probes : 0, coverer, size, weight, color, gradient});
  }
  const running = document.getAnimations().filter((a) => a.playState === 'running').length;
  const visible = (window.expect ?? []).flatMap((e) => [e.see, e.before]).filter(Boolean).map((q) => {
    const el = document.querySelector(q);
    if (!el) return [q, false];
    const r = el.getBoundingClientRect();
    let a = getComputedStyle(el).visibility === 'hidden' ? 0 : 1;
    for (let e = el; e; e = e.parentElement) a *= Number(getComputedStyle(e).opacity);
    return [q, r.width * r.height > 4 && a >= 0.5 && r.right > 0 && r.left < W && r.bottom > 0 && r.top < H];
  });
  return {blocks: out, media, running, visible};
};

// In the page: contrast of each block against the pixels behind it (the text is hidden for the picture).
const contrast = async (png, blocks) => {
  const img = new Image();
  img.src = `data:image/png;base64,${png}`;
  await img.decode();
  const cv = document.createElement('canvas');
  cv.width = img.width;
  cv.height = img.height;
  const g = cv.getContext('2d', {willReadFrequently: true});
  g.drawImage(img, 0, 0);
  const lin = (v) => (v / 255 <= 0.03928 ? v / 255 / 12.92 : ((v / 255 + 0.055) / 1.055) ** 2.4);
  const lum = (r, gr, b) => 0.2126 * lin(r) + 0.7152 * lin(gr) + 0.0722 * lin(b);
  return blocks.map((b) => {
    const x = Math.max(0, Math.floor(b.box.l));
    const y = Math.max(0, Math.floor(b.box.t));
    const w = Math.min(cv.width, Math.ceil(b.box.r)) - x;
    const h = Math.min(cv.height, Math.ceil(b.box.b)) - y;
    const m = (b.color.fill.match(/[\d.]+/g) ?? []).map(Number);
    if (w < 2 || h < 2 || m.length < 3) return null;
    const d = g.getImageData(x, y, w, h).data;
    const a = (m[3] ?? 1) * b.color.alpha;
    const ratios = [];
    const step = Math.max(1, Math.floor(Math.sqrt((w * h) / 600)));
    for (let j = 0; j < h; j += step)
      for (let i = 0; i < w; i += step) {
        const k = (j * w + i) * 4;
        const bg = lum(d[k], d[k + 1], d[k + 2]);
        const fg = lum(m[0] * a + d[k] * (1 - a), m[1] * a + d[k + 1] * (1 - a), m[2] * a + d[k + 2] * (1 - a));
        ratios.push((Math.max(bg, fg) + 0.05) / (Math.min(bg, fg) + 0.05));
      }
    ratios.sort((p, q) => p - q);
    return ratios[Math.floor(ratios.length * 0.15)];
  });
};

const found = new Map(); // key -> {level, msg, times, box}
const add = (level, kind, b, t, msg, weight = 1) => {
  const key = `${kind}|${b ? `${b.id}` : msg}`;
  const f = found.get(key) ?? {level, kind, sel: b?.sel, text: b?.text.slice(0, 40), times: [], worst: -1};
  f.times.push(t);
  if (weight > f.worst) Object.assign(f, {worst: weight, msg, at: t, box: b?.box, level});
  found.set(key, f);
};
const r1 = (x) => Math.round(x * 10) / 10;

let browser;
let code = 0;
try {
  browser = await launch();
  const size = {width, height};
  const pages = await Promise.all(Array.from({length: Math.min(4, Math.max(1, Math.floor(os.cpus().length / 4)))}, () => openPage(browser, src, size)));
  const helper = await blank(browser);
  if (!(await pages[0].run('typeof window.seek === "function"'))) throw new Error('the page does not define window.seek(t) (kit.shot does it for you)');

  // 1. Text, ten times a second.
  const step = Math.max(0.1, seconds / 600);
  const times = [];
  for (let t = 0; t < seconds; t += step) times.push(Math.round(t * 1000) / 1000);
  const frames = new Array(times.length);
  let next = 0;
  const each = (list, job) => {
    next = 0;
    return Promise.all(pages.map(async (p) => {
      while (next < list.length) {
        const i = next++;
        await job(p, list[i], i);
      }
    }));
  };
  await each(times, async (p, t, i) => {
    await p.seek(t);
    frames[i] = await p.run(`(${survey})()`);
  });

  const base = new Map(); // smallest size of each block: well above it, the camera went in and cropping is the point
  for (const {blocks} of frames) for (const b of blocks) base.set(b.id, Math.min(base.get(b.id) ?? Infinity, b.size));
  const lives = new Map(); // block id -> windows of time on screen
  frames.forEach(({blocks, running}, i) => {
    const t = times[i];
    if (running) add('problem', 'clock', null, t, 'a CSS animation or transition is running: it does not follow window.seek. Compute the style from t instead');
    for (const b of blocks) {
      const life = lives.get(b.id) ?? lives.set(b.id, []).get(b.id);
      const last = life[life.length - 1];
      if (last && i - last.end <= 1) Object.assign(last, {end: i, b: b.text.length > last.b.text.length ? b : last.b});
      else life.push({start: i, end: i, b});
      const free = (k) => b.ok.includes(k);
      const {l, t: top, r, b: bottom} = b.box;
      const near = b.size > base.get(b.id) * 1.2;
      const gone = r <= 0 || l >= width || bottom <= 0 || top >= height;
      const over = Math.max(-l, r - width, -top, bottom - height);
      if (gone) continue;
      if (near || free('frame')) {
        // the crop is intended
      } else if (over > 4) add('problem', 'frame', b, t, `text runs ${Math.round(over)} px outside the frame`, over);
      else if (safe) {
        const out = Math.max(safe.x0 - l, r - safe.x1, safe.y0 - top, bottom - safe.y1);
        if (out > 24) add('warning', 'safe', b, t, `text ${Math.round(out)} px outside the safe box (x 80-940, y 250-1440)`, out);
      }
      if (b.cut > 0.06 && !free('overlap')) add('problem', 'cut', b, t, `${Math.round(b.cut * 100)}% of the text is cut off by its container`, b.cut);
      if (b.covered >= 0.25 && !free('overlap')) add('problem', 'covered', b, t, `${Math.round(b.covered * 100)}% of the text is behind ${b.coverer}`, b.covered);
      if (b.size < 28 && !free('small')) add('problem', 'small', b, t, `text is ${Math.round(b.size)} px: unreadable on a phone (28 minimum, 44 for what must be read)`, 100 - b.size);
      if (band && top < band[1] && bottom > band[0] && !free('band')) add('warning', 'band', b, t, `text in the caption band (y ${band[0]}-${band[1]})`, Math.min(bottom, band[1]) - Math.max(top, band[0]));
      for (const o of blocks) {
        if (o.id <= b.id || o.ok.includes('overlap') || free('overlap')) continue;
        const w = Math.min(r, o.box.r) - Math.max(l, o.box.l);
        const h = Math.min(bottom, o.box.b) - Math.max(top, o.box.t) - 0.12 * (b.size + o.size); // line boxes are taller than the letters
        if (w <= 0 || h <= 0) continue;
        const share = (w * h) / Math.min((r - l) * (bottom - top), (o.box.r - o.box.l) * (o.box.b - o.box.t));
        if (share > 0.15 && b.covered < 0.25 && o.covered < 0.25) add('problem', `over${o.id}`, b, t, `text overlaps "${o.text.slice(0, 30)}"`, share);
      }
    }
  });
  // A crossing that lasts less than 0.4 s is a move, not a layout.
  for (const [k, f] of found) if (f.sel && f.kind !== 'small' && f.times.length * step < 0.4) found.delete(k);

  // 2. Time to read.
  for (const life of lives.values())
    for (const {start, end, b} of life) {
      const n = b.text.split(' ').length;
      const need = n <= 2 ? 0.4 : 0.75 * (0.5 + 0.3 * n);
      const shown = (end - start + 1) * step;
      if (shown + step < need && !b.ok.includes('read')) add('warning', `read${start}`, b, times[start], `${n} words on screen for ${r1(shown)} s; a first reading takes ${r1(need)} s`);
    }

  // 3. The picture: first frame, stillness, contrast.
  if (!frames[0].blocks.length && !frames[0].media) add('problem', 'first', null, 0, 'the first frame is empty, and it is the cover on most feeds');
  const looks = [];
  for (let t = 0.05; t < seconds; t += 0.5) looks.push(t);
  const prints = new Array(looks.length);
  await each(looks, async (p, t, i) => {
    await p.seek(t);
    prints[i] = (await p.shot({format: 'jpeg', quality: 60})).toString('base64');
  });
  let still = 0;
  for (let i = 1; i <= looks.length; i++) {
    if (i < looks.length && prints[i] === prints[still]) continue;
    const len = (i - 1 - still) * 0.5;
    if (len >= 4) add('warning', `still${still}`, null, r1(looks[still]), `nothing moves for ${r1(len)} s: add a slow push-in or the next step of the idea`);
    still = i;
  }
  const samples = Math.min(14, Math.max(4, Math.round(seconds / 2)));
  const looked = Array.from({length: samples}, (_, i) => times[Math.floor(((i + 0.6) / samples) * times.length)]);
  await each(looked, async (p, t) => {
      await p.seek(t);
      const list = (await p.run(`(${survey})()`)).blocks.filter((b) => !b.gradient && !b.ok.includes('contrast') && b.covered < 0.25);
      await p.run(`document.getElementById('__probe').textContent='*{pointer-events:auto!important;-webkit-text-fill-color:transparent!important;text-shadow:none!important;-webkit-text-stroke-color:transparent!important}'`);
      const png = (await p.shot()).toString('base64');
      await p.run(`document.getElementById('__probe').textContent='*{pointer-events:auto!important}'`);
      const ratios = await helper.run(`(${contrast})(${JSON.stringify(png)}, ${JSON.stringify(list)})`);
      ratios.forEach((ratio, i) => {
        const b = list[i];
        const need = b.size >= 66 || (b.size >= 52 && b.weight >= 700) ? 3 : 4.5; // a 1080 px frame is shown at about a third of its size
        if (ratio && ratio < need) add(ratio < need * 0.66 ? 'problem' : 'warning', 'contrast', b, t, `contrast ${r1(ratio)}:1 with what is behind (needs ${need}:1)`, 10 - ratio);
      });
    });

  // 4. Same moment, different path.
  for (const share of [0.3, 0.7]) {
    const t = times[Math.floor(times.length * share)];
    await pages[0].seek(0);
    await pages[0].seek(t);
    const a = await pages[0].shot();
    await pages[0].seek(seconds * 0.97);
    await pages[0].seek(t);
    if ((await differ(helper, a, await pages[0].shot())) > SAME) add('problem', 'path', null, t, 'this moment looks different when reached from later: the drawing keeps state or uses a clock or Math.random (use kit.rng)');
  }

  // 5. What the author promised.
  const first = (q) => {
    const i = frames.findIndex((f) => f.visible.some(([k, v]) => k === q && v));
    return i < 0 ? null : times[i];
  };
  const plain = (s) => s.toLowerCase().normalize('NFD').replace(/[^\p{L}\p{N}]/gu, '');
  for (const e of (await pages[0].run('window.expect ?? []'))) {
    const t = first(e.see);
    const say = (msg) => add('problem', 'expect', null, t ?? 0, msg);
    if (t === null) say(`${e.see} never appears`);
    else if (e.by !== undefined && t > e.by + step) say(`${e.see} appears at ${r1(t)} s, expected by ${e.by} s`);
    else if (e.before && !(t < (first(e.before) ?? Infinity))) say(`${e.see} does not appear before ${e.before}`);
    else if (e.word && words) {
      const hits = words.filter((w) => plain(w.text) === plain(e.word));
      const w = hits[(e.nth ?? 1) - 1];
      if (!w) say(`"${e.word}" is not in the captions`);
      else if (t < w.start - 0.5 || t > w.end + 0.4) say(`${e.see} appears at ${r1(t)} s, but "${e.word}" is said at ${r1(w.start)} s`);
    }
  }
  for (const p of pages) for (const i of p.issues) add('problem', 'load', null, 0, i);
  const missing = await pages[0].run(`(()=>{const c=document.createElement('canvas').getContext('2d'),w=(f)=>{c.font='80px '+f;return c.measureText('mwiQ&@1').width};
    const used=new Set([...document.querySelectorAll('body *')].filter(e=>[...e.childNodes].some(n=>n.nodeType===3&&n.nodeValue.trim())).map(e=>getComputedStyle(e).fontFamily.split(',')[0].trim()));
    return [...used].filter(f=>!/^(serif|sans-serif|monospace|system-ui|cursive|ui-\\w+)$/.test(f)&&w(f+',monospace')===w('monospace')&&w(f+',serif')===w('serif'))})()`);
  for (const f of missing) add('problem', 'font', null, 0, `font ${f} is not available: the text shows in a fallback font`);

  const list = [...found.values()].sort((a, b) => (a.level === b.level ? a.at - b.at : a.level === 'problem' ? -1 : 1));
  const line = (f) => `${r1(f.at)}s ${f.sel ? `${f.sel} "${f.text}": ` : ''}${f.msg}`;
  const pick = (level) => {
    const all = [...new Set(list.filter((f) => f.level === level).map(line))];
    return all.length > 12 ? [...all.slice(0, 12), `... and ${all.length - 12} more`] : all;
  };
  const report = {seconds, problems: pick('problem'), warnings: pick('warning')};

  // 6. One picture per finding.
  const shown = list.filter((f) => f.box).slice(0, 8);
  if (shown.length && opt('--sheet') !== 'none') {
    const tmp = fs.mkdtempSync(path.join(os.tmpdir(), 'video-studio-check-'));
    for (const [i, f] of shown.entries()) {
      await pages[0].seek(f.at);
      await pages[0].run(`(()=>{const d=document.createElement('div');d.id='__box';d.style.cssText='position:fixed;z-index:2147483647;border:8px solid #f00;left:${f.box.l - 12}px;top:${f.box.t - 12}px;width:${f.box.r - f.box.l + 8}px;height:${f.box.b - f.box.t + 8}px';document.documentElement.append(d)})()`);
      fs.writeFileSync(path.join(tmp, `f${i}.png`), await pages[0].shot());
      await pages[0].run(`document.getElementById('__box').remove()`);
    }
    const sheet = path.resolve(opt('--sheet', path.join(path.dirname(src), 'scene-check.png')));
    const cols = Math.min(4, shown.length);
    const r = spawnSync('ffmpeg', ['-v', 'error', '-y', '-i', path.join(tmp, 'f%d.png'), '-vf', `scale=360:-1,tile=${cols}x${Math.ceil(shown.length / cols)}:padding=8:color=0x222222`, '-frames:v', '1', sheet]);
    if (r.status === 0) report.sheet = sheet;
    else report.warnings.push(r.error ? 'no sheet: ffmpeg is not on the PATH' : `no sheet: ${r.stderr}`);
    fs.rmSync(tmp, {recursive: true, force: true});
  }
  console.log(JSON.stringify(report, null, 1));
  code = report.problems.length ? 1 : 0;
} catch (e) {
  console.error(e.message);
  code = 2;
}
await browser?.close();
process.exit(code);
