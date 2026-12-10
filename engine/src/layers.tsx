import React from 'react';
import {Img, interpolate, OffthreadVideo, useCurrentFrame, useVideoConfig} from 'remotion';
import {clamp, easeOut, entry, exitStyle, sp, splitHighlight} from './anim';
import {src} from './backgrounds';
import {useStudio} from './ctx';
import {font} from './fonts';
import {Icon} from './icons';
import type {Layer} from './types';

type P<T extends Layer['type']> = {l: Extract<Layer, {type: T}>; f: number};

const strokeText = (px = 10, color = '#000') => ({WebkitTextStroke: `${px}px ${color}`, paintOrder: 'stroke fill' as const});
const shadow = '0 8px 30px rgba(0,0,0,0.45)';

// ---------- text ----------
const Words: React.FC<{text: string; highlight?: string[]; accent: string; anim?: string; f: number; upper?: boolean}> = ({text, highlight, accent, anim, f, upper}) => {
  const {fps} = useVideoConfig();
  const parts = splitHighlight(upper ? text.toUpperCase() : text, highlight);
  let wi = 0;
  return (
    <>
      {parts.map((p, i) => {
        if (p.w.trim() === '') return <span key={i}>{p.w}</span>;
        const idx = wi++;
        let st: React.CSSProperties = {color: p.hi ? accent : undefined, display: 'inline-block', position: 'relative'};
        if (anim === 'kinetic') {
          const lf = f - idx * 3;
          const k = sp(Math.max(0, lf), fps, {damping: 12, stiffness: 240});
          st = {...st, opacity: lf < 0 ? 0 : 1, transform: `translateY(${interpolate(k, [0, 1], [60, 0])}px) scale(${interpolate(k, [0, 1], [0.6, 1])})`};
        }
        if (anim === 'marker' && p.hi) {
          const w = interpolate(f, [6 + idx * 2, 16 + idx * 2], [0, 100], {...clamp, easing: easeOut});
          return (
            <span key={i} style={{...st, color: '#111', zIndex: 0}}>
              <span style={{position: 'absolute', left: -8, right: -8, top: '18%', bottom: '8%', background: accent, width: `calc(${w}% + 16px)`, zIndex: -1, borderRadius: 6, transform: 'skew(-6deg)'}} />
              {p.w}
            </span>
          );
        }
        return (
          <span key={i} style={st}>
            {p.w}
          </span>
        );
      })}
    </>
  );
};

const typed = (text: string, f: number, cps: number, fps: number) => text.slice(0, Math.max(0, Math.floor((f / fps) * cps)));

const Title: React.FC<P<'title'>> = ({l, f}) => {
  const {theme} = useStudio();
  const {fps} = useVideoConfig();
  const size = l.size ?? 120;
  const upper = l.upper ?? true;
  const body = l.anim === 'typewriter' ? typed(upper ? l.text.toUpperCase() : l.text, f, 22, fps) : null;
  return (
    <div style={{fontFamily: font(l.font ?? theme.fontDisplay, 'Anton'), fontSize: size, lineHeight: 1.02, color: l.color ?? theme.fg, textAlign: l.align ?? 'center', maxWidth: l.maxWidth ?? 900, letterSpacing: 0.5, textShadow: l.stroke === false ? undefined : shadow, ...(l.stroke ? strokeText(size / 10) : {}), background: l.box, padding: l.box ? '14px 28px' : undefined, borderRadius: l.box ? 18 : undefined}}>
      {body !== null ? body : <Words text={l.text} highlight={l.highlight} accent={theme.accent} anim={l.anim} f={f} upper={upper} />}
    </div>
  );
};

const Text: React.FC<P<'text'>> = ({l, f}) => {
  const {theme} = useStudio();
  const {fps} = useVideoConfig();
  const size = l.size ?? 56;
  return (
    <div style={{fontFamily: font(l.font ?? theme.font), fontWeight: l.weight ?? 700, fontSize: size, lineHeight: 1.2, color: l.color ?? theme.fg, textAlign: l.align ?? 'center', maxWidth: l.maxWidth ?? 880, textShadow: shadow, background: l.box, padding: l.box ? '16px 30px' : undefined, borderRadius: l.box ? 22 : undefined}}>
      {l.anim === 'typewriter' ? typed(l.text, f, 30, fps) : <Words text={l.text} highlight={l.highlight} accent={theme.accent} anim={l.anim} f={f} />}
    </div>
  );
};

