import {Easing, interpolate, spring} from 'remotion';
import type {CSSProperties} from 'react';
import type {Anim} from './types';

export const clamp = {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'} as const;

export const sp = (frame: number, fps: number, cfg: {damping?: number; stiffness?: number; mass?: number} = {}) =>
  spring({frame, fps, config: {damping: cfg.damping ?? 14, stiffness: cfg.stiffness ?? 180, mass: cfg.mass ?? 0.8}});

// Entry animation for a layer. f = frames since the layer appeared.
export const entry = (anim: Anim | undefined, f: number, fps: number): CSSProperties => {
  const a = anim ?? 'pop';
  const s = sp(f, fps);
  switch (a) {
    case 'none':
      return {};
    case 'fade':
      return {opacity: interpolate(f, [0, 8], [0, 1], clamp)};
    case 'pop': {
      const k = sp(f, fps, {damping: 11, stiffness: 220});
      return {transform: `scale(${interpolate(k, [0, 1], [0.4, 1])})`, opacity: interpolate(f, [0, 4], [0, 1], clamp)};
    }
    case 'slam': {
      const k = sp(f, fps, {damping: 18, stiffness: 320, mass: 0.6});
      return {transform: `scale(${interpolate(k, [0, 1], [2.6, 1])})`, opacity: interpolate(f, [0, 3], [0, 1], clamp)};
    }
    case 'stamp': {
      const k = sp(f, fps, {damping: 9, stiffness: 260});
      return {transform: `scale(${interpolate(k, [0, 1], [1.8, 1])}) rotate(${interpolate(k, [0, 1], [-14, -4])}deg)`, opacity: interpolate(f, [0, 3], [0, 1], clamp)};
    }
    case 'slide-up':
      return {transform: `translateY(${interpolate(s, [0, 1], [120, 0])}px)`, opacity: interpolate(f, [0, 6], [0, 1], clamp)};
    case 'slide-down':
      return {transform: `translateY(${interpolate(s, [0, 1], [-120, 0])}px)`, opacity: interpolate(f, [0, 6], [0, 1], clamp)};
    case 'slide-left':
      return {transform: `translateX(${interpolate(s, [0, 1], [260, 0])}px)`, opacity: interpolate(f, [0, 6], [0, 1], clamp)};
    case 'slide-right':
      return {transform: `translateX(${interpolate(s, [0, 1], [-260, 0])}px)`, opacity: interpolate(f, [0, 6], [0, 1], clamp)};
    case 'blur-in':
      return {filter: `blur(${interpolate(f, [0, 10], [24, 0], clamp)}px)`, opacity: interpolate(f, [0, 8], [0, 1], clamp), transform: `scale(${interpolate(f, [0, 10], [1.15, 1], clamp)})`};
    case 'float':
      return {transform: `translateY(${Math.sin(f / 12) * 14}px) scale(${interpolate(s, [0, 1], [0.5, 1])})`, opacity: interpolate(f, [0, 5], [0, 1], clamp)};
    case 'shake':
      return {transform: `translateX(${f < 18 ? Math.sin(f * 2.2) * 16 * (1 - f / 18) : 0}px) scale(${interpolate(s, [0, 1], [0.6, 1])})`};
    case 'spin':
      return {transform: `rotate(${interpolate(s, [0, 1], [-200, 0])}deg) scale(${s})`};
    default:
      // typewriter / kinetic / marker / draw are handled inside the components; fade the container in
      return {opacity: interpolate(f, [0, 3], [0, 1], clamp)};
  }
};

export const exitStyle = (exit: string | undefined, framesLeft: number): CSSProperties => {
  if (!exit || exit === 'none' || framesLeft > 8) return {};
  const t = interpolate(framesLeft, [0, 8], [1, 0], clamp);
  if (exit === 'fade') return {opacity: 1 - t};
  if (exit === 'pop') return {transform: `scale(${1 - t * 0.6})`, opacity: 1 - t};
  if (exit === 'slide-down') return {transform: `translateY(${t * 140}px)`, opacity: 1 - t};
  return {};
};

export const easeOut = Easing.out(Easing.cubic);

// Splits text into words and marks highlighted ones (case-insensitive, ignores punctuation).
export const splitHighlight = (text: string, highlight?: string[]) => {
  const hs = (highlight ?? []).map((h) => norm(h));
  return text.split(/(\s+)/).filter((w) => w.length > 0).map((w) => ({w, hi: w.trim() !== '' && hs.some((h) => norm(w) === h || (h.includes(' ') && h.split(' ').includes(norm(w))))}));
};

export const norm = (s: string) => s.toLowerCase().normalize('NFD').replace(/[̀-ͯ]/g, '').replace(/[^\p{L}\p{N}%$#@+]/gu, '');
