// Screenshot of a web page or a local HTML file, to use as real material in a video.
//   node shot.mjs <url|file.html> <out.png> [--size 1080x1200] [--scale 1] [--wait 800] [--scroll 0] [--at <t>]
//   node shot.mjs <scene.html> <sheet.png> --size 1080x1920 --at 0,0.8,2.2,4.9 [--cols 5]   several moments in one image
//   node shot.mjs <scene.html> <out.mp4> --size 1080x1920 --video 12 [--fps 30] [--blur 4] [--from 0] [--workers 4]
// For --video the page defines window.seek(t): it draws the moment t (seconds) from scratch, so every frame is exact.
// Local pages get the helpers of scene-kit.js as window.kit; kit.shot() already defines window.seek.
// --blur N gives real motion blur (N pictures averaged per frame, N times slower): only for fast moves.
// --size is the page size in CSS px (use 430x760 --scale 2.5 for the mobile layout), --wait is ms after the page loads.
import {spawn, spawnSync} from 'node:child_process';
import fs from 'node:fs';
import os from 'node:os';
import path from 'node:path';
import {SAME, blank, differ, launch, openPage} from './lib/browser.mjs';

const [src, outArg, ...rest] = process.argv.slice(2);
if (!src || !outArg) {
  console.error('usage: node shot.mjs <url|file.html> <out.png|out.mp4> [--size 1080x1200] [--scale 1] [--wait 800] [--scroll 0] [--at t | --video s]');
  process.exit(2);
}
const opt = (k, d) => (rest.includes(k) ? rest[rest.indexOf(k) + 1] : d);
const num = (k, d) => Number(opt(k, d));
const [width, height] = opt('--size', '1080x1200').split('x').map(Number);
const page = {width, height, scale: num('--scale', 1), wait: num('--wait', 800), scroll: num('--scroll', 0)};
const out = path.resolve(outArg);
fs.mkdirSync(path.dirname(out), {recursive: true});

const record = async (browser, first, seconds) => {
  const fps = num('--fps', 30);
  const blur = Math.max(1, Math.round(num('--blur', 1)));
  const from = num('--from', 0);
  const frames = Math.round(seconds * fps);
  // half of the frame time is exposed, like a film camera at 180 degrees
  const time = (f, k = 0) => from + (f + (k / blur) * 0.5) / fps;
  let workers = Math.max(1, Math.min(Math.round(num('--workers', Math.min(6, Math.ceil(os.cpus().length / 4)))), Math.ceil(frames / 30)));
  const pages = [first];
  if (workers > 1) {
    pages.push(...(await Promise.all(Array.from({length: workers - 1}, () => openPage(browser, src, page)))));
    // Each page records one stretch, so a moment must look the same however it was reached.
    const helper = await blank(browser);
    for (const share of [0.35, 0.8]) {
      const t = time(Math.floor((frames - 1) * share));
      await pages[0].seek(from);
      await pages[0].seek(t);
      await pages[1].seek(from + seconds * 0.95);
      await pages[1].seek(t);
      if ((await differ(helper, await pages[0].shot(), await pages[1].shot())) > SAME) {
        console.error(`warning: the picture at ${t.toFixed(2)}s depends on what was drawn before it. Recording with one page; run scene_check.mjs.`);
        workers = 1;
        break;
      }
    }
  }
  const filters = [...(blur > 1 ? [`tmix=frames=${blur}`, `select='eq(mod(n,${blur}),${blur - 1})'`, `setpts=N/(${fps}*TB)`] : []), 'scale=out_color_matrix=bt709:out_range=tv'];
  const tmp = fs.mkdtempSync(path.join(os.tmpdir(), 'video-studio-rec-'));
  const ffmpeg = (args, stdin) => {
    const ff = spawn('ffmpeg', ['-y', '-v', 'error', ...args], {stdio: [stdin, 'inherit', 'inherit']});
    const done = new Promise((resolve, reject) => {
      ff.on('error', () => reject(new Error('ffmpeg not found on PATH')));
      ff.on('close', (c) => (c ? reject(new Error('ffmpeg could not write the video')) : resolve()));
    });
    done.catch(() => {});
    return {ff, done};
  };
  try {
    const part = (w) => path.join(tmp, `part${w}.mp4`);
    await Promise.all(
      pages.slice(0, workers).map(async (p, w) => {
        const start = Math.floor((frames * w) / workers);
        const end = Math.floor((frames * (w + 1)) / workers);
        const {ff, done} = ffmpeg(['-f', 'image2pipe', '-c:v', 'mjpeg', '-r', String(fps * blur), '-i', '-', '-vf', filters.join(','), '-r', String(fps), '-c:v', 'libx264', '-crf', '14', '-preset', 'fast', '-pix_fmt', 'yuv420p', '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-video_track_timescale', '90000', part(w)], 'pipe');
        ff.stdin.on('error', () => {});
        for (let f = Math.max(0, start - 3); f < start; f++) await p.seek(time(f)); // arrive in motion, like the page before it
        for (let f = start; f < end; f++)
          for (let k = 0; k < blur; k++) {
            await p.seek(time(f, k));
            if (!ff.stdin.write(await p.shot({format: 'jpeg', quality: 96}))) await Promise.race([new Promise((r) => ff.stdin.once('drain', r)), done]);
          }
        ff.stdin.end();
        await done;
      }),
    );
    if (workers === 1) fs.copyFileSync(part(0), out);
    else {
      fs.writeFileSync(path.join(tmp, 'list.txt'), Array.from({length: workers}, (_, w) => `file 'part${w}.mp4'`).join('\n'));
      await ffmpeg(['-f', 'concat', '-i', path.join(tmp, 'list.txt'), '-c', 'copy', '-movflags', '+faststart', out], 'ignore').done;
    }
  } finally {
    fs.rmSync(tmp, {recursive: true, force: true, maxRetries: 5});
  }
};