const GlitchText: React.FC<P<'glitch-text'>> = ({l, f}) => {
  const {theme} = useStudio();
  const size = l.size ?? 130;
  const j = (n: number) => (Math.sin(f * 12.9898 + n) * 43758.5453) % 1;
  const on = f % 20 < 5;
  const base: React.CSSProperties = {fontFamily: font(l.font ?? theme.fontDisplay, 'Anton'), fontSize: size, lineHeight: 1, textTransform: 'uppercase', position: 'absolute', left: 0, top: 0, width: '100%', textAlign: 'center'};
  return (
    <div style={{position: 'relative', width: l.w ?? 860, height: size * 1.1}}>
      <div style={{...base, color: '#00E5FF', transform: `translate(${on ? j(1) * 14 : 3}px, ${on ? j(2) * 6 : 0}px)`, mixBlendMode: 'screen'}}>{l.text}</div>
      <div style={{...base, color: '#FF2D55', transform: `translate(${on ? -j(3) * 14 : -3}px, ${on ? j(4) * 6 : 0}px)`, mixBlendMode: 'screen'}}>{l.text}</div>
      <div style={{...base, color: l.color ?? theme.fg, clipPath: on ? `inset(${Math.abs(j(5)) * 60}% 0 ${Math.abs(j(6)) * 30}% 0)` : undefined}}>{l.text}</div>
    </div>
  );
};

// ---------- graphics ----------
const Emoji: React.FC<P<'emoji'>> = ({l}) => <div style={{fontSize: l.size ?? 160, lineHeight: 1, filter: 'drop-shadow(0 10px 24px rgba(0,0,0,0.4))'}}>{l.char}</div>;

const IconL: React.FC<P<'icon'>> = ({l, f}) => {
  const {theme} = useStudio();
  const dash = l.anim === 'draw' ? interpolate(f, [0, 18], [80, 0], {...clamp, easing: easeOut}) : undefined;
  return <Icon name={l.name} size={l.size ?? 180} color={l.color ?? theme.accent} stroke={2.2} dash={dash} />;
};

const Counter: React.FC<P<'counter'>> = ({l, f}) => {
  const {theme, lang} = useStudio();
  const {fps} = useVideoConfig();
  const v = interpolate(f, [0, (l.countDur ?? 1.2) * fps], [l.from ?? 0, l.to], {...clamp, easing: easeOut});
  const txt = v.toLocaleString(lang, {minimumFractionDigits: l.decimals ?? 0, maximumFractionDigits: l.decimals ?? 0});
  return (
    <div style={{textAlign: 'center'}}>
      <div style={{fontFamily: font(theme.fontDisplay, 'Anton'), fontSize: l.size ?? 220, lineHeight: 1, color: l.color ?? theme.accent, textShadow: shadow, fontVariantNumeric: 'tabular-nums'}}>
        {l.prefix}
        {txt}
        {l.suffix}
      </div>
      {l.label ? <div style={{fontFamily: font(theme.font), fontWeight: 800, fontSize: 52, color: theme.fg, marginTop: 10}}>{l.label}</div> : null}
    </div>
  );
};

const List: React.FC<P<'list'>> = ({l, f}) => {
  const {theme} = useStudio();
  const {fps} = useVideoConfig();
  const size = l.size ?? 66;
  const stg = Math.round((l.stagger ?? 0.5) * fps);
  return (
    <div style={{width: l.width ?? 900, display: 'flex', flexDirection: 'column', gap: size * 0.45}}>
      {l.items.map((it, i) => {
        const lf = f - i * stg;
        if (lf < 0) return <div key={i} style={{height: size * 1.25}} />;
        const k = sp(lf, fps, {damping: 13, stiffness: 200});
        const style = l.marks?.[i] ?? l.style ?? 'check';
        const num = (l.start ?? 1) + i * (l.step ?? 1);
        const mark =
          style === 'number' ? (
            <div style={{width: size * 1.25, height: size * 1.25, borderRadius: 14, background: theme.accent, color: '#111', fontFamily: font(theme.fontDisplay, 'Anton'), fontSize: size * 0.85, display: 'flex', alignItems: 'center', justifyContent: 'center'}}>{num}</div>
          ) : style === 'bullet' ? (
            <div style={{width: size * 0.42, height: size * 0.42, borderRadius: '50%', background: theme.accent, margin: `0 ${size * 0.42}px`}} />
          ) : (
            <div style={{width: size * 1.25, height: size * 1.25, borderRadius: '50%', background: style === 'cross' ? '#FF4D4D' : '#2BD47D', display: 'flex', alignItems: 'center', justifyContent: 'center', transform: `scale(${k})`}}>
              <Icon name={style === 'cross' ? 'x' : 'check'} size={size * 0.85} color="#fff" stroke={3.2} dash={interpolate(lf, [3, 12], [80, 0], clamp)} />
            </div>
          );
        return (
          <div key={i} style={{display: 'flex', alignItems: 'center', gap: 26, opacity: interpolate(lf, [0, 5], [0, 1], clamp), transform: `translateX(${interpolate(k, [0, 1], [120, 0])}px)`}}>
            {mark}
            <div style={{fontFamily: font(theme.font), fontWeight: 800, fontSize: size, color: l.color ?? theme.fg, lineHeight: 1.15, textShadow: shadow}}>{it}</div>
          </div>
        );
      })}
    </div>
  );
};

