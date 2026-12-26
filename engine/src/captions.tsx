import React from 'react';
import {interpolate, useCurrentFrame, useVideoConfig} from 'remotion';
import {clamp, norm, sp} from './anim';
import {useStudio} from './ctx';
import {font} from './fonts';
import type {Captions, Word} from './types';

type Chunk = {words: Word[]; start: number; end: number};

export const chunkWords = (words: Word[], maxWords: number): Chunk[] => {
  const chunks: Chunk[] = [];
  let cur: Word[] = [];
  const flush = () => {
    if (cur.length) chunks.push({words: cur, start: cur[0].start, end: cur[cur.length - 1].end});
    cur = [];
  };
  words.forEach((w, i) => {
    const prev = words[i - 1];
    if (cur.length && (cur.length >= maxWords || (prev && /[.!?;:,]$/.test(prev.text)) || (prev && w.start - prev.end > 0.4))) flush();
    cur.push(w);
  });
  flush();
  // hold each chunk until the next one starts (max +0.6 s)
  return chunks.map((c, i) => ({...c, end: Math.min(chunks[i + 1]?.start ?? c.end + 0.6, c.end + 0.6)}));
};

// Size at which the longest word still fits the caption area (900 px with the room it needs to grow).
let ruler: CanvasRenderingContext2D | null = null;
const fitSize = (texts: string[], family: string, weight: number, size: number) => {
  ruler ??= document.createElement('canvas').getContext('2d');
  if (!ruler) return size;
  ruler.font = `${weight} ${size}px ${family}`;
  const widest = Math.max(...texts.map((x) => ruler!.measureText(x).width + x.length * 0.5));
  return widest * 1.06 + size * 0.4 > 900 ? Math.floor((size * 900) / (widest * 1.06 + size * 0.4)) : size;
};

