---
name: Quote and Mindset Reel
slug: quote-motivational
input: none           # optional: slow cinematic footage or an image as background
durations: [15, 20, 30]
keywords: [frase, citação, motivação, mindset, reflexão, disciplina, constância, quote, motivational, mindset, inspiration, stoic]
best_for: [a single idea worth rereading, mindset and discipline, calm or dramatic reflection, daily-post accounts, save-and-share content]
avoid_for: [tutorials, product promos, news, anything needing a proof or step list, quotes you cannot attribute or that are not original]
caption_preset: minimal
music_mood: chill
pairs_with: [fact-bomb, storytime-pov, talking-head-captions]
---

# Quote and Mindset Reel

> One idea per screen, slow and cinematic: a hook line that speaks to the viewer, the quote itself on a calm background, one reframe that gives it a use, and a "save to reread" ask. The reel wins on saves and sends, not on watch speed; retention comes from tension in the first line, big serif type, long breaths, and a loop ending that returns to the hook.

## When to use

- The content is a sentence or a short idea that can be read in 3-5 s and is worth saving.
- You want a calm, premium feel: serif type, warm light, slow movement.
- Pick `fact-bomb` for a surprising fact, `storytime-pov` for a story, `talking-head-captions` when a person speaks the idea.
- Rights: use original lines or public-domain quotes with a correct attribution; the example quote is original and attributed to a fictional name. Never attribute a made-up line to a real person.

## Structure

One idea per screen; the voice reads slowly (1.8-2.2 words/s) with 0.4-0.7 s gaps.

**15 s (about 18-24 words)**

| Beat | Time | Purpose | On screen | Voice / caption |
|---|---|---|---|---|
| Hook | 0.0-2.6 | A direct line that stops the scroll. 1 s: line fully visible (blur-in 0.3 s). 3 s: the tension is clear | `title` serif 136 px | 4-6 words, formula 1, 4 or 10 |
| Quote | 2.6-9.0 | The idea | `quote` 96 px, `spotlight` bg | Read the quote once, slowly |
| CTA + loop | 9.0-15.0 | Save ask that loops | `title` + small `text` | "Salva pra reler quando [hook situation]." |

**20 s (about 25-32 words)** - the reference cut; `example/timeline.json` is this structure at 18.6 s.

| Beat | Time | Purpose | On screen | Voice / caption |
|---|---|---|---|---|
| Hook | 0.0-3.6 | Address the viewer; one line | `gradient` dark plum bg, `title` "Você não está atrasado." (136 px, accent on last word, `blur-in`) | Silence 0.3 s then the line |
| Quote | 3.6-9.2 | The quote, alone | `spotlight` gold (`#E8C27A30`), `quote` 96 px + author; transition `blur` 18 frames | Voice reads the quote (captions hidden) |
| Reframe | 9.2-14.2 | A usable thought | `mesh` slow (speed 0.25) in plum/amber/navy, `title` 104 px with `marker` on the key word | One sentence, 6-8 words |
| CTA + loop | 14.2-18.6 | Save ask | `gradient`, `title` "Salva pra reler." (gold) + `text` muted line | Ends on the situation in the hook |

**30 s (about 40-55 words)** - add a second quote or a short "why" scene (6-8 words) between quote and reframe, and one extra breath (a 1 s hold with no voice) before the CTA. Keep one idea per screen; never two quotes on one screen. 45-60 s is out of format: use `storytime-pov` or `talking-head-captions`.

## Visual recipe

