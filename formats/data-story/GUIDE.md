---
name: Data Story
slug: data-story
input: none
durations: [15, 30, 45]
keywords: [estatística, dado, número, gráfico, tendência, pesquisa, dados, infográfico, stat, data, chart, trend, statistic, explainer]
best_for: [one striking statistic, a trend with a clear before/after, money and time costs, "what the numbers say" explainers, finance, health, tech and economy topics]
avoid_for: [claims without a source, many unrelated numbers, opinion pieces, emotional storytelling, anything where the number is not surprising or personal]
caption_preset: keyword-pop
music_mood: tech
pairs_with: [fact-bomb, myth-vs-fact, top-list, talking-head-captions]
---

# Data Story

> One number, made visual and made personal. A giant `counter` stops the scroll, a `bars` or `ring` makes the proportion obvious, a source badge earns trust, a context scene multiplies the number into something the viewer feels, and the last scene says what to do about it. The retention idea is "shock, prove, scale up, act": every scene changes the number's meaning instead of repeating it.

## When to use

- You have one headline number (cost, share, growth, time) from a source you can name.
- The number becomes bigger or closer when multiplied or compared: per year, in 5 years, per person, vs the average.
- Pick `fact-bomb` when the number needs no visual proof and 12 s is enough. Pick `myth-vs-fact` when the number refutes a belief. Pick `top-list` when there are several numbers ranked.
- Rule: if you cannot say where the number comes from in one line, do not use this format. Example timeline numbers are illustrative; the real video needs a real source and year, spoken or shown.

## Structure

**15 s (about 36-40 words)**

| Beat | Time | Purpose | On screen | Voice / caption |
|---|---|---|---|---|
| Hook | 0.0-3.0 | The number, first frame. 1 s: counter already counting; 3 s: unit and meaning clear | `title` (y 400) + `counter` (y 760, 210 px) + source `badge` (y 1385) | Number + what it is, 8-10 words |
| Proof | 3.0-8.0 | Make the proportion visible | `bars` (2 items) or `ring` | One comparison sentence |
| So what | 8.0-12.0 | What it means for the viewer | `list` 2 items or `text` | One action |
| CTA | 12.0-15.0 | One comment question | `title` question + `cta` | "Qual você faria?" |

**30 s (about 65-75 words)** - the reference cut; `example/timeline.json` is this structure at 26 s.

| Beat | Time | Purpose | On screen | Voice / caption |
|---|---|---|---|---|
| Hook | 0.0-3.4 | The number. State what it is by 3 s | `grid` bg with amber glow; `title` "Você paga e nem usa" (Anton 110) + `counter` R$ 2.568 (countDur 1.6, label "por ano") + source `badge` | Hook formula 16 (shock stat) or 2 |
| Proof A | 3.4-8.0 | Concrete breakdown (micro-payoff by 30%) | `dots` bg; `text` heading + `bars` 2 items (cyan = total, amber = used), `max` = largest | "São seis pagas e só duas usadas" |
| Proof B | 8.0-12.6 | Share of people | `ring` value 67 (size 560, amber) + source `badge` | "Dois em cada três esquecem" |
| Context | 12.6-17.2 | Multiply the number: time or people (open loop closes here) | `text` "Faz a conta:" + `counter` R$ 12.840 (size 190); `flash` effect at the start | "Em cinco anos, isso vira doze mil" |
| What it means | 17.2-22.4 | Action | `badge` "O que isso significa" (cyan) + `list` check size 50, 3 items | Imperatives, 3 verbs |
| CTA | 22.4-26.4 | One comment CTA | `title` question + `cta` chat icon | "Qual você cancela hoje?" |

**45-60 s (about 105-130 words)** - add (a) a trend scene (`bars` with 3-4 items: 2019 / 2022 / 2025) at 8-14 s, (b) a "but" re-hook at 24-27 s ("Mas olha de onde vem esse número") with a methodology line, (c) a second `ring` for a second angle. One new number at most every 8 s; a reset (transition + SFX) every 10-12 s.

## Visual recipe

