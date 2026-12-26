# Human look

Read this before writing the script and again before the timeline. Where a format GUIDE or the repertoire asks for more
effects than this page allows, this page wins: a GUIDE gives the structure of a video, not its skin.

## What gives a video away

| Tell | Evidence | Fix |
|---|---|---|
| Same template, new words | Strong: YouTube limits monetisation of mass-produced, templated videos; press and viewers complain about it most | Change structure, palette, font and opening from the last video. `qa.py validate` compares with recent jobs |
| Pictures unrelated to what is said | Several viewer comments | Show the thing being talked about: a screenshot, a photo, a recording, a drawing made for that line |
| Flat or overdramatic voice, wrong pronunciation | Several viewer comments | `tts.py` in one go, several takes, `say.json` for names it gets wrong |
| Epic music on a loop | Several viewer comments | Music low or absent; stop it before the main line |
| Script that fits any topic | Weaker, mostly writers' advice | The script test below |
| Busy captions and pop on every element | Editorial judgement, no study found | Calm captions, entrances only where something is revealed |
| A small card or a line of text on a flat ground for the whole video | A delivered video was rejected for it, with every check passing | Set it in a place where the topic happens (`drawn-scenes.md`, section 1) |
| Titles that keep sliding or growing after they land, floating and pulsing loops, the same entrance every time | Editorial judgement | Land it and leave it still; move the camera or the next thing |

## Script test

Fix the script until every answer is yes.

1. Is there a detail only this person or this topic has (a name, a price, a place, what went wrong)? If the brief has
   none, look it up or ask the user one question. Never invent an experience, number or customer for them.
2. Would someone say it to a friend, in these words? Read it aloud. Keep "pra", "tá", "aí" where they fall naturally.
3. Do the sentences differ in length? A run of three short punchlines is the most common giveaway; let one sentence run.
4. Is only the first line a hook? The others just tell the story.
5. Is it free of: "não é X, é Y", "e o melhor?", "a verdade é que", "o segredo", lists of three adjectives, a question
   answered by the next line, a moral at the end? Same in English: "it's not X, it's Y", "here's the thing", "the best part?".
6. Does it end when the point is made? A call to action is optional.

## Picture

- At least half of the scenes show something specific to the topic. In this order: the user's footage or photos, a real
  screenshot (`node shot.mjs <url> <job>/media/x.png`), a picture drawn for that line (write a small HTML file and shoot
  it with the same script; `--video 6` records an animated one that defines `window.seek(t)`), a chart of real data. Ask for material once, in the first message, if the topic is the user's own.
- Text on a gradient is the last resort, never two scenes in a row. No emoji as illustration.
- One idea of look per video, taken from the subject (a receipt, a notebook page, a terminal), with one accent colour.
- Animated pages: timings, cuts with a reason and helpers are in `drawn-scenes.md`.
- Let things hold still. A picture worth reading gets 3-5 s with a slow push-in instead of three pops.

## Cuts

- `cut` is the default. At most 2 other transitions per video, of one type, at real turning points.
- Cut on sentence starts (`voice.beats.json`), and vary scene length: some 1.5 s, some 5 s.
- Set `anim` on every layer: with no value the engine pops it in. Use `none`, `fade` or `slide-up`; keep `pop`, `slam`
  and `stamp` for one moment.

## Sound

- Up to 4 sound effects in 30 s, each tied to something visible. No whoosh on cuts, no sound on captions.
- Music is optional. If used: volume 0.2-0.35, and silent for about half a second before the main line.

## Captions

- Sentence case, 3-5 words, one colour, emphasis on 2-4 words in the whole video. `minimal` is the safe preset
  (dark box on busy pictures; on a light background set a dark `color` and the box goes away);
  keep the louder ones for loud topics.
