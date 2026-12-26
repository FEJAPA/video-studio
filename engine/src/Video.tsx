import React from 'react';
import {AbsoluteFill, Audio, Freeze, interpolate, Sequence, staticFile, useCurrentFrame, useVideoConfig} from 'remotion';
import {clamp} from './anim';
import {Bg, GRADES, Grain, Vignette} from './backgrounds';
import {CaptionsView} from './captions';
import {StudioCtx} from './ctx';
import {font} from './fonts';
import {LayerView} from './layers';
import {DEFAULT_TRANSITION_FRAMES, effectStyle, TransitionIn} from './transitions';
import {DEFAULT_THEME, sceneStarts, totalDuration, type Scene, type Timeline, type Word} from './types';

const asset = (s: string) => (/^(https?:|data:)/.test(s) ? s : staticFile(s.replace(/^\.?\//, '')));

// The last frame of a scene, silent, kept behind the entrance of the next one.
const mute = (s: Scene): Scene => ({
  ...s,
  background: s.background?.type === 'video' ? {...s.background, muted: true} : s.background,
  layers: s.layers?.map((l) => (l.type === 'video' ? {...l, volume: 0} : l)),
});

const SceneView: React.FC<{s: Scene; frames: number}> = ({s, frames}) => {
  const f = useCurrentFrame();
  const {fps} = useVideoConfig();
  const theme = React.useContext(StudioCtx).theme;
  return (
    <TransitionIn type={s.transitionIn} n={s.transitionFrames} from={s.transitionFrom}>
      <AbsoluteFill style={{background: theme.bg}} />
      <Bg bg={s.background} theme={theme} sceneFrames={frames} />
      {(s.layers ?? []).map((l, i) => {
        const a = Math.round((l.at ?? 0) * fps);
        const end = l.dur !== undefined ? a + Math.round(l.dur * fps) : frames;
        if (f < a || f >= end) return null;
        return <LayerView key={i} l={l} f={f - a} left={end - f} />;
      })}
    </TransitionIn>
  );
};

// Speech intervals from the caption words, used to duck the music under the voice.
const speechAt = (words: Word[], t: number) => {
  let d = Infinity;
  for (const w of words) {
    if (t >= w.start - 0.15 && t <= w.end + 0.25) return 0;
    d = Math.min(d, Math.abs(t - w.start), Math.abs(t - w.end));
  }
  return d;
};

const Progress: React.FC<{color: string; position: 'top' | 'bottom'}> = ({color, position}) => {
  const f = useCurrentFrame();
  const {durationInFrames} = useVideoConfig();
  return (
    <div style={{position: 'absolute', left: 0, right: 0, [position]: 0, height: 12, background: 'rgba(255,255,255,0.18)', zIndex: 60}}>
      <div style={{height: '100%', width: `${(f / durationInFrames) * 100}%`, background: color}} />
    </div>
  );
};

export const Video: React.FC<{timeline: Timeline; words?: Word[]}> = ({timeline, words: wordsProp}) => {
  const frame = useCurrentFrame();
  const {fps} = useVideoConfig();
  const t = timeline;
  const theme = {...DEFAULT_THEME, ...(t.theme ?? {})};
  const starts = sceneStarts(t);
  const words = wordsProp ?? t.captions?.words ?? [];
  const fx = effectStyle(t.effects, frame, fps);
  const total = totalDuration(t);
  const music = t.audio?.music;
  const ov = t.overlays ?? {};
  const prog = ov.progress === undefined ? false : ov.progress;
  const progCfg = typeof prog === 'object' ? prog : {};

  return (
    <StudioCtx.Provider value={{theme, lang: t.meta?.lang ?? 'pt-BR'}}>
      <AbsoluteFill style={{background: theme.bg, fontFamily: font(theme.font)}}>
        <AbsoluteFill style={{...fx.style, filter: [fx.style.filter, GRADES[theme.grade]].filter(Boolean).join(' ') || undefined}}>
          {t.scenes.map((s, i) => {
            const from = Math.round(starts[i] * fps);
            const frames = Math.max(1, Math.round(s.duration * fps));
            const next = t.scenes[i + 1];
            const type = next?.transitionIn ?? 'cut';
            const hold = next && type !== 'cut' ? Math.min((next.transitionFrames ?? DEFAULT_TRANSITION_FRAMES[type]) + 2, Math.round(next.duration * fps)) : 0;
            return (
              <React.Fragment key={i}>
                {hold > 0 ? (
                  <Sequence from={from + frames} durationInFrames={hold} name={`behind-${i + 2}`}>
                    <Freeze frame={frames - 1}>
                      <AbsoluteFill style={{isolation: 'isolate'}}>
                        <SceneView s={mute(s)} frames={frames} />
                      </AbsoluteFill>
                    </Freeze>
                  </Sequence>
                ) : null}
                <Sequence from={from} durationInFrames={frames} name={s.id ?? `scene-${i + 1}`}>
                  <SceneView s={s} frames={frames} />
                </Sequence>
              </React.Fragment>
            );
          })}
        </AbsoluteFill>
        {ov.vignette ? <Vignette amount={ov.vignette} /> : null}
        {ov.grain ? <Grain amount={ov.grain} /> : null}
        {fx.flash ? <AbsoluteFill style={{background: fx.flash.color, opacity: fx.flash.o, zIndex: 40}} /> : null}
        {t.captions ? <CaptionsView c={t.captions} words={words} /> : null}
        {prog ? <Progress color={progCfg.color ?? theme.accent} position={progCfg.position ?? 'top'} /> : null}
        {ov.handle || t.meta?.handle ? (
          <div style={{position: 'absolute', right: 150, top: 1450, fontFamily: font(theme.font), fontWeight: 700, fontSize: 32, color: 'rgba(255,255,255,0.55)', zIndex: 55}}>{ov.handle ?? t.meta?.handle}</div>
        ) : null}

        {t.audio?.voice ? (
          <Sequence from={Math.round((t.audio.voice.start ?? 0) * fps)}>
            <Audio src={asset(t.audio.voice.src)} volume={t.audio.voice.volume ?? 1} />
          </Sequence>
        ) : null}
        {music ? (
          <Sequence from={Math.round((music.start ?? 0) * fps)}>
            <Audio
              src={asset(music.src)}
              volume={(f) => {
                const tt = f / fps + (music.start ?? 0);
                const base = music.volume ?? 0.5;
                const duck = music.duck ?? 0.3; // fraction of base kept under the voice
                const d = words.length ? speechAt(words, tt) : Infinity;
                const k = interpolate(d, [0, 0.35], [duck, 1], clamp);
                const fadeOut = music.fadeOut ?? 1.2;
                const tail = interpolate(tt, [total - fadeOut, total], [1, 0], clamp);
                const head = interpolate(tt, [0, 0.3], [0, 1], clamp);
                return base * k * tail * head;
              }}
            />
          </Sequence>
        ) : null}
        {(t.audio?.sfx ?? []).map((x, i) => (
          <Sequence key={i} from={Math.max(0, Math.round((x.at - (x.lead ?? 0)) * fps))}>
            <Audio src={asset(x.src)} volume={x.volume ?? 0.7} />
          </Sequence>
        ))}
      </AbsoluteFill>
    </StudioCtx.Provider>
  );
};