const ImageL: React.FC<P<'image'>> = ({l, f}) => (
  <div style={{width: l.w ?? 860, height: l.h ?? 860, borderRadius: l.radius ?? 36, overflow: 'hidden', boxShadow: l.shadow === false ? undefined : '0 30px 80px rgba(0,0,0,0.5)', border: l.border}}>
    <Img src={src(l.src)} style={{width: '100%', height: '100%', objectFit: l.fit ?? 'cover', transform: l.kenBurns ? `scale(${1 + Math.min(f, 240) * 0.0006})` : undefined}} />
  </div>
);

const VideoL: React.FC<P<'video'>> = ({l, f}) => {
  const {fps} = useVideoConfig();
  return (
    <div style={{width: l.w ?? 900, height: l.h ?? 1100, borderRadius: l.radius ?? 36, overflow: 'hidden', boxShadow: '0 30px 80px rgba(0,0,0,0.5)'}}>
      <OffthreadVideo src={src(l.src)} trimBefore={Math.round((l.trimStart ?? 0) * fps)} volume={l.volume ?? 0} style={{width: '100%', height: '100%', objectFit: l.fit ?? 'cover', transform: l.kenBurns ? `scale(${1 + Math.min(f, 240) * 0.0006})` : undefined}} />
    </div>
  );
};

const Shape: React.FC<P<'shape'>> = ({l, f}) => {
  const {theme} = useStudio();
  const w = l.w ?? 400;
  const h = l.h ?? (l.kind === 'underline' ? 60 : l.kind === 'arrow' ? 160 : 400);
  const c = l.color ?? theme.accent;
  const sw = l.stroke ?? 12;
  const prog = interpolate(f, [0, 14], [0, 1], {...clamp, easing: easeOut});
  const dash = {pathLength: 1, strokeDasharray: 1, strokeDashoffset: 1 - prog};
  return (
    <svg width={w} height={h} viewBox={`0 0 ${w} ${h}`} style={{overflow: 'visible', transform: l.direction ? `rotate(${l.direction}deg)` : undefined}}>
      {l.kind === 'circle' && <ellipse cx={w / 2} cy={h / 2} rx={w / 2 - sw} ry={h / 2 - sw} fill={l.fill ?? 'none'} stroke={c} strokeWidth={sw} strokeLinecap="round" {...dash} />}
      {l.kind === 'ring' && <circle cx={w / 2} cy={h / 2} r={Math.min(w, h) / 2 - sw} fill="none" stroke={c} strokeWidth={sw} {...dash} />}
      {l.kind === 'rect' && <rect x={sw} y={sw} width={w - sw * 2} height={h - sw * 2} rx={24} fill={l.fill ?? 'none'} stroke={c} strokeWidth={sw} {...dash} />}
      {l.kind === 'strike' && <path d={`M${sw} ${h / 2} L ${w - sw} ${h / 2 - 6}`} fill="none" stroke={l.color ?? '#FF4D4D'} strokeWidth={sw} strokeLinecap="round" {...dash} />}
      {l.kind === 'underline' &&<path d={`M${sw} ${h * 0.6} Q ${w * 0.5} ${h * 0.15} ${w - sw} ${h * 0.55}`} fill="none" stroke={c} strokeWidth={sw} strokeLinecap="round" {...dash} />}
      {l.kind === 'arrow' && (
        <g fill="none" stroke={c} strokeWidth={sw} strokeLinecap="round" strokeLinejoin="round">
          <path d={`M${sw} ${h / 2} H ${w - sw * 2}`} {...dash} />
          <path d={`M${w - h / 2.6} ${h / 2 - h / 3.2} L ${w - sw * 2} ${h / 2} L ${w - h / 2.6} ${h / 2 + h / 3.2}`} opacity={prog > 0.8 ? 1 : 0} />
        </g>
      )}
    </svg>
  );
};

