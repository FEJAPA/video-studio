// Drives the headless Chrome that Remotion downloads into ~/.video-studio/engine. Shared by shot.mjs and scene_check.mjs.
import {spawn} from 'node:child_process';
import fs from 'node:fs';
import os from 'node:os';
import path from 'node:path';
import {fileURLToPath, pathToFileURL} from 'node:url';

const here = path.dirname(fileURLToPath(import.meta.url));
export const sleep = (ms) => new Promise((r) => setTimeout(r, ms));

const findChrome = () => {
  const home = process.env.VIDEO_STUDIO_HOME ?? path.join(os.homedir(), '.video-studio');
  const root = path.join(home, 'engine', 'node_modules', '.remotion');
  const exe = fs.existsSync(root) && fs.readdirSync(root, {recursive: true}).find((f) => /^(chrome-)?headless[-_]shell(\.exe)?$/.test(path.basename(f)) && fs.statSync(path.join(root, f)).isFile());
  if (!exe) throw new Error('headless Chrome not found. Run in the engine folder: npx remotion browser ensure');
  return path.join(root, exe);
};

export const isWeb = (src) => /^(https?:\/\/|data:)/.test(src);
export const toUrl = (src) => (isWeb(src) ? src : pathToFileURL(path.resolve(src)).href);

export const launch = async () => {
  const profile = fs.mkdtempSync(path.join(os.tmpdir(), 'video-studio-shot-'));
  const chrome = spawn(findChrome(), ['--remote-debugging-port=0', `--user-data-dir=${profile}`, '--hide-scrollbars', '--force-color-profile=srgb', 'about:blank'], {stdio: ['ignore', 'ignore', 'pipe']});
  const endpoint = await new Promise((resolve, reject) => {
    let log = '';
    chrome.stderr.on('data', (d) => {
      log += d;
      const m = log.match(/ws:\/\/\S+/);
      if (m) resolve(m[0]);
    });
    chrome.on('error', reject);
    chrome.on('exit', () => reject(new Error(`Chrome closed: ${log.slice(-300)}`)));
  });
  if (typeof WebSocket === 'undefined') throw new Error(`Node ${process.versions.node} is too old: install Node 22 or newer`);
  const ws = new WebSocket(endpoint);
  await new Promise((r) => ws.addEventListener('open', r));
  let id = 0;
  const waiting = new Map();
  const listeners = new Map(); // sessionId -> (method, params) => void
  const abort = (msg) => {
    for (const {reject} of waiting.values()) reject(new Error(msg));
    waiting.clear();
  };
  chrome.on('exit', () => abort('Chrome closed'));
  ws.addEventListener('message', ({data}) => {
    const m = JSON.parse(data);
    if (!m.id) return listeners.get(m.sessionId)?.(m.method, m.params);
    const w = waiting.get(m.id);
    waiting.delete(m.id);
    if (m.error) w?.reject(new Error(m.error.message));
    else w?.resolve(m.result);
  });
  const send = (method, params = {}, sessionId = undefined) =>
    new Promise((resolve, reject) => {
      id += 1;
      waiting.set(id, {resolve, reject});
      ws.send(JSON.stringify({id, method, params, sessionId}));
    });
  const close = () =>
    new Promise((resolve) => {
      chrome.on('exit', () => {
        try {
          fs.rmSync(profile, {recursive: true, force: true, maxRetries: 5});
        } catch {} // Windows can hold the temp profile for a moment; the system cleans it later
        resolve();
      });
      chrome.kill();
    });
  return {send, listeners, close};
};

// Runs in the page after every seek: fonts and pictures the new moment needs must be there before the shot.
const settle = async () => {
  const wanted = new Map();
  const walk = document.createTreeWalker(document.body, NodeFilter.SHOW_TEXT);
  while (walk.nextNode()) {
    const text = walk.currentNode.nodeValue.trim();
    const tag = walk.currentNode.parentElement.tagName;
    if (!text || tag === 'SCRIPT' || tag === 'STYLE') continue;
    const c = getComputedStyle(walk.currentNode.parentElement);
    const key = `${c.fontStyle} ${c.fontWeight} 40px ${c.fontFamily}`;
    wanted.set(key, (wanted.get(key) ?? '') + text);
  }
  window.__loaded ??= new Map();
  const jobs = [];
  for (const [font, text] of wanted) {
    const chars = [...new Set(text)].sort().join('');
    if (window.__loaded.get(font) === chars) continue;
    window.__loaded.set(font, chars);
    jobs.push(document.fonts.load(font, chars).catch(() => {}));
  }
  for (const i of document.images) if (!i.complete) jobs.push(i.decode().catch(() => {}));
  if (jobs.length) await Promise.race([Promise.all(jobs), new Promise((r) => setTimeout(r, 8000))]);
};