let browser;
let code = 0;
try {
  browser = await launch();
  const first = await openPage(browser, src, page);
  const broken = !/^https?:/.test(src) && first.issues.find((i) => i.startsWith('script error'));
  if (broken) throw new Error(`${broken}\nfix the page first: what comes after the error is not drawn`);
  const seconds = num('--video', 0);
  if (seconds) {
    if (!(await first.run('typeof window.seek === "function" && !window.kit?.still()'))) throw new Error('this page does not move: define window.seek(t) or use kit.shot() (references/drawn-scenes.md, section 3)');
    await record(browser, first, seconds);
  }
  else {
    const times = rest.includes('--at') ? opt('--at', '0').split(',').map(Number) : [];
    if (times.length > 1) {
      const pages = [first, ...(await Promise.all(Array.from({length: Math.min(4, times.length) - 1}, () => openPage(browser, src, page))))];
      const shots = [];
      await Promise.all(pages.map(async (p, w) => {
        for (let i = w; i < times.length; i += pages.length) {
          await p.seek(times[i]);
          shots[i] = await p.shot();
        }
      }));
      const cols = Math.min(num('--cols', 5), times.length);
      const r = spawnSync('ffmpeg', ['-y', '-v', 'error', '-f', 'image2pipe', '-c:v', 'png', '-i', '-', '-vf', `scale=${Math.min(480, Math.floor(2000 / cols))}:-2,tile=${cols}x${Math.ceil(times.length / cols)}:padding=8`, '-frames:v', '1', out], {input: Buffer.concat(shots)});
      if (r.status !== 0) throw new Error(r.error ? 'ffmpeg not found: put it on the PATH' : `ffmpeg could not write the sheet: ${r.stderr}`);
    } else {
      if (times.length) await first.seek(times[0]);
      else await first.settle();
      fs.writeFileSync(out, await first.shot());
    }
  }
  for (const i of first.issues.slice(0, 5)) console.error(`warning: ${i}`);
  console.log(out);
} catch (e) {
  console.error(e.message);
  code = 1;
}
await browser.close();
process.exit(code);
