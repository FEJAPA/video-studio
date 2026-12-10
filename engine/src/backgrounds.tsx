import React from 'react';
import {AbsoluteFill, Img, interpolate, OffthreadVideo, staticFile, useCurrentFrame, useVideoConfig} from 'remotion';
import {clamp} from './anim';
import type {Background, Theme} from './types';

export const src = (s: string) => (/^(https?:|data:)/.test(s) ? s : staticFile(s.replace(/^\.?\//, '')));

const Dim: React.FC<{dim?: number}> = ({dim}) => (dim ? <AbsoluteFill style={{background: `rgba(0,0,0,${dim})`}} /> : null);

export const Bg: React.FC<{bg?: Background; theme: Required<Theme>; sceneFrames: number}> = ({bg, theme, sceneFrames}) => {
  const f = useCurrentFrame();
  const {fps} = useVideoConfig();
  const b: Background = bg ?? {type: 'solid'};
  switch (b.type) {
    case 'solid':
      return <AbsoluteFill style={{background: b.color ?? theme.bg}} />;
    case 'gradient': {
      const cs = b.colors ?? [theme.bg, '#1E1B4B'];
      const ang = (b.angle ?? 160) + (b.animate === false ? 0 : f * 0.25);
      return <AbsoluteFill style={{background: `linear-gradient(${ang}deg, ${cs.join(', ')})`}} />;
    }
    case 'mesh': {
      const cs = b.colors ?? [theme.accent2, theme.accent, '#4D7CFF', '#7C3AED'];
      const sp = b.speed ?? 1;
      const blob = (i: number) => {
        const t = (f / fps) * sp + i * 1.7;
        const x = 540 + Math.sin(t * 0.7 + i) * 380;
        const y = 960 + Math.cos(t * 0.5 + i * 2) * 640;
        return (
          <div key={i} style={{position: 'absolute', left: x - 520, top: y - 520, width: 1040, height: 1040, borderRadius: '50%', background: cs[i % cs.length], filter: 'blur(160px)', opacity: 0.75}} />
        );
      };
      return (
        <AbsoluteFill style={{background: theme.bg, overflow: 'hidden'}}>
          {[0, 1, 2, 3].map(blob)}
        </AbsoluteFill>
      );
    }
    case 'grid': {
      const size = b.size ?? 90;
      const off = (f * 0.8) % size;
      const line = b.lineColor ?? 'rgba(255,255,255,0.07)';
      return (
        <AbsoluteFill style={{background: b.color ?? theme.bg}}>
          <AbsoluteFill style={{backgroundImage: `linear-gradient(${line} 2px, transparent 2px), linear-gradient(90deg, ${line} 2px, transparent 2px)`, backgroundSize: `${size}px ${size}px`, backgroundPosition: `0 ${off}px`}} />
          <AbsoluteFill style={{background: `radial-gradient(circle at 50% 40%, ${b.glow ?? theme.accent + '33'}, transparent 60%)`}} />
          <AbsoluteFill style={{background: `radial-gradient(circle at 50% 50%, transparent 40%, ${b.color ?? theme.bg} 95%)`}} />
        </AbsoluteFill>
      );
    }
    case 'dots': {
      const size = b.size ?? 46;
      return (
        <AbsoluteFill style={{background: b.color ?? theme.bg, backgroundImage: `radial-gradient(${b.dotColor ?? 'rgba(255,255,255,0.13)'} 3px, transparent 3px)`, backgroundSize: `${size}px ${size}px`, backgroundPosition: `0 ${-(f * 0.6) % size}px`}} />
      );
    }
    case 'spotlight': {
      const x = 540 + Math.sin(f / 40) * 120;
      return <AbsoluteFill style={{background: `radial-gradient(circle at ${x}px 700px, ${b.light ?? theme.accent + '55'}, ${b.color ?? theme.bg} 55%)`}} />;
    }
    case 'image': {
      const from = b.from ?? 1;
      const to = b.to ?? (b.kenBurns === false ? 1 : 1.14);
      const k = interpolate(f, [0, Math.max(1, sceneFrames)], [from, to], clamp);
      return (
        <AbsoluteFill style={{background: theme.bg, overflow: 'hidden'}}>
          <Img src={src(b.src)} style={{width: '100%', height: '100%', objectFit: 'cover', transform: `scale(${k})`, filter: b.blur ? `blur(${b.blur}px)` : undefined}} />
          <Dim dim={b.dim} />
        </AbsoluteFill>
      );
    }
    case 'video': {
      let scale = 1;
      let ox = 50;
      let oy = 40;
      for (const z of b.zooms ?? []) {
        const a = Math.round(z.at * fps);
        const d = Math.round((z.dur ?? 1.2) * fps);
        if (f >= a && f < a + d + 6) {
          const kin = interpolate(f, [a, a + 5], [0, 1], clamp);
          const kout = interpolate(f, [a + d, a + d + 6], [1, 0], clamp);
          scale = 1 + ((z.scale ?? 1.18) - 1) * Math.min(kin, kout);
          ox = z.x !== undefined ? (z.x / 1080) * 100 : ox;
          oy = z.y !== undefined ? (z.y / 1920) * 100 : oy;
        }
      }
      return (
        <AbsoluteFill style={{background: '#000', overflow: 'hidden'}}>
          <OffthreadVideo
            src={src(b.src)}
            trimBefore={Math.round((b.trimStart ?? 0) * fps)}
            volume={b.muted ? 0 : b.volume ?? 1}
            style={{width: '100%', height: '100%', objectFit: b.fit ?? 'cover', transform: `scale(${scale})`, transformOrigin: `${ox}% ${oy}%`, filter: b.blur ? `blur(${b.blur}px)` : undefined}}
          />
          <Dim dim={b.dim} />
        </AbsoluteFill>
      );
    }
  }
};

export const Grain: React.FC<{amount: number}> = ({amount}) => {
  const f = useCurrentFrame();
  const seed = f % 8;
  return (
    <AbsoluteFill style={{opacity: amount, mixBlendMode: 'overlay', pointerEvents: 'none'}}>
      <svg width="1080" height="1920">
        <filter id={`g${seed}`}>
          <feTurbulence type="fractalNoise" baseFrequency="0.85" numOctaves={2} seed={seed} />
          <feColorMatrix type="saturate" values="0" />
        </filter>
        <rect width="100%" height="100%" filter={`url(#g${seed})`} />
      </svg>
    </AbsoluteFill>
  );
};

export const Vignette: React.FC<{amount: number}> = ({amount}) => (
  <AbsoluteFill style={{background: `radial-gradient(ellipse at center, transparent 45%, rgba(0,0,0,${amount}) 100%)`, pointerEvents: 'none'}} />
);

export const GRADES: Record<string, string | undefined> = {
  none: undefined,
  warm: 'sepia(0.18) saturate(1.15) contrast(1.05) brightness(1.02)',
  'teal-orange': 'saturate(1.25) contrast(1.1) hue-rotate(-8deg)',
  mono: 'grayscale(1) contrast(1.3)',
  neon: 'saturate(1.6) contrast(1.15) brightness(1.05)',
  cool: 'saturate(1.05) hue-rotate(12deg) contrast(1.05)',
  vivid: 'saturate(1.35) contrast(1.08)',
};