- Theme: `bg #0A0A0F`, `fg #F5EFE6` (warm white), `accent #E8C27A` (gold), `accent2 #8E7CC3` (dusty violet), `muted #9A948A`, `font Inter`, `fontDisplay DM Serif Display`, `captionFont Inter`, `grade warm`. Gold only on the word that carries the idea. The `quote` layer is always DM Serif Display (engine-fixed), so every `title` uses the same family for coherence.
- Backgrounds (cinematic slow): `gradient` `[#0A0A0F, #1B1326, #2A1B2E]` (animated slow rotation) for hook and CTA, `spotlight` (light `#E8C27A30`) for the quote (a warm pool of light), `mesh` speed 0.2-0.3 with dark blobs `[#2A1B4D, #4A2F1B, #14213D]` for the reframe. Keep luminance behind text under 25%. With footage (input both): `video` background `dim 0.45`, `blur 6`, slow clip (clouds, sea, city lights) or `image` `kenBurns` `from 1` `to 1.12`; never footage with people moving fast.
- Layers: `title` (upper false, 104-136 px, `blur-in` or `marker`), `quote` (size 90-100; engine draws the gold opening mark and the author line), `text` (muted 48 px, weight 500, `fade`), at most 2 layers per scene.
- Placement: single idea centered at y 740-760 (optical center of the safe box); text width max 860; secondary line y 810 under a title at y 640. Leave y 1000-1440 empty except captions.
- Transitions: `cut` on the first frame, then `blur` (18 frames) between all scenes: one transition type for the whole reel. No whips, no flashes, no shake.
- Overlays: `grain` 0.08, `vignette` 0.55, `progress` off (it distracts from a contemplative piece).

## Captions

- Preset `minimal` (sentence case, dark pill, active word in gold), `size 54`, `y 1190`, `maxWords 5`, `upper false`. For a dramatic variant use `neon` with `activeColor #E8C27A`.
- Hide captions while a text layer prints the same sentence: `hideDuring` covers the hook, quote and reframe scenes (here `[0, 14.2]`); captions appear only on scenes where the screen does not already say the words. This avoids reading conflict and keeps the frame calm.
- If the voice says more than the screen shows (a longer reflection), show captions everywhere and shrink the title to 96 px.

## Sound

- Music: `chill` (lo-fi piano/pads, 60-80 BPM) or `dramatic` (cello/low strings with a slow swell), starting at frame 0, 6-10 dB under the voice, no beats, `fadeOut` off for the loop.
- SFX: very few. `impact` very soft (volume 0.3) on the first word if dramatic, `swoosh-up` (volume 0.25) at the reframe; no `pop`, `ding`, `glitch` or `whoosh`. Silence is a tool: a 0.5 s drop of music before the quote.
- Voice: low, calm, 1.8-2.2 words/s, long pauses after sentences (0.6 s), no vocal smile; breathe before the last word of the quote. If using TTS, slow the speed 10% and add pauses with punctuation.

## Script recipe

- Hook formulas: 1 (contrarian claim), 4 (mistake callout), 10 (call out the audience), 18 (relatable pain). Hook is 4-6 words and names a feeling ("Você não está atrasado.").
- Beat rules: hook (feeling) -> quote (idea) -> reframe (usable action, 6-8 words) -> save CTA that returns to the hook situation. One idea per screen; each screen has one text layer.
- Words: 18-24 for 15 s, 25-32 for 20 s, 40-55 for 30 s.
- The quote is under 12 words, rhythmic (two parts), and not a platitude; avoid "acredite em você" clichés. A concrete image beats an abstraction.
- CTA: "Salva pra reler" or "Manda pra quem precisa". One only.

**Example PT-BR (about 29 words, 19 s)**

| Time | VO | On screen |
|---|---|---|
| 0.3-2.2 | "Você não está atrasado." | Title, blur-in |
| 4.2-7.4 | "Quem não desiste chega no próprio tempo." | Quote + author "Mara Teixeira" (fictional) |
| 9.6-13.0 | "Só compare com quem você era ontem." | Title with marker on "ontem." |
| 14.4-18.2 | "Salva pra reler quando achar que está atrasado." | "Salva pra reler." + muted line; loops into the hook |

**Example English (about 28 words, 19 s)**

| Time | VO | On screen |
|---|---|---|
| 0.3-2.2 | "You are not late." | Title, blur-in |
| 4.2-7.6 | "Whoever keeps going arrives in their own time." | Quote + author "Mara Teixeira" (fictional) |
| 9.6-13.2 | "Only compare yourself to who you were yesterday." | Title with marker on "yesterday." |
| 14.4-18.4 | "Save this for the day you feel behind." | "Save to reread." + muted line; loops into the hook |

## Timeline skeleton

