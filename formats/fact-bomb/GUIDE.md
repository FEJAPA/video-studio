---
name: Fact Bomb
slug: fact-bomb
input: none
durations: [15, 30, 45]
keywords: [você sabia, did you know, curiosidades, fatos, fato chocante, shocking fact, número absurdo, trivia, ciência, facts]
best_for: [curiosidades de ciência, natureza, espaço, corpo humano, história, números que surpreendem, canais de fatos diários]
avoid_for: [temas que exigem nuance ou fonte longa (saúde, finanças, política), conteúdo sem número ou contraste concreto, tutorial]
caption_preset: keyword-pop
music_mood: tech
pairs_with: [top-list, quiz-challenge, myth-vs-fact]
---

# Fact Bomb

> Four to six facts in a row, each 3-5 s, each built around one shocking number that lands as a graphic
> (counter, ring or bars) with a hit sound. The viewer never waits: every fact is a mini-hook, a mini-payoff,
> and a cut. The retention idea is stacked micro-payoffs, so the question "what's the next one?" never fades.

## When to use
- You have 3-6 verifiable facts, each with a number or a contrast ("3000 anos", "80%", "dia maior que ano").
- The audience wants speed and surprise, not explanation. Each fact needs one sentence of context at most.
- Facts must be real and checkable. If a fact has no source you can name from memory with confidence, drop it.
- A single deep fact with a story: use a story/explainer format. A ranking of items: use `top-list`.
  Facts that fight a belief: use `myth-vs-fact`.

## Structure
Fact beats are 3-5 s. First fact is strong (micro-payoff by 30%), the shock peak is last.

**15 s (2 facts)**

| Beat | Time | Purpose | On screen | Voice / caption |
|---|---|---|---|---|
| Hook | 0.0-2.0 | Name the format and tease a number. Frame 0: glitch title already visible; by 1.0 s "você sabia" spoken | `glitch-text`, `badge` | "Você sabia? Dois fatos que parecem mentira." |
| Fact 1 | 2.0-6.5 | Number + one line | `counter` + `emoji` | 9-11 words |
| Fact 2 | 6.5-12.5 | Bigger number, flash | `ring` or `bars` | 9-11 words |
| CTA + loop | 12.5-15.0 | Comment question | `cta` | "Qual te chocou?" |

**30 s (4 facts; reference timeline in `example/`, 21.8 s with 4 facts, extend with a 5th fact for a full 30 s)**

| Beat | Time | Purpose | On screen | Voice / caption |
|---|---|---|---|---|
| Hook | 0.0-2.6 | Promise "4 fatos", glitch on the title, first change at 0.4 s (emoji) | `badge` y 340, `glitch-text` 150 px y 620, `emoji` y 900 | "Você sabia? Quatro fatos que parecem mentira." |
| Fact 1 | 2.6-6.8 | Warm-up, easy wow | `counter` 0 to N, 1.3 s count, `emoji` at 1.4 s | one sentence with the number, one with the proof |
| Fact 2 | 6.8-10.8 | Speed up | `counter` 280 px different color, `shake` at the landing | 9 words |
| Fact 3 | 10.8-15.0 | Visual variety: percentage | `ring` 520 px, y 680 | 10 words |
| Fact 4 | 15.0-19.0 | Peak: comparison | `bars` (2 items) + `title` | 9 words, `flash` transition |
| CTA + loop | 19.0-21.8 | One question, last words lead into the hook | `cta` | "Qual fato te chocou mais?" |

**45-60 s (6 facts)**: 3 s hook, six 5-s facts, a re-hook "o próximo é o pior" at fact 4 with `riser` + `glitch` transition,
4 s CTA. Add a `zoom-punch` and one full-screen `title` (one-word shock) as a reset every 10-12 s.

