// Motion helpers for drawn scenes. shot.mjs and scene_check.mjs put them in every local page as window.kit.
// To open the page in a normal browser, add <script src=".../scene-kit.js"></script> and press play with kit.play().
// Everything is a pure function of t (seconds): no clocks, no memory of the last frame.
(() => {
  const clamp = (x, a = 0, b = 1) => Math.max(a, Math.min(b, x));
  const mix = (a, b, k) => a + (b - a) * k;

  // Curves by job. land: arrivals. glide: camera and colour. leave: exits. snap: UI that answers a click.
  const ease = {
    land: (x) => (x >= 1 ? 1 : 1 - 2 ** (-10 * x)),
    glide: (x) => (x < 0.5 ? 4 * x ** 3 : 1 - (-2 * x + 2) ** 3 / 2),
    leave: (x) => x ** 3,
    snap: (x) => 1 - (1 - x) ** 3,
    even: (x) => x,
  };
  // Progress 0..1 of a move that starts at `at` and takes `dur`.
  const go = (t, at, dur, curve = 'land') => (typeof curve === 'function' ? curve : ease[curve])(clamp((t - at) / dur));
  // Value between two numbers over the same move.
  const move = (t, at, dur, from, to, curve) => mix(from, to, go(t, at, dur, curve));
  // Spring from 0 to 1. bounce 0 = none, 0.2 = refined, 0.5 = playful. Use it on position and size, never on opacity.
  const spring = (t, at, {dur = 0.5, bounce = 0.2} = {}) => {
    const s = t - at;
    if (s <= 0) return 0;
    const z = clamp(1 - bounce, 0.05, 1);
    const w = 5 / (z * dur);
    if (z === 1) return 1 - Math.exp(-w * s) * (1 + w * s);
    const d = w * Math.sqrt(1 - z * z);
    return 1 - Math.exp(-z * w * s) * (Math.cos(d * s) + ((z * w) / d) * Math.sin(d * s));
  };
  // In at `from`, out at `to`: the exit takes half the time of the entrance.
  const hold = (t, from, to, dur = 0.3) => Math.min(go(t, from, dur, 'snap'), 1 - go(t, to - dur / 2, dur / 2, 'leave'));

  const rng = (seed = 1) => () => {
    seed = (seed + 0x6d2b79f5) | 0;
    let x = Math.imul(seed ^ (seed >>> 15), 1 | seed);
    x = (x + Math.imul(x ^ (x >>> 7), 61 | x)) ^ x;
    return ((x ^ (x >>> 14)) >>> 0) / 4294967296;
  };

  const once = (el, key, make) => ((el.__kit ??= {})[key] ??= make());

  // Splits the text of an element into word spans (kept between calls) and returns them.
  const words = (el) =>
    once(el, 'words', () => {
      const out = [];
      const walk = document.createTreeWalker(el, NodeFilter.SHOW_TEXT);
      const nodes = [];
      while (walk.nextNode()) nodes.push(walk.currentNode);
      for (const n of nodes) {
        const parts = n.nodeValue.split(/(\s+)/).filter(Boolean).map((w) => {
          if (/^\s+$/.test(w)) return document.createTextNode(w);
          const s = document.createElement('span');
          s.style.display = 'inline-block';
          s.textContent = w;
          out.push(s);
          return s;
        });
        n.replaceWith(...parts);
      }
      return out;
    });
  // Words come into focus one after the other, without sliding.
  const focus = (el, t, at, {step = 0.07, dur = 0.16, blur = 8} = {}) =>
    words(el).forEach((w, i) => {
      const k = go(t, at + i * step, dur, 'snap');
      w.style.opacity = k;
      w.style.filter = k < 1 ? `blur(${blur * (1 - k)}px)` : '';
    });
  // Types the text; the box keeps its final size, so nothing around it moves.
  const type = (el, k) => {
    const s = once(el, 'text', () => {
      const text = el.textContent;
      el.innerHTML = '<span></span><span style="visibility:hidden"></span>';
      return text;
    });
    const n = Math.round(s.length * clamp(k));
    el.children[0].textContent = s.slice(0, n);
    el.children[1].textContent = s.slice(n);
  };
  const count = (el, k, from, to, {decimals = 0, lang = 'pt-BR', prefix = '', suffix = ''} = {}) => {
    el.style.fontVariantNumeric = 'tabular-nums';
    el.textContent = prefix + mix(from, to, clamp(k)).toLocaleString(lang, {minimumFractionDigits: decimals, maximumFractionDigits: decimals}) + suffix;
  };
  // Highlighter behind text, also across line breaks.
  const mark = (el, k, color = '#FFE25A') =>
    Object.assign(el.style, {backgroundImage: `linear-gradient(${color},${color})`, backgroundRepeat: 'no-repeat', backgroundSize: `${clamp(k) * 100}% 100%`, boxDecorationBreak: 'clone', webkitBoxDecorationBreak: 'clone'});
  // Draws an SVG path; at 0 nothing shows, not even a round cap.
  const draw = (path, k) => {
    const len = once(path, 'len', () => path.getTotalLength() || 1);
    path.style.strokeDasharray = `${len} ${len * 1.2}`;
    path.style.strokeDashoffset = k <= 0 ? len * 1.1 : len * (1 - clamp(k));
  };
  // Largest font size at which the element fits maxWidth (and maxHeight). Measured once.
  const fit = (el, maxWidth, {maxHeight = Infinity, min = 44, max = 400} = {}) =>
    once(el, 'fit', () => {
      let lo = min;
      let hi = max;
      while (hi - lo > 1) {
        const s = (lo + hi) / 2;
        el.style.fontSize = `${s}px`;
        if (el.scrollWidth <= maxWidth && el.scrollHeight <= maxHeight) lo = s;
        else hi = s;
      }
      el.style.fontSize = `${lo}px`;
      return lo;
    });
  // Centre of an element in the coordinates of `stage`, before any transform.
  const centre = (el, stage) => {
    let x = el.offsetWidth / 2;
    let y = el.offsetHeight / 2;
    for (let e = el; e && e !== stage; e = e.offsetParent) {
      x += e.offsetLeft;
      y += e.offsetTop;
    }
    return {x, y};
  };
  // Camera: `stage` is a full-frame element. Each key looks at an element (or {x, y}) with a zoom, from `at`, taking `dur`.
  //   kit.camera(stage, t, [{at: 0}, {at: 2.4, look: '.price', zoom: 2.2, dur: 0.6}, {at: 5, zoom: 1}])
  const camera = (stage, t, keys, {frame = {x: 540, y: 845}} = {}) => {
    let cur = null;
    for (const k of keys) {
      const el = typeof k.look === 'string' ? stage.querySelector(k.look) : k.look instanceof Element ? k.look : null;
      const to = {...(el ? centre(el, stage) : k.look ?? frame), z: k.zoom ?? 1};
      const p = cur ? go(t, k.at, k.dur ?? 0.6, k.curve ?? 'glide') : 1;
      cur = cur ? {x: mix(cur.x, to.x, p), y: mix(cur.y, to.y, p), z: cur.z * (to.z / cur.z) ** p} : to;
    }
    stage.style.transformOrigin = '0 0';
    stage.style.transform = `translate(${frame.x - cur.x * cur.z}px,${frame.y - cur.y * cur.z}px) scale(${cur.z})`;
  };
  // The same camera for one big SVG world: put its string in the transform of the <g> that holds everything.
  //   g.setAttribute('transform', kit.view(t, [{at: 0, x: 930, y: 745, z: 1}, {at: 2, x: 760, y: 720, z: 2, dur: 0.5}]))
  const view = (t, keys, {frame = {x: 540, y: 745}} = {}) => {
    let c = null;
    for (const q of keys) {
      const p = c ? go(t, q.at, q.dur ?? 0.6, q.curve ?? 'glide') : 1;
      c = c ? {x: mix(c.x, q.x, p), y: mix(c.y, q.y, p), z: c.z * (q.z / c.z) ** p} : {...q};
    }
    return `translate(${frame.x - c.x * c.z} ${frame.y - c.y * c.z}) scale(${c.z})`;
  };

  // The voice. window.WORDS is filled from the captions.json of the job.
  const bare = (s) => s.toLowerCase().replace(/[.,:;!?"“”]/g, '');
  // Second at which a word starts to be said: kit.said('robô'), kit.said('claude', 2) for the second time.
  const said = (word, nth = 1) => {
    const w = (window.WORDS ?? []).filter((x) => bare(x.text) === bare(word))[nth - 1];
    if (!w) throw new Error(`"${word}" (${nth}) is not in captions.json`);
    return w.start;
  };
  // Captions drawn by the scene, as part of its own world (a sign, a label, a screen). Whole clauses, no orphan words.
  // Words that belong to what comes after them: a caption or a line should not end on one.
  const OPEN = new Set('a o as os um uma uns umas de do da dos das em no na nos nas num numa por pelo pela pra pro para com sem e ou que se mas ela ele eu você meu minha seu sua esse essa este esta mais the a an of in on at to for with and or but that if my your his her its this these is are it he she we you i'.split(' '));
  const grouped = new Map(); // by length: captions() may be called with other options in another shot
  const captions = (el, t, {color = '#fff', active = '#FFC400', max = 34, stay = false} = {}) => {
    if (!grouped.has(max)) grouped.set(max, (() => {
      const len = (g) => g.reduce((n, w) => n + w.text.length + 1, 0);
      const clauses = [[]];
      for (const w of window.WORDS ?? []) {
        clauses.at(-1).push(w);
        if (/[.:;?!,]$/.test(w.text)) clauses.push([]);
      }
      const halve = (g) => {
        if (len(g) <= max || g.length < 2) return [g];
        const cost = (i) => Math.abs(len(g.slice(0, i)) - len(g) / 2) + (OPEN.has(bare(g[i - 1].text)) ? 9 : 0) + (i === 1 || i === g.length - 1 ? 6 : 0);
        let i = 1;
        for (let j = 2; j < g.length; j++) if (cost(j) < cost(i)) i = j;
        return [...halve(g.slice(0, i)), ...halve(g.slice(i))];
      };
      const out = clauses.filter((g) => g.length).flatMap(halve);
      return out.map((g, i) => ({g, from: i ? g[0].start - 0.06 : 0, to: Math.min((out[i + 1]?.[0].start ?? 1e9) - 0.06, g.at(-1).end + 0.45)}));
    })());
    const groups = grouped.get(max);
    t = Math.floor(t * 30 + 1e-3) / 30; // text changes on whole frames, so motion blur never mixes two captions
    el.style.textWrap = 'balance'; // two even lines, not one long and one word
    const now = groups.find((q) => t >= q.from && t < q.to) ?? (stay && t >= groups.at(-1)?.from ? groups.at(-1) : undefined);
    el.replaceChildren(...(now?.g ?? []).flatMap((w, i, g) => {
      const s = document.createElement('span');
      s.textContent = w.text;
      s.style.whiteSpace = 'nowrap'; // never break inside a word such as raio-x
      s.style.color = t >= w.start - 0.03 && t < (g[i + 1]?.start ?? 1e9) - 0.03 ? active : color;
      return i ? [' ', s] : [s];
    }));
  };

  // The next world opens from a point (the thing that was clicked).
  const iris = (el, k, x = 540, y = 960) => (el.style.clipPath = k >= 1 ? 'none' : `circle(${clamp(k) * Math.hypot(Math.max(x, 1080 - x), Math.max(y, 1920 - y))}px at ${x}px ${y}px)`);

  // Shots. Each has its own time (0 at its start) and gets $ and $$ for its elements.
  const shots = [];
  const shot = (from, to, html, drawShot) => {
    const el = document.createElement('div');
    el.style.cssText = 'position:absolute;inset:0;overflow:hidden';
    if (typeof html === 'string') el.innerHTML = html;
    else el.append(html);
    document.body.append(el);
    shots.push({from, to, el, draw: drawShot});
    return el;
  };
  const drawShots = async (t) => {
    for (const s of shots) {
      const on = t >= s.from && t < s.to;
      s.el.style.display = on ? 'block' : 'none';
      if (on) await s.draw?.(t - s.from, (q) => s.el.querySelector(q), (q) => [...s.el.querySelectorAll(q)], s.el);
    }
  };
  window.seek ??= drawShots;
  const still = () => window.seek === drawShots && !shots.length; // nothing on the page follows t
  const play = (from = 0) => {
    const zero = performance.now() - from * 1000;
    const tick = () => {
      window.seek((performance.now() - zero) / 1000);
      requestAnimationFrame(tick);
    };
    tick();
  };

  window.kit = {clamp, mix, ease, go, move, spring, hold, rng, words, focus, type, count, mark, draw, fit, centre, camera, view, said, captions, iris, shot, shots, still, play};
})();
