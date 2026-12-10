// Renders a job folder: <job>/timeline.json (+ assets referenced by relative path inside <job>).
// Usage:
//   node render.mjs <job> --stills [--at 1.5,4.2] [--scale 0.5]   -> <job>/qa/still-*.png (one per scene + extra times)
//   node render.mjs <job> [--out <file.mp4>] [--crf 18]          -> <job>/out/video.mp4
import {bundle} from '@remotion/bundler';
import {renderMedia, renderStill, selectComposition} from '@remotion/renderer';
import fs from 'node:fs';
import path from 'node:path';
import {fileURLToPath} from 'node:url';

const here = path.dirname(fileURLToPath(import.meta.url));
const args = process.argv.slice(2);
const job = path.resolve(args[0] ?? '.');
const opt = (k, d) => {
  const i = args.indexOf(k);
  return i >= 0 ? args[i + 1] : d;
};
const has = (k) => args.includes(k);
const startDir = process.cwd();
// Remotion downloads Chrome Headless Shell into <cwd>/.remotion, so always run from the engine folder.
process.chdir(here);

const readJson = (p) => JSON.parse(fs.readFileSync(p, 'utf8').replace(/^\uFEFF/, ''));
const timeline = readJson(path.join(job, 'timeline.json'));
let words = timeline.captions?.words;
if (!words && timeline.captions?.src) {
  words = readJson(path.join(job, timeline.captions.src));
  if (!Array.isArray(words)) words = words.words ?? [];
}
const inputProps = {timeline, words: words ?? []};

const sceneStarts = () => {
  let c = 0;
  return timeline.scenes.map((s) => {
    const st = s.start ?? c;
    c = st + s.duration;
    return st;
  });
};

console.log('bundling...');
const serveUrl = await bundle({entryPoint: path.join(here, 'src', 'index.ts'), publicDir: job, onProgress: () => {}});
const composition = await selectComposition({serveUrl, id: 'Video', inputProps});
const fps = composition.fps;
console.log(`composition: ${composition.width}x${composition.height} ${fps}fps ${(composition.durationInFrames / fps).toFixed(2)}s`);

if (has('--stills')) {
  const qa = path.join(job, 'qa');
  fs.mkdirSync(qa, {recursive: true});
  for (const f of fs.readdirSync(qa)) if (f.startsWith('still-')) fs.unlinkSync(path.join(qa, f));
  const starts = sceneStarts();
  const times = timeline.scenes.map((s, i) => starts[i] + Math.min(s.duration * 0.6, 1.4));
  const extra = (opt('--at', '') || '').split(',').filter(Boolean).map(Number);
  const all = [...times, ...extra].map((t) => Math.min(composition.durationInFrames - 1, Math.max(0, Math.round(t * fps))));
  const scale = Number(opt('--scale', '0.5'));
  let n = 0;
  for (const frame of all) {
    n += 1;
    const out = path.join(qa, `still-${String(n).padStart(2, '0')}-${(frame / fps).toFixed(1)}s.png`);
    await renderStill({serveUrl, composition, frame, output: out, inputProps, scale, imageFormat: 'png'});
    console.log(out);
  }
} else {
  const out = path.resolve(startDir, opt('--out', path.join(job, 'out', 'video.mp4')));
  fs.mkdirSync(path.dirname(out), {recursive: true});
  let last = -1;
  await renderMedia({
    serveUrl, composition, inputProps, codec: 'h264', audioCodec: 'aac', crf: Number(opt('--crf', '18')),
    imageFormat: 'jpeg', jpegQuality: 92, outputLocation: out, overwrite: true,
    onProgress: ({progress}) => {
      const p = Math.floor(progress * 10);
      if (p !== last) {
        last = p;
        console.log(`render ${p * 10}%`);
      }
    },
  });
  console.log(`saved ${out}`);
}