const Bars: React.FC<P<'bars'>> = ({l, f}) => {
  const {theme, lang} = useStudio();
  const {fps} = useVideoConfig();
  const max = l.max ?? Math.max(...l.items.map((i) => i.value));
  const width = l.width ?? 900;
  return (
    <div style={{width, display: 'flex', flexDirection: 'column', gap: 30}}>
      {l.items.map((it, i) => {
        const k = sp(Math.max(0, f - i * 6), fps, {damping: 18, stiffness: 120});
        const v = it.value * k;
        return (
          <div key={i}>
            <div style={{display: 'flex', justifyContent: 'space-between', fontFamily: font(theme.font), fontWeight: 800, fontSize: 46, color: theme.fg, marginBottom: 10}}>
              <span>{it.label}</span>
              <span style={{fontVariantNumeric: 'tabular-nums'}}>
                {v.toLocaleString(lang, {maximumFractionDigits: 0})}
                {l.unit}
              </span>
            </div>
            <div style={{height: 46, borderRadius: 23, background: 'rgba(255,255,255,0.12)', overflow: 'hidden'}}>
              <div style={{height: '100%', width: `${(v / max) * 100}%`, borderRadius: 23, background: it.color ?? (i === (l.highlight ?? 0) ? theme.accent : l.highlight !== undefined ? 'rgba(255,255,255,0.35)' : theme.accent2), boxShadow: i === l.highlight ? `0 0 30px ${theme.accent}88` : undefined}} />
            </div>
          </div>
        );
      })}
    </div>
  );
};

const Ring: React.FC<P<'ring'>> = ({l, f}) => {
  const {theme} = useStudio();
  const {fps} = useVideoConfig();
  const size = l.size ?? 520;
  const r = size / 2 - 30;
  const v = interpolate(f, [0, 1.3 * fps], [0, l.value], {...clamp, easing: easeOut});
  const C = 2 * Math.PI * r;
  return (
    <div style={{position: 'relative', width: size, height: size}}>
      <svg width={size} height={size} style={{transform: 'rotate(-90deg)'}}>
        <circle cx={size / 2} cy={size / 2} r={r} stroke="rgba(255,255,255,0.12)" strokeWidth={44} fill="none" />
        <circle cx={size / 2} cy={size / 2} r={r} stroke={l.color ?? theme.accent} strokeWidth={44} fill="none" strokeLinecap="round" strokeDasharray={C} strokeDashoffset={C * (1 - v / 100)} />
      </svg>
      <div style={{position: 'absolute', inset: 0, display: 'flex', flexDirection: 'column', alignItems: 'center', justifyContent: 'center'}}>
        <div style={{fontFamily: font(theme.fontDisplay, 'Anton'), fontSize: size * 0.3, color: theme.fg, lineHeight: 1}}>{l.center ?? `${Math.round(v)}%`}</div>
        {l.label ? <div style={{fontFamily: font(theme.font), fontWeight: 700, fontSize: 40, color: theme.muted, marginTop: 8, maxWidth: size * 0.7, textAlign: 'center'}}>{l.label}</div> : null}
      </div>
    </div>
  );
};

const Split: React.FC<P<'split'>> = ({l, f}) => {
  const {theme} = useStudio();
  const h = l.h ?? 900;
  const wipe = interpolate(f, [0, 14], [0, 1], {...clamp, easing: easeOut});
  const side = (s: typeof l.left, i: number) => (
    <div style={{flex: 1, height: h, borderRadius: 32, overflow: 'hidden', position: 'relative', background: s.color ?? (i === 0 ? '#3A1A1A' : '#13361F'), transform: `translateY(${(1 - wipe) * (i === 0 ? -80 : 80)}px)`, opacity: wipe}}>
      {s.src ? <Img src={src(s.src)} style={{width: '100%', height: '100%', objectFit: 'cover'}} /> : null}
      {s.text ? (
        <div style={{position: 'absolute', inset: 40, display: 'flex', alignItems: 'center', justifyContent: 'center', textAlign: 'center', fontFamily: font(theme.font), fontWeight: 800, fontSize: l.textSize ?? 50, color: theme.fg}}>
          <span style={{textDecoration: s.strike ? 'line-through' : undefined, textDecorationColor: '#FF4D4D', textDecorationThickness: 8, opacity: s.strike ? 0.75 : 1}}>{s.text}</span>
        </div>
      ) : null}
      <div style={{position: 'absolute', top: 26, left: 26, padding: '10px 22px', borderRadius: 40, background: s.labelColor ?? (i === 0 ? '#FF4D4D' : '#2BD47D'), color: '#fff', fontFamily: font(theme.font), fontWeight: 900, fontSize: 34, textTransform: 'uppercase'}}>{s.label}</div>
    </div>
  );
  return (
    <div style={{width: l.w ?? 860, display: 'flex', gap: 24}}>
      {side(l.left, 0)}
      {side(l.right, 1)}
    </div>
  );
};