## Visual recipe
- Theme: `bg #05070D`, `accent #00E5FF` (cyan), `accent2 #FF2D55` (hot red-pink), muted data colour `#FFE14D`,
  `fontDisplay Anton`, `font Space Grotesk`, `captionFont Montserrat`. Tech-feel; the same palette every fact.
- Backgrounds: `grid` (color #05070D, lineColor #0E2A3A, size 90, glow #00E5FF) as the home base; alternate with
  `gradient` #05070D to #2A0A18 (danger/energy, angle 160) and #05070D to #06223A (water/calm, angle 180).
- Fact scene layout: `badge` "Fato N" y 340 (accent bg, text #05070D, size 40); hero graphic y 600-680; supporting emoji y 900-920 (`at` 1.0-1.4 s so it lands after the number).
- Hero graphics by data type:
  - one big number -> `counter`, `size 170-280`, `countDur 0.9-1.3`, `label` below (<= 32 chars). 170 px for 8 characters like "3.000 anos"; 280 px only for <= 4 characters.
  - a percentage -> `ring` `size 520`, `value` 0-100, `label` <= 22 chars (it wraps in the hole; keep it to 2 lines).
  - a comparison -> `bars`, 2-3 items, `max` slightly above the biggest value, `unit` with leading space, `width 860`, `at 0.5`; add a `title` above it (150 px, y 480) that states the conclusion ("Dia > Ano").
  - the hook -> `glitch-text` 150 px (box is 980 px wide; keep text <= 12 characters).
- Transitions: hook `cut`; then rotate `glitch`, `zoom-punch`, `whip-up`, `flash`; CTA `glitch`. Never two identical in a row.
- Overlays: `progress {color #00E5FF, position top}`, `grain 0.06`, `vignette 0.4`.
- Effects: `rgb-split` on the hook (0.2 s, 0.4 s) and on the peak fact; `shake` (intensity 10-14, 0.3-0.4 s) when a counter lands; `flash` at the start of the final fact.
- Use `glitch-text` at most twice per video (hook and one reset); it loses force if it is everywhere.

## Captions
- Preset `keyword-pop`, `y 1180`, `maxWords 3`. Keywords are the nouns carrying the claim (mel, raios, oceano, Vênus) plus "mil", "dia", "ano" when they are the number words.
- Caption words mirror the voice; the number graphic carries the digits. Do not spell the digit twice in the same second.
- `hideDuring` the CTA scene (the `cta` layer repeats the question). Keep captions during facts: the graphic holds the number, the voice holds the context.

## Sound
- Music `tech`, volume 0.16, `duck` 0.55; keep the beat steady so cuts can land on it.
- SFX: `glitch` on the hook and on glitch transitions; `whoosh` on every cut; `click` x N while the counter runs (1 per 0.15 s) or a rising `riser` for a 1.3 s count; `ding` when it settles; `impact` for the peak fact; `pop` for the emoji.
- Voice: fast creator pace (3.0-3.3 words/s), deadpan delivery, 0.3 s of silence right before each number.

## Script recipe
- Hooks that fit: 16 (shock stat), 20 (pattern break), 3 (curiosity gap), 5 (direct question). Start with "Você sabia?" only if the number follows within 2 s.
- Each fact: sentence 1 = claim with the number (<= 8 words); sentence 2 = proof or consequence (<= 6 words). Total 9-12 words.
- Numbers in the voice text are spelled out for TTS ("três mil anos", "cem raios por segundo").
- Order: easiest wow first, weirdest last. Never put the weakest fact last.
- Re-state the count: "o próximo é o pior" as an open loop between fact 2 and 3.
- Word budget: 30 s = 75-90 PT words at fast pace (the example uses 52 words in 21.8 s).

**PT-BR, 30 s (about 55 words, about 21 s at fast pace; add a fifth fact to fill 30 s)**
> Você sabia? Quatro fatos que parecem mentira.
> O mel nunca estraga. Acharam mel de três mil anos e ainda estava bom.
> Caem cerca de cem raios por segundo na Terra. Agora mesmo.
> Mais de oitenta por cento do oceano nunca foi explorado.
> Em Vênus, um dia dura mais que um ano. O planeta gira devagar demais.
> Qual fato te chocou mais? Comenta o número.

**English, 30 s (about 55 words, about 21 s at fast pace; add a fifth fact to fill 30 s)**
> Did you know? Four facts that sound fake.
> Honey never goes bad. They found three-thousand-year-old honey, and it was still fine.
> About a hundred lightning bolts hit Earth every second. Right now.
> More than eighty percent of the ocean has never been explored.
> On Venus, a day lasts longer than a year. The planet spins too slowly.
> Which fact shocked you most? Comment the number.

(Check every fact before delivering: the example facts are honey, lightning rate, unexplored ocean share, Venus rotation vs orbit. Soften to "cerca de" / "about" when the source gives a range.)

## Timeline skeleton
```json
{"id": "fato-1", "duration": 4.2, "transitionIn": "glitch",
 "background": {"type": "grid", "color": "#05070D", "lineColor": "#0E2A3A", "size": 90, "glow": "#00E5FF"},
 "layers": [
  {"type": "badge", "text": "Fato 1", "color": "#00E5FF", "textColor": "#05070D", "size": 40, "y": 340},
  {"type": "counter", "from": 0, "to": 3000, "suffix": " anos", "countDur": 1.3, "size": 170,
   "label": "e o mel ainda dava pra comer", "y": 600},
  {"type": "emoji", "char": "🍯", "size": 150, "y": 900, "at": 1.4}]}
```
Set `meta.lang` to `pt-BR` so counters print `3.000`; use `en` for `3,000`.

## Do / Don't
- Do land the number visually within 0.8 s of the scene start and finish the count before the sentence ends.
- Do keep one hero graphic per fact; the emoji is garnish and comes later.
- Do vary the graphic type (counter, ring, bars) across facts so the pattern interrupt is built in.
- Do keep facts 3-5 s; if one needs 6 s, split it or cut it.
- Don't invent or round a number to make it shinier; label estimates ("cerca de", `prefix "~"`).
- Don't stack two numbers on one screen unless they are the comparison itself (`bars`).
- Don't use the same transition twice in a row or `glitch-text` more than twice.
- Don't add a fact that needs a caveat longer than the fact.

## Agent checklist
1. Frame 0 has the glitch title and badge; "você sabia" spoken by 1 s; hook complete by 2.6 s.
2. Every fact scene is 3-5 s and has exactly one hero graphic.
3. Counter text fits: 170 px for "3.000 anos", `ring` label wraps in 2 lines, `bars` labels not clipped.
4. Layers stay in y 300-1000 and x 80-940; captions at y 1180 collide with nothing.
5. Each fact has a sound hit (`ding`/`impact`/`pop`) at the moment the number settles.
6. The last fact is the strongest and has `flash` or `rgb-split`.
7. Every fact verified; estimates carry `~` or "cerca de".
8. One CTA question in the last 3 s; captions hidden there.
9. Transitions rotate; `glitch-text` used at most twice.
10. Voice duration matches the scene durations (re-time scenes to the TTS, not the reverse).

## Engine gaps
- `counter` formats decimals/thousands only by `meta.lang`; there is no unit abbreviation ("3 mil", "2,5 bi") or compact notation, and `label` has a fixed 52 px size.
- `ring` always prints `value%`; it cannot show a non-percentage center (e.g. "3 de 4") or a custom colour for the track.
- `bars` has no highlight/emphasis state for the winning bar and no `at`-staggered reveal controls other than the fixed 6-frame stagger.
- `glitch-text` has a fixed 980 px box, no wrapping control, and no font, colour-split or intensity options.
- No `sfx` generation inside timeline.json: sound cues need pre-rendered files (`scripts/sfx.py`), so the example is silent.
