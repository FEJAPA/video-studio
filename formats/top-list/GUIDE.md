---
name: Top List
slug: top-list
input: none
durations: [15, 30, 45]
keywords: [top 3, top 5, ranking, contagem regressiva, countdown, lista, N coisas, things you didn't know, numbered list]
best_for: [curiosidades, dicas rápidas, erros comuns, ranking de hábitos, produtos ou ferramentas em lista, conteúdo educativo sem filmagem]
avoid_for: [passo a passo com demonstração (use tutorial com footage), histórias com arco emocional, temas com um único argumento]
caption_preset: karaoke-pop
music_mood: hype
pairs_with: [fact-bomb, myth-vs-fact, quiz-challenge]
---

# Top List

> The viewer is told up front "N things", then watches a countdown where every item gets its own beat: a giant
> number slams in, a card explains the item in one line, a whoosh cuts to the next. The best item is held for
> last, so the open loop ("the worst one comes last") keeps people until the final second.

## When to use
- Any topic that splits naturally into 3-5 parallel items of similar weight (habits, mistakes, tools, facts).
- No footage available: voice-over plus motion graphics carry everything. Footage is optional: put it as a
  `video` background with `dim` 0.45 behind the item scene, never as the foreground card.
- If the items are not parallel (step 1 depends on step 0), use a tutorial format. If one item is far stronger
  than the rest, use `fact-bomb`. If the points are misconceptions, use `myth-vs-fact`.
- N: 3 for 15-30 s, 5 for 45 s. Never more than 5 (each item needs 4-5 s to land).

## Structure
Countdown order: weakest item first, best/worst item last. Each item beat is about 4.5 s; the last item gets +1 s.

**15 s (N = 3, 1 line per item)**

| Beat | Time | Purpose | On screen | Voice / caption |
|---|---|---|---|---|
| Hook | 0.0-2.2 | Promise N and tease the last. Frame 0 already has the title and badge; by 1.0 s the topic is spoken; by 2.2 s the tease is out | `badge` "Top 3" y 330, `title` y 640 | "Três erros no seu sono. O último é o pior." Captions hidden (title says the same) |
| Item 3 | 2.2-5.4 | Item + one reason | `counter` #3, `card` | 1 sentence, 8-10 words |
| Item 2 | 5.4-8.6 | Same pattern | same, `whip-left` | same |
| Item 1 | 8.6-13.0 | Biggest, flash + shake | `counter` #1 in accent2, `card`, `flash` | 1 sentence + the "why" |
| CTA | 13.0-15.0 | Comment the number | `cta` | "Qual você faz?" |

**30 s (N = 3, 2 lines per item; this is the reference timeline in `example/`)**

| Beat | Time | Purpose | On screen | Voice / caption |
|---|---|---|---|---|
| Hook | 0.0-2.8 | Promise + tease. Title visible at frame 0 | `badge` y 330, `title` 124 px y 640, `emoji` y 920 | 6-8 words, formula 13 or 2 |
| Item 3 | 2.8-7.4 | Warm-up item, micro-payoff by 30% | `counter` y 440, `card` at 0.45 s y 790 | "Três: X. [reason]." |
| Item 2 | 7.4-12.0 | Slightly stronger | grid or mesh background, `whip-left` | same pattern |
| Item 1 | 12.0-17.6 | Main payoff, closes the loop | `counter` 300 px accent2 + label, `card` with accent2 `fill`/`border`, `flash` transition, `shake` effect | "O pior: X. [reason]." |
| Recap | 17.6-21.0 | Ranking stays on screen for screenshot and save | `list` style number counting down (`start 3`, `step -1`) | 1 short line |
| CTA + loop | 21.0-23.4 | One CTA, last words lead back to the hook | `cta` | "Qual você faz? Comenta o número." |

**45-60 s (N = 5)**: hook 0-3; items 5 to 2 at 6 s each (3-33); re-hook at 33 s inside item 2 ("Agora o top 1, e ele surpreende")
with a `zoom-punch` and a `riser`; item 1 at 36-48; recap + CTA 48-55; loop 55-58. Add a visual reset every 10-12 s.

## Visual recipe
- Theme: `bg #0B0B10`, `accent #FFE14D` (numbers 2..N), `accent2 #FF4D8D` (the #1 item), `fontDisplay Anton`,
  `font Inter`, `captionFont Montserrat`, `grade none`.
- Backgrounds rotate per item to create a pattern interrupt: `gradient` (#0B0B10 to #1F1250, angle 160) ->
  `grid` (lineColor #241A44, size 90, glow #6D4AFF; never a yellow glow, it washes out the card text) ->
  `mesh` (#3A0F2E, #0B0B10, #5A1040) for item 1. Hook: `mesh` (#1B1040, #0B0B10, #3A1060). Recap: `dots`.
- Number: `counter` with `prefix "#"`, `from n+1`, `to n`, `countDur 0.4` (it ticks down into place), `size 240` (300 for #1),
  y 440 (470 for #1). The #1 gets `label` "O PIOR DE TODOS" / "THE WORST ONE".
- Card: `card` w 800 (x 140-940), `emoji` (one per item), title <= 22 characters (fits on 1-2 lines at 60 px), body <= 40 chars,
  `at 0.45`, `anim slide-up`, y 790 (850 for #1). Card must end above y 1000 so captions (top ~1096) stay clear.
- #1 card: same card plus `fill "rgba(255,77,141,0.18)"` and `border "#FF4D8D"` (accent2 wash and outline), so the winner is
  marked by its own card, not only by the bigger number. `state "correct"` (green) also works when "#1" means "the best".
- Recap: `list` `style number`, `start N`, `step -1` (it numbers N, N-1 ... 1 like the countdown), items in countdown order
  (#1 last, so it lands last), `size 72`, `width 760`, `x 560`, `y 720`, `stagger 0.4`.
- Item progress (optional, N = 5): a `steps` layer (`total` N, `current` = position in the countdown, `label` "2 de 5") at y 300
  above the counter; move the counter to y 470.
- Transitions: hook `cut`; items 3 and 2 `whip-left`; item 1 `flash`; recap `zoom-punch`; CTA `whip-up`. Item scenes never repeat the same transition twice in a row except the whips.
- Overlays: `progress true` (yellow bar doubles as "how many left"), `grain 0.05`, `vignette 0.3`.
- Effects: `flash` + `shake` (intensity 12, 0.4 s) + `zoom` 1.08 at the start of the last item; `rgb-split` at 0.2 s on the hook.
- Safe box: everything in x 80-940, y 250-1440; layers sit in y 300-1000, captions own y 1000-1300.

## Captions
- Preset `karaoke-pop`, `y 1180`, `maxWords 3`, default size 84.
- `keywords`: the topic noun and the verdict word ("sono", "pior"); at most 1 emphasized word per chunk.
- `hideDuring`: the hook (title duplicates the voice) and the CTA scene (the `cta` layer duplicates it).
- Keep the card text and the spoken line different in wording: the card holds the label, the voice holds the reason.

## Sound
- Music `hype`, volume 0.18 under voice with `duck` 0.5; cut the music tail on the last frame (loop).
- SFX: `whoosh` at every item cut; `pop` when the card lands (item start + 0.45 s); `ding` when the counter settles;
  `riser` 0.8 s before the #1 item; `impact` + `boom` on the #1 number; `click` for each recap row.
- Voice: energetic, 2.8-3.0 words/s PT, 2.8 EN; 0.25 s pause between items, 0.6 s before the #1.

## Script recipe
- Hooks that fit: 13 (list promise with a twist), 2 (specific number), 4 (mistake callout), 16 (shock stat).
- Rule per item: label (3-5 words, noun phrase) + reason (6-10 words). Same grammatical pattern in every item
  ("Três: ...", "Dois: ...", "O pior: ...").
- Order by surprise, not by importance: the item most people did not know goes last.
- Open the loop in the hook ("o último é o pior"), pay it in the last item, never earlier.
- Word budget: 15 s = 32-36 PT words; 30 s = 62-72 PT words; 60 s = 135-150. The example uses 56 words in 23.4 s (2.4 wps average).
- Do not invent numbers. A claim without a source stays qualitative ("fica horas no corpo").

**PT-BR, 30 s (about 68 words)**
> Três hábitos que roubam seu sono. O pior vem por último.
> Três: café depois das quatro da tarde. A cafeína fica horas no corpo e atrasa o sono.
> Dois: dormir com a TV ligada. A luz engana o relógio do corpo e o sono fica leve.
> O pior: celular na cama. A tela e os avisos mantêm o cérebro em alerta até tarde.
> Esse é o ranking completo. Qual você faz? Comenta o número.

**English, 30 s (about 70 words)**
> Three habits that wreck your sleep. The worst one comes last.
> Number three: coffee after four in the afternoon. Caffeine stays in your body for hours.
> Number two: sleeping with the TV on. The light confuses your body clock and your sleep gets shallow.
> The worst: your phone in bed. The screen and the alerts keep your brain on guard.
> That's the full ranking. Which one do you do? Comment the number.

## Timeline skeleton
```json
{"id": "item-3", "duration": 4.6, "transitionIn": "whip-left",
 "background": {"type": "gradient", "colors": ["#0B0B10", "#1F1250"], "angle": 160},
 "layers": [
  {"type": "counter", "prefix": "#", "from": 4, "to": 3, "countDur": 0.4, "size": 240, "y": 440},
  {"type": "card", "emoji": "☕", "title": "Café depois das 16h", "body": "A cafeína fica horas no corpo",
   "w": 800, "y": 790, "at": 0.45, "anim": "slide-up"}]}
```
Last item: same, `transitionIn "flash"`, counter `size 300`, `color "#FF4D8D"`, `label`, y 470/850, duration +1 s, and the card gets
`"fill": "rgba(255,77,141,0.18)", "border": "#FF4D8D"`.
Recap: `{"type": "list", "style": "number", "start": 3, "step": -1, "items": ["Café à tarde", "TV ligada", "Celular na cama"], "size": 72, "width": 760, "x": 560, "y": 720, "stagger": 0.4}`.

## Do / Don't
- Do show the number in the first 0.6 s of every item scene; the viewer always knows where they are.
- Do keep one card per item and 8 words of body at most.
- Do keep the #1 visually bigger (300 px, accent2, label, accent2 card fill/border, flash) than the others.
- Do end on a recap that counts down like the video (N ... 1, #1 last) so the frame is screenshot-worthy.
- Don't show more than one number layer at a time or stack two cards.
- Don't put a long sentence in `card.body`; if it needs 2 sentences, split the item or cut it.
- Don't reuse the same background in consecutive item scenes.
- Don't reveal the #1 in the hook. Tease it ("o pior vem por último") only.
- Don't use red/green as the only difference between items (rank is shown by the number).

## Agent checklist
1. Frame 0 shows the title and the badge, no fade-in; the N is in the first 3 words.
2. Every item scene is 4-5.6 s and shows its number within 0.6 s.
3. The #1 item is the longest, largest and last; its card has the accent2 `fill`/`border`; a `flash`/`shake`/`impact` marks it.
4. Cards end above y 1000 and stay inside x 80-940 (w <= 800 at x 540); body text is not touching the card edge.
5. No caption collides with any layer (stills at 60% of each scene).
6. Captions are hidden where a title or `cta` says the same thing; one emphasized word per chunk.
7. Backgrounds change between items; visual change at least every 2.5 s (card at 0.45 s counts).
8. Only one CTA, in the last 3 s, as a question that invites a number.
9. Voice word count matches the budget; check with the real TTS duration and lengthen scenes, not the speed.
10. The last words lead back into the hook (loop) and the audio tail is cut.
11. The recap `list` uses `start N`, `step -1` and shows N ... 1 with #1 on the last row.

## Engine gaps
- `counter` always shows a number; a `#`-prefixed rank needs the `prefix` trick and cannot be animated as a "slot" (no vertical roll).
- `list` has no per-row emphasis: the #1 row of the recap looks like the others (only its position marks it).