const LowerThird: React.FC<P<'lower-third'>> = ({l, f}) => {
  const {theme, fps} = {...useStudio(), ...useVideoConfig()};
  const k = sp(f, fps, {damping: 16, stiffness: 160});
  return (
    <div style={{transform: `translateX(${interpolate(k, [0, 1], [-900, 0])}px)`, display: 'flex', flexDirection: 'column', alignItems: 'flex-start', width: 860}}>
      <div style={{background: l.color ?? theme.accent, color: '#111', fontFamily: font(theme.font), fontWeight: 900, fontSize: 54, padding: '12px 28px', borderRadius: 12}}>{l.title}</div>
      {l.subtitle ? <div style={{background: 'rgba(0,0,0,0.75)', color: theme.fg, fontFamily: font(theme.font), fontWeight: 600, fontSize: 38, padding: '10px 24px', borderRadius: 10, marginTop: 8}}>{l.subtitle}</div> : null}
    </div>
  );
};

const Cta: React.FC<P<'cta'>> = ({l, f}) => {
  const {theme} = useStudio();
  const bob = Math.sin(f / 6) * 6;
  return (
    <div style={{display: 'flex', flexDirection: 'column', alignItems: 'center', gap: 18}}>
      <div style={{display: 'flex', alignItems: 'center', gap: 22, padding: '28px 54px', borderRadius: 999, background: l.color ?? theme.accent, color: '#111', fontFamily: font(theme.font), fontWeight: 900, fontSize: 62, boxShadow: `0 20px 60px ${(l.color ?? theme.accent) + '66'}`, transform: `translateY(${bob}px)`}}>
        {l.icon ? <Icon name={l.icon} size={70} color="#111" stroke={2.6} /> : null}
        {l.text}
      </div>
      {l.sub ? <div style={{fontFamily: font(theme.font), fontWeight: 600, fontSize: 40, color: theme.muted}}>{l.sub}</div> : null}
    </div>
  );
};

const Badge: React.FC<P<'badge'>> = ({l}) => {
  const {theme} = useStudio();
  return <div style={{padding: '12px 30px', borderRadius: 999, background: l.color ?? theme.accent2, color: l.textColor ?? '#fff', fontFamily: font(theme.font), fontWeight: 900, fontSize: l.size ?? 40, textTransform: 'uppercase', letterSpacing: 2}}>{l.text}</div>;
};

const Quote: React.FC<P<'quote'>> = ({l}) => {
  const {theme} = useStudio();
  return (
    <div style={{width: l.w ?? 860, textAlign: 'center'}}>
      <div style={{fontFamily: font('DM Serif Display'), fontSize: 220, color: theme.accent, lineHeight: 0.6}}>“</div>
      <div style={{fontFamily: font('DM Serif Display'), fontSize: l.size ?? 78, color: theme.fg, lineHeight: 1.15}}>{l.text}</div>
      {l.author ? <div style={{fontFamily: font(theme.font), fontWeight: 700, fontSize: 40, color: theme.muted, marginTop: 30}}>— {l.author}</div> : null}
    </div>
  );
};

const Dots: React.FC<{f: number}> = ({f}) => (
  <div style={{display: 'flex', gap: 10, padding: '6px 4px'}}>
    {[0, 1, 2].map((i) => (
      <div key={i} style={{width: 16, height: 16, borderRadius: '50%', background: '#9AA0AE', transform: `translateY(${Math.sin(f / 3 - i) * 5}px)`}} />
    ))}
  </div>
);

const Chat: React.FC<P<'chat'>> = ({l, f}) => {
  const {theme} = useStudio();
  const {fps} = useVideoConfig();
  const stg = Math.round((l.stagger ?? 1.1) * fps);
  const typing = l.typing ?? true;
  return (
    <div style={{width: l.width ?? 920, display: 'flex', flexDirection: 'column', gap: 22}}>
      {l.messages.map((m, i) => {
        const appear = i * stg;
        const showTyping = typing && m.from !== 'me' && f >= appear - 14 && f < appear;
        if (f < appear && !showTyping) return null;
        const me = m.from === 'me';
        const k = sp(Math.max(0, f - appear), fps, {damping: 14, stiffness: 220});
        return (
          <div key={i} style={{display: 'flex', justifyContent: me ? 'flex-end' : 'flex-start', alignItems: 'flex-end', gap: 14}}>
            {!me ? (
              <div style={{width: 72, height: 72, borderRadius: '50%', background: m.from === 'ai' ? theme.accent : '#3B3F4A', display: 'flex', alignItems: 'center', justifyContent: 'center', flexShrink: 0}}>
                <Icon name={m.from === 'ai' ? 'sparkle' : 'user'} size={44} color={m.from === 'ai' ? '#111' : '#fff'} stroke={2.4} />
              </div>
            ) : null}
            <div style={{maxWidth: '78%', padding: showTyping ? '18px 24px' : '22px 30px', borderRadius: 34, borderBottomLeftRadius: me ? 34 : 8, borderBottomRightRadius: me ? 8 : 34, background: me ? theme.accent2 : '#262A33', color: '#fff', fontFamily: font(theme.font), fontWeight: 600, fontSize: 44, lineHeight: 1.25, transform: showTyping ? undefined : `scale(${interpolate(k, [0, 1], [0.7, 1])})`, transformOrigin: me ? 'right bottom' : 'left bottom'}}>
              {showTyping ? <Dots f={f} /> : m.text}
            </div>
          </div>
        );
      })}
    </div>
  );
};