export const CaptionsView: React.FC<{c: Captions; words: Word[]}> = ({c, words}) => {
  const frame = useCurrentFrame();
  const {fps} = useVideoConfig();
  const {theme} = useStudio();
  const t = frame / fps;
  const preset = c.preset ?? 'karaoke-pop';
  const chunks = React.useMemo(() => chunkWords(words, c.maxWords ?? (preset === 'minimal' ? 6 : 3)), [words, c.maxWords, preset]);
  if (preset === 'none' || !words.length) return null;
  const hide = (c.hideDuring ?? []) as unknown[];
  const ranges = (hide.length === 2 && typeof hide[0] === 'number' ? [hide] : hide) as [number, number][];
  if (ranges.some((r) => Array.isArray(r) && t >= r[0] && t < r[1])) return null;
  const ch = chunks.find((k) => t >= k.start && t < k.end);
  if (!ch) return null;
  const cf = Math.round((t - ch.start) * fps);
  const keys = new Set((c.keywords ?? []).map(norm));
  const upper = c.upper ?? preset !== 'minimal';
  const fontFam = font(theme.captionFont, 'Montserrat');
  const size = fitSize(ch.words.map((w) => (upper ? w.text.toUpperCase() : w.text)), fontFam, preset === 'minimal' ? 700 : 900, c.size ?? (preset === 'minimal' ? 58 : 84));
  const accent = c.activeColor ?? theme.accent;
  const base = c.color ?? '#FFFFFF';
  const dark = /^#[0-9a-f]{6}$/i.test(base) && [1, 3, 5].reduce((sum, i) => sum + parseInt(base.slice(i, i + 2), 16), 0) < 330;
  const boxColor = c.box ?? (dark ? 'none' : 'rgba(0,0,0,0.62)');
  const enter = sp(cf, fps, {damping: 13, stiffness: 260});

  const wordEl = (w: Word, i: number) => {
    const active = t >= w.start && (t < w.end || i === ch.words.length - 1 || t < ch.words[i + 1].start);
    const spoken = t >= w.start;
    const isKey = w.emph || keys.has(norm(w.text));
    const wf = Math.max(0, Math.round((t - w.start) * fps));
    const txt = upper ? w.text.toUpperCase() : w.text;
    const st: React.CSSProperties = {display: 'inline-block', margin: `0 ${size * 0.2}px`, transition: 'none'};
    const stroke = {WebkitTextStroke: `${Math.round(size / 7)}px #000`, paintOrder: 'stroke fill' as const, textShadow: '0 6px 18px rgba(0,0,0,0.55)'};
    switch (preset) {
      case 'karaoke-pop': {
        const k = active ? 1 + 0.08 * Math.min(1, 6 / Math.max(1, txt.length)) * sp(wf, fps, {damping: 10, stiffness: 300}) : 1; // long words grow less so they never eat the word gap
        return <span key={i} style={{...st, ...stroke, color: active ? accent : isKey ? theme.accent2 : base, transform: `scale(${k})`}}>{txt}</span>;
      }
      case 'keyword-pop': {
        const k = isKey ? 1.22 : active ? 1.06 : 1;
        return <span key={i} style={{...st, ...stroke, color: isKey ? accent : base, fontSize: size * k, transform: `rotate(${isKey ? -3 : 0}deg)`}}>{txt}</span>;
      }
      case 'boxed-word':
        return (
          <span key={i} style={{...st, color: active ? '#111' : base, background: active ? accent : 'transparent', borderRadius: 16, padding: `0 ${size * 0.16}px`, textShadow: active ? 'none' : '0 6px 18px rgba(0,0,0,0.7)', transform: active ? `scale(${1 + 0.06 * Math.min(1, 6 / Math.max(1, txt.length)) * sp(wf, fps)}) rotate(-2deg)` : undefined}}>
            {txt}
          </span>
        );
      case 'bounce': {
        if (!spoken) return null;
        const k = sp(wf, fps, {damping: 9, stiffness: 280});
        return <span key={i} style={{...st, ...stroke, color: isKey ? accent : base, transform: `translateY(${interpolate(k, [0, 1], [40, 0])}px) scale(${interpolate(k, [0, 1], [0.5, 1])})`}}>{txt}</span>;
      }
      case 'typewriter': {
        if (!spoken) return null;
        const n = Math.ceil(interpolate(t, [w.start, Math.max(w.start + 0.05, w.end)], [0, txt.length], clamp));
        return <span key={i} style={{...st, ...stroke, color: isKey ? accent : base}}>{txt.slice(0, n)}</span>;
      }
      case 'neon':
        return <span key={i} style={{...st, color: '#fff', textShadow: `0 0 ${active ? 28 : 12}px ${accent}, 0 0 ${active ? 60 : 24}px ${accent}`, opacity: active ? 1 : 0.85}}>{txt}</span>;
      case 'minimal':
      default:
        return <span key={i} style={{...st, margin: `0 ${size * 0.1}px`, color: active ? accent : base}}>{txt}</span>;
    }
  };

  const box: React.CSSProperties =
    preset === 'minimal'
      ? {background: boxColor === 'none' ? undefined : boxColor, borderRadius: 22, padding: '14px 26px', fontWeight: 700, opacity: interpolate(cf, [0, 4], [0, 1], clamp)}
      : {fontWeight: 900, transform: preset === 'bounce' || preset === 'typewriter' ? undefined : `scale(${interpolate(enter, [0, 1], [0.82, 1])})`};

  return (
    <div style={{position: 'absolute', left: 0, right: 0, top: (c.y ?? 1180) - size, display: 'flex', justifyContent: 'center', pointerEvents: 'none', zIndex: 50}}>
      <div style={{maxWidth: 920, textAlign: 'center', fontFamily: fontFam, fontSize: size, lineHeight: 1.18, letterSpacing: 0.5, ...box}}>{ch.words.map(wordEl)}</div>
    </div>
  );
};