// Opens a page. Local files get scene-kit.js (window.kit) and the captions.json beside them or one folder up (window.WORDS). `issues` collects script errors and files that did not load.
export const openPage = async (browser, src, {width, height, scale = 1, wait = 800, scroll = 0}) => {
  const {targetId} = await browser.send('Target.createTarget', {url: 'about:blank'});
  const {sessionId} = await browser.send('Target.attachToTarget', {targetId, flatten: true});
  const cdp = (method, params) => browser.send(method, params, sessionId);
  const issues = [];
  const note = (m) => issues.includes(m) || issues.push(m);
  const urls = new Map();
  let onLoad;
  const loaded = new Promise((r) => (onLoad = r));
  browser.listeners.set(sessionId, (method, p) => {
    if (method === 'Page.loadEventFired') onLoad();
    else if (method === 'Runtime.exceptionThrown') note(`script error: ${(p.exceptionDetails.exception?.description ?? p.exceptionDetails.text).split('\n').slice(0, 2).join(' ')}`);
    else if (method === 'Runtime.consoleAPICalled' && p.type === 'error') note(`console error: ${p.args.map((a) => a.value ?? a.description).join(' ').slice(0, 200)}`);
    else if (method === 'Network.requestWillBeSent') urls.set(p.requestId, p.request.url);
    else if (method === 'Network.loadingFailed' && !p.canceled) note(`did not load: ${urls.get(p.requestId)} (${p.errorText})`);
    else if (method === 'Network.responseReceived' && p.response.status >= 400 && !/favicon/.test(p.response.url)) note(`did not load: ${p.response.url} (HTTP ${p.response.status})`);
  });
  await cdp('Page.enable');
  await cdp('Runtime.enable');
  await cdp('Network.enable');
  await cdp('Emulation.setFocusEmulationEnabled', {enabled: true});
  await cdp('Emulation.setDeviceMetricsOverride', {width, height, deviceScaleFactor: scale, mobile: width < 600});
  if (!isWeb(src)) {
    const dir = path.dirname(path.resolve(src));
    const words = [dir, path.dirname(dir)].map((d) => path.join(d, 'captions.json')).find((f) => fs.existsSync(f));
    const source = `window.WORDS = ${words ? fs.readFileSync(words, 'utf8') : '[]'};\n${fs.readFileSync(path.join(here, 'scene-kit.js'), 'utf8')}`;
    await cdp('Page.addScriptToEvaluateOnNewDocument', {source});
  }
  const nav = await cdp('Page.navigate', {url: toUrl(src)});
  if (nav.errorText) throw new Error(`cannot open ${src}: ${nav.errorText}`);
  await Promise.race([loaded, sleep(20000)]);
  const run = async (expression) => {
    const r = await cdp('Runtime.evaluate', {expression, awaitPromise: true, returnByValue: true});
    if (r.exceptionDetails) throw new Error(r.exceptionDetails.exception?.description ?? r.exceptionDetails.text);
    return r.result.value;
  };
  if (scroll) await run(`window.scrollTo(0, ${scroll})`);
  if (wait) await sleep(wait);
  return {
    issues,
    run,
    settle: () => run(`(${settle})()`),
    seek: async (t) => {
      try {
        await run(`(async()=>{await window.seek(${t});await (${settle})()})()`);
      } catch (e) {
        throw new Error(`seek(${t}) failed: ${e.message}`);
      }
    },
    shot: async (params = {format: 'png'}) => Buffer.from((await cdp('Page.captureScreenshot', params)).data, 'base64'),
  };
};

// Share of the picture that clearly differs between two PNG shots. Chrome redraws letter edges slightly differently
// depending on the zoom it came from, so equal pictures are not equal byte by byte: small, thin changes do not count.
const compare = async (a, b) => {
  const read = async (png) => {
    const i = new Image();
    i.src = `data:image/png;base64,${png}`;
    await i.decode();
    const c = new OffscreenCanvas(Math.ceil(i.width / 4), Math.ceil(i.height / 4));
    const g = c.getContext('2d');
    g.imageSmoothingQuality = 'high';
    g.drawImage(i, 0, 0, c.width, c.height);
    return g.getImageData(0, 0, c.width, c.height).data;
  };
  const [x, y] = [await read(a), await read(b)];
  let n = 0;
  for (let i = 0; i < x.length; i += 4) if (Math.abs(x[i] - y[i]) + Math.abs(x[i + 1] - y[i + 1]) + Math.abs(x[i + 2] - y[i + 2]) > 60) n += 1;
  return n / (x.length / 4);
};
export const blank = (browser) => openPage(browser, 'data:text/html,<body>', {width: 100, height: 100, wait: 0});
export const differ = async (helper, a, b) => (a.equals(b) ? 0 : helper.run(`(${compare})("${a.toString('base64')}","${b.toString('base64')}")`));
export const SAME = 0.0004;