- Theme: `bg #0B1220`, `fg #FFFFFF`, `accent #FFC857` (amber: the stat), `accent2 #3DDCFF` (cyan: the comparison), `muted #9FB0D0`, `font Inter`, `fontDisplay Anton`, `captionFont Montserrat`. Amber is always "the number that matters"; cyan is always "the comparison base". Do not add a third data color.
- Backgrounds: alternate `grid` (lineColor `rgba(61,220,255,0.08)`, size 96, glow `#FFC85733`) and `dots` (dotColor `rgba(255,255,255,0.10)`), `spotlight` (light `#3DDCFF33`) behind the `ring`, final `gradient [#0B1220, #1B2A52]`.
- Layers by engine name: `counter` (the hero, 190-250 px, Anton, `prefix` "R$ "), `bars` (width 860, `max` set so the biggest bar fills), `ring` (size 520-560, `value` 0-100), `badge` for the source (size 28, color `#1C2740`, text `#9FB0D0`, y 1385, from `at: 0.4`), `text` for headings (62-72 px, weight 800), `list`, `cta`.
- Placement: heading y 330-400; hero graphic y 620-760; source badge y 1385 (inside the lower-third band 1250-1420, below the captions at y 1190); captions y 1190.
- Numbers: counters count for 1.4-1.8 s (`countDur`), so the number is complete before the voice finishes the sentence. The spoken number must equal the final on-screen value (state "dois mil e quinhentos" for 2.568: round when speaking, show the exact on screen, never the reverse).
- Transitions: `cut` first, then `zoom-punch`, `slide-left`, `whip-up`, `slide-up`, `flash` (max 3 types). Effect `flash` amber 0.12 s on the multiplier reveal. Overlays: `progress` amber top, `grain` 0.04, `vignette` 0.3.

## Captions

- Preset `keyword-pop`, `size 72`, `y 1190`, `maxWords 3`, upper on (Montserrat 900). `keywords`: the numbers spoken as words and the unit ("reais", "seis", "duas", "três", "mil") plus the CTA verb; one emphasized word per chunk.
- Do not hide captions during counters: the counter shows the exact digits, the caption carries the spoken line. Hide only if a `text` layer repeats the same sentence.
- The source badge sits below the captions, never between the counter and the captions.

## Sound

- Music: `tech`, steady low pulse (90-105 BPM), 14 dB under voice with ducking. No big drop; this format is "calm shock".
- SFX: `impact` at 0.0 (hook number lands), `click` ticks while a `counter` counts (one tick per ~0.2 s, low volume 0.3, or a single `riser` of the counter duration), `pop` when each `bars` row lands, `ding` when the `ring` closes, `whoosh` on 2 transitions, `riser` into the context multiplier then `boom`/`impact` on the big number, `ding` on the CTA.
- Voice: neutral, newsroom-clear, 2.4-2.7 words/s; pause 0.5 s before every number and after it. Spell numbers for TTS ("dois mil quinhentos e sessenta e oito reais").

## Script recipe

- Hook formulas: 16 (shock stat), 2 (specific number + result), 5 (direct question), 14 (before/after). Format "<number> + <unit> + <what it is>" in 8-10 words.
- Beat rules: hook number, proof (breakdown), second proof (share), multiplier (context), action. Every number appears twice: once spoken, once on screen, in different scenes only if the meaning changes.
- Words: 36-40 for 15 s, 65-75 for 30 s, 105-130 for 60 s.
- Source: name it in the badge text ("Fonte: <Órgão>, <ano>") and in the caption if time allows; for a derived number (a multiplication) say "faz a conta".
- CTA: a question the viewer answers in comments, not a generic "segue".

**Example PT-BR (65 words, 26 s)**

| Time | VO | On screen |
|---|---|---|
| 0.0-3.4 | "Dois mil e quinhentos reais por ano, jogados fora." | Title + counter R$ 2.568 + source |
| 3.4-8.0 | "Em média, são seis assinaturas pagas e só duas usadas no mês." | Bars 6 vs 2 |
| 8.0-12.6 | "Dois em cada três esquecem de cancelar depois do teste grátis." | Ring 67% + source |
| 12.6-17.2 | "Faz a conta: em cinco anos, isso vira doze mil reais." | Counter R$ 12.840 |
| 17.2-22.4 | "Então liste tudo, corte o que está parado e revise todo mês." | 3 check rows |
| 22.4-26.4 | "Qual você cancela hoje? Comenta e salva pra revisar as suas." | Question + CTA |

**Example English (about 70 words, 27 s; illustrative numbers, USD)**

| Time | VO | On screen |
|---|---|---|
| 0.0-3.4 | "Four hundred and eighty dollars a year, thrown away." | Title "You pay and never use it" + counter $480 + source |
| 3.4-8.2 | "On average, people pay for six subscriptions and use only two." | Bars 6 vs 2 |
| 8.2-13.0 | "Two out of three forget to cancel after the free trial." | Ring 67% |
| 13.0-17.6 | "Do the math: over five years, that's twenty-four hundred dollars." | Counter $2,400 |
| 17.6-23.0 | "So list them all, cut anything untouched for thirty days, and review monthly." | 3 check rows |
| 23.0-27.0 | "Which one are you canceling today? Comment it and save this to check yours." | Question + CTA |