const Prompt: React.FC<P<'prompt'>> = ({l, f}) => {
  const {theme} = useStudio();
  const {fps} = useVideoConfig();
  const cps = l.cps ?? 26;
  const shown = typed(l.text, f, cps, fps);
  const doneAt = (l.text.length / cps) * fps;
  const cursor = Math.floor(f / 15) % 2 === 0 && shown.length < l.text.length + 1;
  const resp = l.response ? typed(l.response, Math.max(0, f - doneAt - 12), 70, fps) : '';
  return (
    <div style={{width: l.width ?? 940, display: 'flex', flexDirection: 'column', gap: 26}}>
      <div style={{borderRadius: 34, background: '#16181F', border: '2px solid rgba(255,255,255,0.14)', padding: '30px 34px', boxShadow: '0 30px 80px rgba(0,0,0,0.5)'}}>
        <div style={{fontFamily: font(theme.font), fontWeight: 700, fontSize: 30, color: theme.muted, marginBottom: 14, textTransform: 'uppercase', letterSpacing: 2}}>{l.label ?? 'Prompt'}</div>
        <div style={{fontFamily: font(theme.font), fontWeight: 600, fontSize: 46, color: '#fff', lineHeight: 1.3, minHeight: 60}}>
          {l.highlight?.length
            ? shown.split(/(\s+)/).map((w, i) => {
                const hit = l.highlight!.some((h) => w.toLowerCase().replace(/[.,!?:;]/g, '') === h.toLowerCase());
                return <span key={i} style={hit ? {color: '#111', background: theme.accent, borderRadius: 8, padding: '0 6px'} : undefined}>{w}</span>;
              })
            : shown}
          <span style={{opacity: cursor ? 1 : 0, color: theme.accent}}>▍</span>
        </div>
        <div style={{display: 'flex', justifyContent: 'flex-end', marginTop: 16}}>
          <div style={{width: 76, height: 76, borderRadius: '50%', background: f > doneAt ? theme.accent : '#3B3F4A', display: 'flex', alignItems: 'center', justifyContent: 'center'}}>
            <Icon name="arrow-up" size={46} color="#111" stroke={3} />
          </div>
        </div>
      </div>
      {resp ? (
        <div style={{borderRadius: 34, background: '#262A33', padding: '28px 32px', fontFamily: font(theme.font), fontWeight: 500, fontSize: 42, color: '#E9EAF0', lineHeight: 1.35}}>
          {resp}
        </div>
      ) : null}
    </div>
  );
};

const STATE = {correct: {fill: 'rgba(43,212,125,0.22)', border: '#2BD47D'}, wrong: {fill: 'rgba(255,77,77,0.2)', border: '#FF4D4D'}, dim: {fill: 'rgba(255,255,255,0.04)', border: 'rgba(255,255,255,0.08)'}};

const Card: React.FC<P<'card'>> = ({l}) => {
  const {theme} = useStudio();
  const st = l.state ? STATE[l.state] : null;
  return (
    <div style={{width: l.w ?? 860, borderRadius: 40, background: st?.fill ?? l.fill ?? 'rgba(255,255,255,0.08)', border: `3px solid ${st?.border ?? l.border ?? 'rgba(255,255,255,0.14)'}`, backdropFilter: 'blur(20px)', padding: '40px 44px', display: 'flex', gap: 30, alignItems: 'center', boxShadow: '0 30px 80px rgba(0,0,0,0.35)', opacity: l.state === 'dim' ? 0.45 : 1}}>
      {l.chip ? (
        <div style={{width: 96, height: 96, flexShrink: 0, borderRadius: 24, background: st?.border ?? l.color ?? theme.accent, color: '#111', fontFamily: font(theme.fontDisplay, 'Anton'), fontSize: 64, display: 'flex', alignItems: 'center', justifyContent: 'center'}}>{l.chip}</div>
      ) : null}
      {l.emoji ? <div style={{fontSize: 120, lineHeight: 1}}>{l.emoji}</div> : l.icon ? <Icon name={l.icon} size={130} color={l.color ?? theme.accent} stroke={2.2} /> : null}
      <div>
        <div style={{fontFamily: font(theme.font), fontWeight: 900, fontSize: 60, color: theme.fg, lineHeight: 1.1}}>{l.title}</div>
        {l.body ? <div style={{fontFamily: font(theme.font), fontWeight: 500, fontSize: 40, color: theme.muted, marginTop: 12, lineHeight: 1.3}}>{l.body}</div> : null}
      </div>
    </div>
  );
};

