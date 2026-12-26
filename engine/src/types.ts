// Contract of timeline.json. Times are in SECONDS; layer times are relative to their scene.
// Coordinates are in px of the 1080x1920 frame; x/y place the CENTER of a layer.

export type Theme = {
  bg?: string; // base background color
  fg?: string; // main text color
  accent?: string; // highlight color (active caption word, keywords)
  accent2?: string; // second accent
  muted?: string; // secondary text
  font?: string; // body font (see fonts.ts)
  fontDisplay?: string; // titles font
  captionFont?: string;
  grade?: 'none' | 'warm' | 'teal-orange' | 'mono' | 'neon' | 'cool' | 'vivid';
};

export type Background =
  | {type: 'solid'; color?: string}
  | {type: 'gradient'; colors?: string[]; angle?: number; animate?: boolean}
  | {type: 'mesh'; colors?: string[]; speed?: number}
  | {type: 'grid'; color?: string; lineColor?: string; size?: number; glow?: string}
  | {type: 'dots'; color?: string; dotColor?: string; size?: number}
  | {type: 'spotlight'; color?: string; light?: string}
  | {type: 'image'; src: string; kenBurns?: boolean; from?: number; to?: number; blur?: number; dim?: number}
  | {
      type: 'video';
      src: string;
      trimStart?: number; // s into the source
      volume?: number; // 0 mutes
      muted?: boolean;
      fit?: 'cover' | 'contain';
      dim?: number; // 0-1 black overlay
      blur?: number;
      zooms?: {at: number; dur?: number; scale?: number; x?: number; y?: number}[]; // punch-ins, scene-relative
    };

export type Anim =
  | 'none' | 'fade' | 'pop' | 'slam' | 'slide-up' | 'slide-down' | 'slide-left' | 'slide-right'
  | 'typewriter' | 'kinetic' | 'marker' | 'float' | 'shake' | 'spin' | 'draw' | 'blur-in' | 'stamp';

type LayerBase = {
  at?: number; // s after scene start (default 0)
  dur?: number; // s visible (default: to scene end)
  x?: number;
  y?: number;
  anim?: Anim;
  exit?: 'none' | 'fade' | 'pop' | 'slide-down';
  rotate?: number;
  opacity?: number;
  z?: number;
};

export type Layer = LayerBase &
  (
    | {type: 'title'; text: string; size?: number; color?: string; highlight?: string[]; font?: string; maxWidth?: number; align?: 'left' | 'center' | 'right'; upper?: boolean; stroke?: boolean; box?: string}
    | {type: 'text'; text: string; size?: number; color?: string; weight?: number; font?: string; maxWidth?: number; align?: 'left' | 'center' | 'right'; highlight?: string[]; box?: string}
    | {type: 'emoji'; char: string; size?: number}
    | {type: 'icon'; name: string; size?: number; color?: string}
    | {type: 'counter'; from?: number; to: number; prefix?: string; suffix?: string; decimals?: number; countDur?: number; size?: number; color?: string; label?: string}
    // list: start/step make countdowns (start 5, step -1); marks mixes check/cross per item
    | {type: 'list'; items: string[]; style?: 'check' | 'number' | 'bullet' | 'cross'; marks?: ('check' | 'cross')[]; start?: number; step?: number; stagger?: number; size?: number; width?: number; color?: string}
    | {type: 'image'; src: string; w?: number; h?: number; radius?: number; shadow?: boolean; border?: string; fit?: 'cover' | 'contain'; kenBurns?: boolean}
    | {type: 'video'; src: string; w?: number; h?: number; radius?: number; trimStart?: number; volume?: number; fit?: 'cover' | 'contain'; kenBurns?: boolean}
    | {type: 'shape'; kind: 'circle' | 'rect' | 'underline' | 'arrow' | 'ring' | 'strike'; w?: number; h?: number; color?: string; stroke?: number; fill?: string; direction?: number}
    | {type: 'bars'; items: {label: string; value: number; color?: string}[]; max?: number; width?: number; unit?: string; highlight?: number}
    | {type: 'ring'; value: number; label?: string; size?: number; color?: string; center?: string}
    | {type: 'split'; left: {label: string; color?: string; src?: string; text?: string; labelColor?: string; strike?: boolean}; right: {label: string; color?: string; src?: string; text?: string; labelColor?: string; strike?: boolean}; h?: number; w?: number; textSize?: number}
    | {type: 'lower-third'; title: string; subtitle?: string; color?: string}
    | {type: 'cta'; text: string; sub?: string; icon?: string; color?: string}
    | {type: 'badge'; text: string; color?: string; textColor?: string; size?: number}
    | {type: 'quote'; text: string; author?: string; size?: number; w?: number}
    | {type: 'chat'; messages: {from: 'me' | 'them' | 'ai'; text: string; name?: string}[]; stagger?: number; width?: number; typing?: boolean}
    | {type: 'prompt'; text: string; label?: string; cps?: number; width?: number; response?: string; highlight?: string[]}
    // card: chip = letter/number slot (quiz options), state recolors it (correct green, wrong red, dim faded)
    | {type: 'card'; title: string; body?: string; icon?: string; emoji?: string; w?: number; color?: string; fill?: string; border?: string; chip?: string; state?: 'correct' | 'wrong' | 'dim'}
    | {type: 'timer'; seconds: number; size?: number; color?: string; ring?: boolean}
    | {type: 'versus'; left: string; right: string; leftColor?: string; rightColor?: string; size?: number}
    | {type: 'notification'; app?: string; title: string; body?: string; icon?: string; w?: number}
    | {type: 'glitch-text'; text: string; size?: number; color?: string; w?: number; font?: string}
    // focus: dims everything outside a rect (tutorials); tap: click ripple at x/y
    | {type: 'focus'; w: number; h: number; dim?: number; radius?: number; color?: string}
    | {type: 'tap'; size?: number; color?: string}
    // steps: segmented progress "2/4" (current is 1-based)
    | {type: 'steps'; total: number; current: number; label?: string; color?: string}
  );