## Timeline skeleton

```json
{
  "theme": {"bg": "#0B1220", "accent": "#FFC857", "accent2": "#3DDCFF", "muted": "#9FB0D0", "font": "Inter", "fontDisplay": "Anton", "captionFont": "Montserrat"},
  "scenes": [
    {"id": "hook", "duration": 3.4, "background": {"type": "grid", "glow": "#FFC85733"},
     "layers": [{"type": "title", "text": "<what it is>", "highlight": ["<word>"], "size": 110, "y": 400},
                {"type": "counter", "prefix": "R$ ", "to": 2568, "countDur": 1.6, "size": 210, "label": "por ano", "y": 760},
                {"type": "badge", "text": "Fonte: <source>, <year>", "color": "#1C2740", "textColor": "#9FB0D0", "size": 28, "y": 1385, "at": 0.4}]},
    {"id": "bars", "duration": 4.6, "transitionIn": "zoom-punch", "background": {"type": "dots"},
     "layers": [{"type": "text", "text": "<heading>", "size": 62, "y": 340, "weight": 800},
                {"type": "bars", "items": [{"label": "A", "value": 6, "color": "#3DDCFF"}, {"label": "B", "value": 2, "color": "#FFC857"}], "max": 6, "y": 700}]},
    {"id": "ring", "duration": 4.6, "layers": [{"type": "ring", "value": 67, "label": "<who>", "size": 560, "y": 620}]},
    {"id": "context", "duration": 4.6, "layers": [{"type": "counter", "prefix": "R$ ", "to": 12840, "size": 190, "label": "em cinco anos", "y": 700}]},
    {"id": "means", "duration": 5.2, "layers": [{"type": "list", "style": "check", "size": 50, "y": 660, "items": ["...", "...", "..."]}]},
    {"id": "cta", "duration": 4, "layers": [{"type": "cta", "text": "Comenta aqui", "icon": "chat", "y": 830}]}
  ],
  "captions": {"preset": "keyword-pop", "y": 1190, "size": 72, "keywords": ["reais", "seis", "três", "mil"]}
}
```

## Do / Don't

- Do start with the number, already counting at frame 0.
- Do show the source as a small badge on the stat scenes; say "faz a conta" for derived numbers.
- Do change what the number means in each scene (yearly, per person, in 5 years); the multiplier scene is the emotional peak.
- Do keep amber for the hero number and cyan for its comparison, in every scene.
- Do round when speaking, be exact on screen.
- Don't use more than 2 data scenes with 3+ bars; the screen is 1080 px wide and labels are 46 px.
- Don't show a chart with no unit or label; every graphic says what it counts.
- Don't mix currencies or years in one video; one unit system.
- Don't invent or round a number to make it dramatic; a fake stat in the example format is for demo only.
- Don't leave the source off a number a viewer could dispute.

## Agent checklist

1. The first frame shows the number (counter started) and a 7-word-or-fewer headline.
2. The spoken number matches the on-screen final value (rounding rule respected).
3. A source badge (or spoken source) exists on the first stat scene and the ring scene.
4. Every `counter` finishes before its scene's last second; `countDur` <= 1.8 s.
5. `bars` labels fit (under 16 characters) and values are consistent with `max`.
6. `ring` label is 3 words or fewer; the percentage is real, not decorative.
7. Hero number fits inside x 80-940 (check "R$ 12.840" at 190 px: about 870 px wide; reduce size if the number has more digits).
8. The context scene multiplies or compares; it does not repeat the hook.
9. Exactly one CTA, a question, in the last 4 s; captions keep y 1190.
10. Stills with `--at` near each scene end show counters and rings finished.

## Engine gaps

- `bars`: value labels use 0 decimals and `unit` is a suffix only (no prefix like "R$" and no decimals); no per-bar subtitle; bars are horizontal only; no highlight of the winning bar.
- `counter`: prefix and suffix have the same size as the number (cannot make "R$" or "%" smaller); no compact format (12 mil / 1,2 M); one easing.
- `ring`: label is capped at about 70% of the ring width; percent sign is hard-coded; value is 0-100 only; thickness fixed.
- No trend/line chart or sparkline layer (needed for "growth over time"); no column chart, no delta arrow ("+34%") layer, no map.
- No `source` layer with a "Fonte:" style; the `badge` is uppercase with letter spacing, so long sources get wide (keep under 36 characters).
- Layers cannot be sequenced inside a scene as "replace" (an old graphic stays until `dur` ends); use separate scenes.