const Timer: React.FC<P<'timer'>> = ({l, f}) => {
  const {theme} = useStudio();
  const {fps} = useVideoConfig();
  const left = Math.max(0, Math.ceil(l.seconds - f / fps));
  const pulse = 1 + 0.08 * Math.max(0, 1 - ((f % fps) / fps) * 4);
  const urgent = left <= Math.min(3, l.seconds / 2);
  const col = urgent ? '#FF4D4D' : l.color ?? theme.accent;
  const size = l.size ?? 300;
  const num = <div style={{fontFamily: font(theme.fontDisplay, 'Anton'), fontSize: l.ring === false ? size : size * 0.55, color: col, transform: `scale(${pulse})`, textShadow: shadow, lineHeight: 1}}>{left}</div>;
  if (l.ring === false) return num;
  const D = size * 1.15;
  const r = D / 2 - 22;
  const C = 2 * Math.PI * r;
  const p = Math.min(1, f / (l.seconds * fps));
  return (
    <div style={{position: 'relative', width: D, height: D}}>
      <svg width={D} height={D} style={{transform: 'rotate(-90deg)'}}>
        <circle cx={D / 2} cy={D / 2} r={r} stroke="rgba(255,255,255,0.12)" strokeWidth={26} fill="none" />
        <circle cx={D / 2} cy={D / 2} r={r} stroke={col} strokeWidth={26} fill="none" strokeLinecap="round" strokeDasharray={C} strokeDashoffset={C * p} />
      </svg>
      <div style={{position: 'absolute', inset: 0, display: 'flex', alignItems: 'center', justifyContent: 'center'}}>{num}</div>
    </div>
  );
};

const Versus: React.FC<P<'versus'>> = ({l, f}) => {
  const {theme} = useStudio();
  const {fps} = useVideoConfig();
  const k = sp(Math.max(0, f - 8), fps, {damping: 10, stiffness: 260});
  const word = (t: string, c: string, dir: number) => (
    <div style={{fontFamily: font(theme.fontDisplay, 'Anton'), fontSize: l.size ?? 120, color: c, textTransform: 'uppercase', maxWidth: 860, transform:`translateX(${interpolate(sp(f, fps), [0, 1], [dir * 500, 0])}px)`, textAlign: 'center', lineHeight: 1}}>{t}</div>
  );
  return (
    <div style={{display: 'flex', flexDirection: 'column', alignItems: 'center', gap: 20, width: 860}}>
      {word(l.left, l.leftColor ?? theme.accent, -1)}
      <div style={{fontFamily: font(theme.fontDisplay, 'Anton'), fontSize: 110, color: '#111', background: theme.fg, borderRadius: '50%', width: 190, height: 190, display: 'flex', alignItems: 'center', justifyContent: 'center', transform: `scale(${k}) rotate(-8deg)`}}>VS</div>
      {word(l.right, l.rightColor ?? theme.accent2, 1)}
    </div>
  );
};

const Notification: React.FC<P<'notification'>> = ({l, f}) => {
  const {theme, lang} = useStudio();
  const {fps} = useVideoConfig();
  const k = sp(f, fps, {damping: 16, stiffness: 170});
  const now = lang.toLowerCase().startsWith('pt') ? 'agora' : lang.toLowerCase().startsWith('es') ? 'ahora' : 'now';
  return (
    <div style={{width: l.w ?? 860, borderRadius: 40, background: 'rgba(245,245,250,0.94)', padding: '26px 30px', display: 'flex', gap: 24, alignItems: 'center', transform: `translateY(${interpolate(k, [0, 1], [-300, 0])}px)`, boxShadow: '0 20px 60px rgba(0,0,0,0.35)'}}>
      <div style={{width: 96, height: 96, borderRadius: 24, background: theme.accent2, display: 'flex', alignItems: 'center', justifyContent: 'center', flexShrink: 0}}>
        <Icon name={l.icon ?? 'bell'} size={60} color="#fff" stroke={2.4} />
      </div>
      <div style={{fontFamily: font(theme.font), color: '#111', flex: 1}}>
        <div style={{display: 'flex', justifyContent: 'space-between', fontSize: 30, fontWeight: 600, color: '#666'}}>
          <span>{l.app ?? 'App'}</span>
          <span>{now}</span>
        </div>
        <div style={{fontSize: 42, fontWeight: 800, marginTop: 4}}>{l.title}</div>
        {l.body ? <div style={{fontSize: 36, fontWeight: 500, color: '#333', marginTop: 2}}>{l.body}</div> : null}
      </div>
    </div>
  );
};