export type Transition =
  | 'cut' | 'zoom-punch' | 'zoom-out' | 'whip-left' | 'whip-right' | 'whip-up' | 'flash' | 'glitch'
  | 'slide-up' | 'slide-left' | 'circle-wipe' | 'blur' | 'spin';

export type Scene = {
  id?: string;
  start?: number; // s; default: end of the previous scene
  duration: number; // s
  transitionIn?: Transition;
  transitionFrames?: number;
  transitionFrom?: {x: number; y: number}; // px; circle-wipe opens and zoom-punch grows from this point (what was tapped)
  background?: Background;
  layers?: Layer[];
  note?: string; // director's note, ignored by the engine
};

export type Word = {text: string; start: number; end: number; emph?: boolean};

export type CaptionPreset = 'karaoke-pop' | 'keyword-pop' | 'boxed-word' | 'bounce' | 'minimal' | 'typewriter' | 'neon' | 'none';

export type Captions = {
  words?: Word[]; // inline words, or
  src?: string; // path to a captions.json (array of Word) inside the job folder (loaded by render.mjs)
  preset?: CaptionPreset;
  y?: number; // vertical center in px (default 1180)
  size?: number;
  maxWords?: number; // words per chunk (default 3)
  upper?: boolean;
  keywords?: string[]; // words to emphasize (lowercase match)
  color?: string;
  activeColor?: string;
  box?: string; // minimal preset: css color behind the text, or 'none' (default: dark box, none when color is a dark hex)
  hideDuring?: [number, number][]; // s ranges with no captions
};

export type Effect =
  | {type: 'shake'; at: number; dur?: number; intensity?: number}
  | {type: 'flash'; at: number; dur?: number; color?: string}
  | {type: 'zoom'; at: number; dur?: number; scale?: number; x?: number; y?: number} // x/y = zoom origin in px
  | {type: 'rgb-split'; at: number; dur?: number};

export type Sfx = {src: string; at: number; volume?: number; lead?: number}; // at = the visible moment; lead = s before it that the sound starts (hit_s printed by sfx.py)

export type Timeline = {
  meta?: {title?: string; lang?: string; fps?: number; width?: number; height?: number; format?: string; handle?: string};
  theme?: Theme;
  scenes: Scene[];
  captions?: Captions;
  audio?: {
    voice?: {src: string; volume?: number; start?: number};
    music?: {src: string; volume?: number; duck?: number; start?: number; fadeOut?: number};
    sfx?: Sfx[];
  };
  effects?: Effect[];
  overlays?: {progress?: boolean | {color?: string; position?: 'top' | 'bottom'}; grain?: number; vignette?: number; handle?: string};
};

export const DEFAULT_THEME: Required<Theme> = {
  bg: '#0B0B10',
  fg: '#FFFFFF',
  accent: '#FFE14D',
  accent2: '#FF4D8D',
  muted: '#A6A6B3',
  font: 'Inter',
  fontDisplay: 'Anton',
  captionFont: 'Montserrat',
  grade: 'none',
};

export const sceneStarts = (t: Timeline): number[] => {
  const out: number[] = [];
  let cursor = 0;
  for (const s of t.scenes) {
    const st = s.start ?? cursor;
    out.push(st);
    cursor = st + s.duration;
  }
  return out;
};

export const totalDuration = (t: Timeline): number => {
  const starts = sceneStarts(t);
  let end = 0;
  t.scenes.forEach((s, i) => {
    end = Math.max(end, starts[i] + s.duration);
  });
  return Math.max(end, 0.5);
};
