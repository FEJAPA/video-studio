# Conventions for format entries

A **format** is a reusable recipe for one kind of short vertical video (1080x1920, 30 fps). Each lives in
`formats/<slug>/` and holds:

| File | Purpose |
|---|---|
| `GUIDE.md` | What the director reads before planning a video in this format. |
| `example/timeline.json` | A complete, renderable example timeline (no external media; captions as inline `words`). |
| `preview.png` | Contact sheet of the example, produced by `python scripts/qa.py stills formats/<slug>/example` and copied from `example/qa/sheet.png`. |

The engine contract is `engine/src/types.ts` (every layer, background, transition, caption preset and effect).
Do not invent fields the engine does not read. If a format needs something the engine lacks, write it under
*Engine gaps* in the GUIDE instead of faking it.

## GUIDE.md template

```markdown
---
name: Human name
slug: kebab-case, same as folder
input: footage | none | both          # needs the user's clips, works from text only, or either
durations: [15, 30, 60]               # sweet spots in seconds
keywords: [5-10 search words, PT and EN]
best_for: [topics/goals where it shines]
avoid_for: [where it is a poor fit]
caption_preset: karaoke-pop | keyword-pop | boxed-word | bounce | minimal | typewriter | neon
music_mood: hype | tech | chill | dramatic | upbeat | mystery | none
pairs_with: [other format slugs]
---

# <Name>

> One paragraph: what the viewer experiences and the single idea that makes it retain.

## When to use
Concrete situations, and what to pick instead when it does not fit.

## Structure
Beat table per duration (15 s / 30 s / 60 s): beat | time window | purpose | on screen | voice/caption.
The hook beat always says what happens in the first 1 s and by 3 s.

## Visual recipe
Backgrounds, layer types (by engine name), transitions and their frequency, theme (palette hex, fonts from
engine/src/fonts.ts), layout positions in px inside the universal safe box x 80-940, y 250-1440.

## Captions
Preset, y position, maxWords, keywords strategy, when to hide captions (e.g. while a title says the same).

## Sound
Music mood and volume/duck, SFX cues by beat (names from scripts/sfx.py: whoosh, swoosh-up, pop, click,
riser, impact, boom, ding, glitch, typing, swipe, notify), voice style (speed, energy).

## Script recipe
Hook formulas that fit this format, beat-by-beat writing rules, word budget per duration
(see references/scriptwriting.md), one ~30 s example script in PT-BR and one in English.

## Timeline skeleton
A short JSON snippet of the scene pattern the director copies and fills.

## Do / Don't
Concrete, checkable bullets.

## Agent checklist
6-10 imperative checks the director runs on the stills/video before delivering.

## Engine gaps
Anything this format would benefit from that the engine cannot do yet (or "none").
```

## Example timeline rules

- Renders with no external files: backgrounds from `solid/gradient/mesh/grid/dots/spotlight`, no `src`.
- Include `captions.words` (inline, realistic timings ~2.6 words/s) so the preview shows captions.
- 12-30 s long; all text in the universal safe box; no overlaps between captions (y 1000-1300) and layers.
- Run `python scripts/qa.py validate <dir>` (no problems) and `python scripts/qa.py stills <dir>`, open
  `qa/sheet.png`, fix clipped/overlapping/unreadable text, then copy the sheet to `preview.png`.
- Original content only: no real logos, brand names as products, celebrity likeness or copyrighted text.