// Dims everything outside a w x h rect centered on the layer's x/y (the layer itself is 2160x3840 so the dim covers the frame).
const Focus: React.FC<P<'focus'>> = ({l, f}) => {
  const {theme} = useStudio();
  const o = interpolate(f, [0, 8], [0, l.dim ?? 0.65], clamp);
  return (
    <div style={{width: l.w, height: l.h, borderRadius: l.radius ?? 24, boxShadow: `0 0 0 3000px rgba(0,0,0,${o})`, outline: `4px solid ${l.color ?? theme.accent}`, outlineOffset: 6}} />
  );
};

const Tap: React.FC<P<'tap'>> = ({l, f}) => {
  const {theme} = useStudio();
  const size = l.size ?? 120;
  const c = l.color ?? '#FFFFFF';
  const ring = (delay: number) => {
    const p = interpolate(f - delay, [0, 18], [0, 1], clamp);
    return <div style={{position: 'absolute', left: '50%', top: '50%', width: size * 2.2 * p, height: size * 2.2 * p, borderRadius: '50%', border: `6px solid ${c}`, opacity: 1 - p, transform: 'translate(-50%, -50%)'}} />;
  };
  const press = f < 6 ? 0.85 : 1;
  return (
    <div style={{position: 'relative', width: size, height: size}}>
      {ring(2)}
      {ring(9)}
      <div style={{width: size, height: size, borderRadius: '50%', background: `${c}cc`, border: `6px solid ${theme.accent}`, transform: `scale(${press})`, boxShadow: '0 10px 30px rgba(0,0,0,0.4)'}} />
    </div>
  );
};

const Steps: React.FC<P<'steps'>> = ({l, f}) => {
  const {theme} = useStudio();
  const fill = interpolate(f, [0, 12], [0, 1], {...clamp, easing: easeOut});
  return (
    <div style={{width: 820, display: 'flex', flexDirection: 'column', alignItems: 'center', gap: 16}}>
      <div style={{fontFamily: font(theme.font), fontWeight: 900, fontSize: 40, color: theme.fg, letterSpacing: 2, textTransform: 'uppercase'}}>{l.label ?? `${l.current}/${l.total}`}</div>
      <div style={{display: 'flex', gap: 12, width: '100%'}}>
        {Array.from({length: l.total}, (_, i) => (
          <div key={i} style={{flex: 1, height: 14, borderRadius: 7, background: 'rgba(255,255,255,0.18)', overflow: 'hidden'}}>
            <div style={{height: '100%', width: `${i < l.current - 1 ? 100 : i === l.current - 1 ? fill * 100 : 0}%`, background: l.color ?? theme.accent}} />
          </div>
        ))}
      </div>
    </div>
  );
};

const RENDER: Record<Layer['type'], React.FC<{l: any; f: number}>> = {
  title: Title, text: Text, 'glitch-text': GlitchText, emoji: Emoji, icon: IconL, counter: Counter, list: List,
  image: ImageL, video: VideoL, shape: Shape, bars: Bars, ring: Ring, split: Split, 'lower-third': LowerThird,
  cta: Cta, badge: Badge, quote: Quote, chat: Chat, prompt: Prompt, card: Card, timer: Timer, versus: Versus,
  notification: Notification, focus: Focus, tap: Tap, steps: Steps,
};

const SELF_ANIMATED = new Set(['list', 'bars', 'ring', 'chat', 'prompt', 'lower-third', 'versus', 'notification', 'counter', 'split', 'timer', 'focus', 'tap', 'steps']);

// Places a layer: x/y = center; f = frames since the layer appeared; left = frames until it disappears.
export const LayerView: React.FC<{l: Layer; f: number; left: number}> = ({l, f, left}) => {
  const {fps} = useVideoConfig();
  const C = RENDER[l.type];
  if (!C) return null;
  const defAnim = l.type === 'title' ? 'slam' : SELF_ANIMATED.has(l.type) ? 'fade' : 'pop';
  const anim = l.anim ?? defAnim;
  const inner = {...entry(anim, f, fps)};
  const out = exitStyle(l.exit ?? 'fade', left);
  return (
    // zero-size flex anchor: the child keeps its natural width (up to its own maxWidth) and is centered on x/y
    <div style={{position: 'absolute', left: l.x ?? 540, top: l.y ?? 860, width: 0, height: 0, display: 'flex', alignItems: 'center', justifyContent: 'center', opacity: l.opacity ?? 1, zIndex: l.z ?? 1}}>
      <div style={{...out, flexShrink: 0, transform: [out.transform, l.rotate ? `rotate(${l.rotate}deg)` : ''].filter(Boolean).join(' ') || undefined}}>
        <div style={inner}>
          <C l={{...l, anim}} f={f} />
        </div>
      </div>
    </div>
  );
};
