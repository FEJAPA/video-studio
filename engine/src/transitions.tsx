import React from 'react';
import {AbsoluteFill, interpolate, useCurrentFrame, useVideoConfig} from 'remotion';
import {clamp, easeOut, sp} from './anim';
import type {Effect, Transition} from './types';

export const DEFAULT_TRANSITION_FRAMES: Record<Transition, number> = {
  cut: 0, 'zoom-punch': 10, 'zoom-out': 12, 'whip-left': 8, 'whip-right': 8, 'whip-up': 8, flash: 6, glitch: 8,
  'slide-up': 12, 'slide-left': 12, 'circle-wipe': 14, blur: 10, spin: 12,
};

// Wraps a scene and animates its entrance during its first `n` frames.
export const TransitionIn: React.FC<{type?: Transition; n?: number; from?: {x: number; y: number}; children: React.ReactNode}> = ({type = 'cut', n, from = {x: 540, y: 960}, children}) => {
  const f = useCurrentFrame();
  const {fps} = useVideoConfig();
  const N = n ?? DEFAULT_TRANSITION_FRAMES[type] ?? 0;
  if (type === 'cut' || f >= N + 2) return <AbsoluteFill>{children}</AbsoluteFill>;
  const p = interpolate(f, [0, N], [0, 1], {...clamp, easing: easeOut});
  let style: React.CSSProperties = {};
  let overlay: React.ReactNode = null;
  switch (type) {
    case 'zoom-punch': {
      const k = sp(f, fps, {damping: 15, stiffness: 300, mass: 0.6});
      style = {transform: `scale(${interpolate(k, [0, 1], [1.35, 1])})`, filter: `blur(${(1 - p) * 8}px)`, transformOrigin: `${from.x}px ${from.y}px`};
      break;
    }
    case 'zoom-out':
      style = {transform: `scale(${interpolate(p, [0, 1], [0.7, 1])})`, opacity: p};
      break;
    case 'whip-left':
      style = {transform: `translateX(${(1 - p) * 1080}px) skewX(${(1 - p) * -12}deg)`, filter: `blur(${(1 - p) * 18}px)`};
      break;
    case 'whip-right':
      style = {transform: `translateX(${(p - 1) * 1080}px) skewX(${(1 - p) * 12}deg)`, filter: `blur(${(1 - p) * 18}px)`};
      break;
    case 'whip-up':
      style = {transform: `translateY(${(1 - p) * 1920}px)`, filter: `blur(${(1 - p) * 18}px)`};
      break;
    case 'slide-up':
      style = {transform: `translateY(${(1 - p) * 1920}px)`};
      break;
    case 'slide-left':
      style = {transform: `translateX(${(1 - p) * 1080}px)`};
      break;
    case 'circle-wipe':
      style = {clipPath: `circle(${p * Math.hypot(Math.max(from.x, 1080 - from.x), Math.max(from.y, 1920 - from.y))}px at ${from.x}px ${from.y}px)`};
      break;
    case 'blur':
      style = {filter: `blur(${(1 - p) * 30}px)`, opacity: interpolate(f, [0, 4], [0, 1], clamp)};
      break;
    case 'spin':
      style = {transform: `rotate(${(1 - p) * 90}deg) scale(${0.4 + p * 0.6})`, opacity: p};
      break;
    case 'flash':
      overlay = <AbsoluteFill style={{background: '#fff', opacity: interpolate(f, [0, N], [1, 0], clamp)}} />;
      break;
    case 'glitch': {
      const j = (s: number) => Math.sin(f * 91.7 + s) * 30;
      style = {transform: `translate(${j(1)}px, ${j(2) / 3}px)`, filter: `hue-rotate(${j(3) * 6}deg) saturate(2)`};
      overlay = (
        <AbsoluteFill style={{pointerEvents: 'none'}}>
          {[0, 1, 2, 3].map((i) => (
            <div key={i} style={{position: 'absolute', left: 0, right: 0, top: `${(Math.abs(j(i + 5)) * 3) % 100}%`, height: 40 + i * 25, background: i % 2 ? 'rgba(0,229,255,0.35)' : 'rgba(255,45,85,0.35)', transform: `translateX(${j(i + 9) * 2}px)`}} />
          ))}
        </AbsoluteFill>
      );
      break;
    }
  }
  return (
    <AbsoluteFill>
      <AbsoluteFill style={style}>{children}</AbsoluteFill>
      {overlay}
    </AbsoluteFill>
  );
};

// Global effects applied to the content (not the captions).
export const effectStyle = (effects: Effect[] | undefined, frame: number, fps: number): {style: React.CSSProperties; flash: {color: string; o: number} | null} => {
  let tx = 0;
  let ty = 0;
  let scale = 1;
  let filter = '';
  let origin = '50% 50%';
  let flash: {color: string; o: number} | null = null;
  for (const e of effects ?? []) {
    const a = Math.round(e.at * fps);
    const d = Math.round((e.dur ?? (e.type === 'zoom' ? 1 : e.type === 'flash' ? 0.2 : 0.35)) * fps);
    if (frame < a || frame > a + d) continue;
    const r = (frame - a) / Math.max(1, d);
    if (e.type === 'shake') {
      const I = (e.intensity ?? 18) * (1 - r);
      tx += Math.sin(frame * 3.1) * I;
      ty += Math.cos(frame * 2.3) * I * 0.7;
    } else if (e.type === 'zoom') {
      const z = e.scale ?? 1.12;
      scale *= 1 + (z - 1) * Math.min(1, r * 5, (1 - r) * 5);
      if (e.x !== undefined || e.y !== undefined) origin = `${((e.x ?? 540) / 1080) * 100}% ${((e.y ?? 960) / 1920) * 100}%`;
    } else if (e.type === 'flash') {
      flash = {color: e.color ?? '#fff', o: 1 - r};
    } else if (e.type === 'rgb-split') {
      filter += ` drop-shadow(${8 * (1 - r)}px 0 0 rgba(255,0,80,0.7)) drop-shadow(${-8 * (1 - r)}px 0 0 rgba(0,229,255,0.7))`;
    }
  }
  return {style: {transform: `translate(${tx}px, ${ty}px) scale(${scale})`, transformOrigin: origin, filter: filter || undefined}, flash};
};