```json
{
  "theme": {"bg": "#0A0A0F", "fg": "#F5EFE6", "accent": "#E8C27A", "accent2": "#8E7CC3", "muted": "#9A948A", "font": "Inter", "fontDisplay": "DM Serif Display", "captionFont": "Inter", "grade": "warm"},
  "scenes": [
    {"id": "hook", "duration": 3.6, "background": {"type": "gradient", "colors": ["#0A0A0F", "#1B1326", "#2A1B2E"], "angle": 200},
     "layers": [{"type": "title", "text": "<4-6 words>", "highlight": ["<last word>"], "size": 136, "y": 760, "upper": false, "anim": "blur-in", "maxWidth": 860}]},
    {"id": "quote", "duration": 5.6, "transitionIn": "blur", "transitionFrames": 18, "background": {"type": "spotlight", "light": "#E8C27A30"},
     "layers": [{"type": "quote", "text": "<under 12 words>", "author": "<name>", "size": 96, "y": 740, "anim": "blur-in"}]},
    {"id": "reframe", "duration": 5, "transitionIn": "blur", "transitionFrames": 18, "background": {"type": "mesh", "colors": ["#2A1B4D", "#4A2F1B", "#14213D", "#2A1B4D"], "speed": 0.25},
     "layers": [{"type": "title", "text": "<6-8 words>", "highlight": ["<key word>"], "size": 104, "y": 760, "upper": false, "anim": "marker"}]},
    {"id": "cta", "duration": 4.4, "transitionIn": "blur", "transitionFrames": 18, "background": {"type": "gradient", "colors": ["#0A0A0F", "#1B1326", "#2A1B2E"], "angle": 160},
     "layers": [{"type": "title", "text": "Salva pra reler.", "size": 112, "y": 640, "upper": false, "color": "#E8C27A"},
                {"type": "text", "text": "um pensamento por dia", "size": 48, "y": 810, "color": "#9A948A", "weight": 500, "at": 0.8}]}
  ],
  "captions": {"preset": "minimal", "y": 1190, "size": 54, "upper": false, "hideDuring": [[0, 14.2]]},
  "overlays": {"progress": false, "grain": 0.08, "vignette": 0.55}
}
```

## Do / Don't

- Do give every idea its own screen and at least 4 s on the quote.
- Do keep one transition type (`blur`) and slow backgrounds.
- Do put gold on exactly one word per screen.
- Do keep captions silent where the screen already prints the text.
- Do write the CTA so its last words connect to the hook (loop).
- Don't use two quotes on one screen or more than 12 words in the quote.
- Don't attribute original lines to real people; fictional or no author.
- Don't use fast cuts, glitch, shake, flash or loud SFX.
- Don't use stock-looking "sunrise on a mountain" clichés without a purpose; prefer abstract light.
- Don't put text under y 1000 except captions.

## Agent checklist

1. Frame 0 shows the hook line (blur-in finishes by 0.3 s); no black frame.
2. Hook is 6 words or fewer and speaks to the viewer's feeling.
3. The quote is under 12 words, fits in 3 lines at 96 px, and the attribution is original, fictional or verified.
4. Every scene has one text idea; at most 2 layers; text width stays inside x 80-940.
5. Captions are hidden where a text layer repeats the voice and shown on the CTA scene.
6. Background luminance behind text is low (check stills: text contrast at least 4.5:1) and scenes differ slightly in color.
7. Only `blur` transitions after scene 1; no flashes or shakes.
8. Music is 6-10 dB under the voice, no beat; SFX count is 2 or fewer.
9. The last spoken words flow into the first line.
10. Stills at the end of each scene show no clipped serif descenders and the `marker` highlight fully drawn.

## Engine gaps

- `quote` layer: font fixed to DM Serif Display, quotation mark and author prefix ("— ") are hard-coded; no `highlight` for a key word, no line-by-line reveal, no right-aligned or left-aligned variants.
- No particle, bokeh, light-leak or film-dust background (repertoire 6.4); `mesh` blobs can look blurry-bright, and `gradient animate` only rotates the angle. No slow-zoom on a plain background without a media file.
- No `image` generator for abstract cinematic backdrops, so "cinematic" means footage the user supplies.
- `title` `marker` anim works only on `highlight` words and uses dark text (#111) on the accent; there is no way to choose a different marker color or a hand-drawn underline style (the `shape` underline draws, but cannot be anchored to a word).
- `minimal` captions chunk by punctuation/pause, so a sentence can split mid-phrase; there is no per-word fade for a slow reading style.
- No word-by-word fade-in text reveal for the quote itself (`kinetic` is bouncy, not calm).
