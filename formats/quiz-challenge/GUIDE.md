---
name: Quiz Challenge
slug: quiz-challenge
input: none
durations: [15, 20, 30]
keywords: [quiz, desafio, adivinha, você acerta, pergunta, trivia, challenge, guess, teste, comente sua resposta]
best_for: [gerar comentários, engajamento e alcance, curiosidades em formato de pergunta, desafios de lógica ou cultura geral, séries diárias, conteúdo de comunidade]
avoid_for: [ensinar passo a passo, assuntos sensíveis, perguntas sem resposta objetiva, perguntas que o viewer resolve em 1 s (sem tensão) ou que precisam de lápis e papel]
caption_preset: bounce
music_mood: upbeat
pairs_with: [fact-bomb, myth-vs-fact, top-list]
---

# Quiz Challenge

> A question, a 5-second countdown that forces a decision, a reveal with a flash and a hit, and one ask: comment
> your answer. The viewer is invested the moment they pick an option in their head, and the reveal is the
> payoff. The comment button is the CTA, and wrong answers are what get commented.

## When to use
- You have a question with one objectively right answer and 3-4 plausible options, at least one a tempting wrong answer ("esquilo-voador" for "mamífero que voa").
- Goal is comments, shares and replays. Format works best as a daily series (same layout, new question).
- Difficulty target: most people get it wrong or doubt it (tension). Obvious answers get no comments.
- Not for teaching or for questions needing explanation longer than one line in the reveal. For explanations use `fact-bomb` or `myth-vs-fact`.
- Input `none`. Footage is not needed; for a photo question, an `image` layer can replace the title (add one at y 600).

## Structure
Reveal at 55-70% of the runtime, CTA after the reveal. The countdown is the retention engine: nobody scrolls during 5 s of ticking.

**15 s**

| Beat | Time | Purpose | On screen | Voice / caption |
|---|---|---|---|---|
| Hook | 0.0-1.6 | Challenge. Frame 0: title already visible | `title` 116 px y 620, `emoji` | "Aposto que você erra." |
| Question | 1.6-4.0 | State it once | `badge` "Quiz", `title` y 700 | one sentence, <= 9 words |
| Options + timer | 4.0-9.0 | Decide | `timer` 3-4 s (ring), 3 `card`s with `chip` A-C | "A, B ou C?" then silence + `click` ticks |
| Flip | 9.0-10.0 | Answer in place | same cards with `state` correct/wrong/dim, `flash` effect | "É o morcego!" |
| Reveal | 10.0-12.5 | 1 line why | `icon check`, `card` `state correct` | "Esquilo-voador só plana." |
| CTA | 12.5-15.0 | Comment | `cta` | "Acertou? Comenta." |

**30 s (reference in `example/` is 18.4 s; add a second question for 30 s, with a 1 s "Pergunta 2" `badge` between)**

| Beat | Time | Purpose | On screen | Voice / caption |
|---|---|---|---|---|
| Hook | 0.0-2.2 | Bet/challenge; first change at 0.4 s (emoji) | `title` y 620, `emoji` y 920 | "Aposto que você erra essa." Captions hidden |
| Question | 2.2-5.4 | The question, once, slowly | `badge` y 340, `title` 104 px y 700, `spotlight` background | "Qual é o único mamífero que voa de verdade?" Captions hidden (title is the voice) |
| Options + timer | 5.4-10.8 | Think time | `timer` `seconds 5`, `at 0.4`, `dur 5.0` y 400 (ring turns red in the last seconds); 4 `card`s with `chip` A-D | "A, B, C ou D?" at 0.3 s; then `click` ticks only |
| Flip | 10.8-11.6 | Payoff in place | the 4 cards return at scene 5.4 s with `state` (B `correct`, trap A `wrong`, C/D `dim`), `badge` "Resposta: B" where the timer was; `flash` + `shake` + `zoom` on the right card | "É o morcego!" Captions hidden (the cards say it) |
| Reveal | 11.6-15.2 | Why | `zoom-punch`, `icon check` (`anim draw`), `card` `chip B` `state correct` with the reason in `body` | "Esquilo-voador só plana." Captions on |
| CTA + loop | 15.2-18.4 | One ask | `cta` | "Acertou? Comenta sua resposta." Captions hidden |

**45-60 s (3 questions)**: hook 0-2.5, three question blocks of 12 s each (question 2.5 s, timer 5 s, flip 1 s, reveal 2.5 s, 1 s `whip-up`),
score card 3 s ("Quantos você acertou?"), CTA 3 s. Raise difficulty each block; a `riser` before the last reveal.

## Visual recipe
- Theme: `bg #120B2E`, `accent #FFE14D`, `accent2 #8B5CF6`, `fontDisplay Anton`, `font Inter`, `captionFont Montserrat`. Correct-answer semantics: green `#2BD47D` plus an `icon check`, never colour alone.
- Hook: `gradient` #120B2E to #3B1D8F angle 160. Question: `spotlight` (color #120B2E, light #5B34D6) so the question has a lit centre. Options: `gradient` #120B2E to #2A1670 angle 180 (quiet; the cards are the content; the flip happens on it). Reveal: `gradient` #06210F to #0B3D1E angle 160 (the whole scene turns green). CTA: gradient as hook.
- Question `title`: `size 104`, `highlight` the key word ("voa"), y 700, `maxWidth 900`; a 40-character question wraps to 3 lines (fits). Max about 60 characters.
- Timer: `timer` `seconds 5`, `size 230`, y 400, `at 0.4`, `dur 5.0` (the layer disappears right as the count would show 0). The ring (default on; the layer is about 265 px wide at size 230), pulse and red last seconds are built in; `ring: false` gives a bare number. Do not use a timer longer than 5 s (it drags) or shorter than 3 s (not enough to decide).
- Options: 3-4 `card`s, `w 800` (x 140-940), `chip` "A"-"D" (the letter slot, accent yellow), title = the option only, no emoji, y = 680 + i x 195 (cards are about 176 px tall, so 4 span about y 590-1355), `at 0.2 + i x 0.2`, `dur 5.4 - at`, `exit none`, `anim slide-right`. Titles <= 20 characters (60 px, one line). More than 4 options do not fit.
- Flip (same scene, at 5.4 s): repeat the 4 cards at the same x/y/w with `at 5.4`, `anim none` and a `state`: right answer `correct` (green border and chip), the trap `wrong` (red), the rest `dim`. With `exit none` on the neutral cards the swap is a clean in-place recolour. A `badge` "Resposta: B" (#2BD47D, text #05210F, size 44) pops at y 400 where the timer was.
- Reveal: `icon check` 190 px y 480 `anim draw`; `card` `chip "B"`, `state correct`, w 800 y 790 `at 0.3` holding the answer as title and a <= 26 character reason in `body` (no emoji: chip + emoji + body overflow 800 px).
- Transitions: hook `cut`; question `zoom-punch`; options `whip-left`; reveal `zoom-punch` (the flip already carried the flash); CTA `whip-up`.
- Effects: at the flip, `flash` (0.25 s, #FFFFFF) + `shake` (0.35 s, intensity 14) + `zoom` 1.06 with `x 540`, `y` = the right card's y (the punch-in lands on the answer); `rgb-split` on the hook.
- Overlays: `progress {color #FFE14D, position top}`, `grain 0.04`, `vignette 0.3`.
- Safe box: layers x 80-940, y 270-1360 in the options scene (captions are hidden there); elsewhere layers end above y 1000.

## Captions
- Preset `bounce`, `y 1180`, `maxWords 3`, `keywords` the question's key word and the answer.
- `hideDuring` = hook, question, options (including the flip) and CTA scenes (their titles/cards/cta already carry the words). Captions appear mainly in the reveal. In the example: `[[0, 11.6], [15.2, 18.4]]`.
- Options scene: the 4 cards occupy the caption band, so captions must be hidden; the cards and the "Resposta" badge carry the content for muted viewers.

## Sound
- Music `upbeat`, volume 0.14 in the question, ducked to 0.06 during the timer; the music stops or cuts to a drum loop during the countdown if you can.
- SFX: `pop` per card; `click` once per second under the timer (5 times, at the options scene start + 0.4 s + n); `riser` 1 s before the flip; `impact` + `ding` on the flip; `notify` on the CTA.
- Voice: playful challenger on the hook, flat and clear on the question, silent through the countdown, excited on the reveal.

## Script recipe
- Hooks that fit: 17 (bet), 5 (direct question), 16 (shock stat, only with a real stat), 7 (time-box).
- Question: <= 9 words, one answerable fact, ends with the thing to find ("voa de verdade").
- Options: one right, one common wrong answer (a "trap"), one plausible, one silly; letters A-D in the same order every episode; keep the answer rotating (never always B).
- Reveal: answer in 2-3 words + one line why (<= 7 words).
- CTA: "Acertou? Comenta sua resposta." One ask, no "like and follow".
- Word budget: 18 s example = about 36 spoken words; 30 s with two questions = 65-75 words (the voice is silent during each timer).

**PT-BR, about 18 s (36 words)**
> Aposto que você erra essa. Qual é o único mamífero que voa de verdade? A, B, C ou D? [5 s de contagem]
> É o morcego! Esquilo-voador só plana. Acertou? Comenta sua resposta.

**English, about 18 s (34 words)**
> I bet you get this wrong. Which is the only mammal that truly flies? A, B, C or D? [5 s countdown]
> It's the bat! Flying squirrels only glide. Did you get it? Comment your answer.

## Timeline skeleton
```json
{"id": "opcoes", "duration": 6.2, "transitionIn": "whip-left",
 "background": {"type": "gradient", "colors": ["#120B2E", "#2A1670"], "angle": 180},
 "layers": [
  {"type": "timer", "seconds": 5, "size": 230, "y": 400, "at": 0.4, "dur": 5.0},
  {"type": "card", "chip": "A", "title": "Esquilo-voador", "w": 800, "y": 680, "at": 0.2, "dur": 5.2, "anim": "slide-right", "exit": "none"},
  {"type": "card", "chip": "B", "title": "Morcego", "w": 800, "y": 875, "at": 0.4, "dur": 5.0, "anim": "slide-right", "exit": "none"},
  {"type": "card", "chip": "C", "title": "Colugo", "w": 800, "y": 1070, "at": 0.6, "dur": 4.8, "anim": "slide-right", "exit": "none"},
  {"type": "card", "chip": "D", "title": "Gambá", "w": 800, "y": 1265, "at": 0.8, "dur": 4.6, "anim": "slide-right", "exit": "none"},
  {"type": "badge", "text": "Resposta: B", "color": "#2BD47D", "textColor": "#05210F", "size": 44, "y": 400, "at": 5.4, "anim": "pop"},
  {"type": "card", "chip": "A", "title": "Esquilo-voador", "state": "wrong", "w": 800, "y": 680, "at": 5.4, "anim": "none"},
  {"type": "card", "chip": "B", "title": "Morcego", "state": "correct", "w": 800, "y": 875, "at": 5.4, "anim": "none"},
  {"type": "card", "chip": "C", "title": "Colugo", "state": "dim", "w": 800, "y": 1070, "at": 5.4, "anim": "none"},
  {"type": "card", "chip": "D", "title": "Gambá", "state": "dim", "w": 800, "y": 1265, "at": 5.4, "anim": "none"}]}
```
Reveal card: `{"type": "card", "chip": "B", "title": "Morcego", "body": "Esquilo-voador só plana", "state": "correct", "w": 800, "y": 790, "at": 0.3}`.
Effects at the flip: `{"type": "zoom", "at": 10.9, "dur": 0.6, "scale": 1.06, "x": 540, "y": 875}` plus `flash` and `shake`.
Captions: `"hideDuring": [[0, 11.6], [15.2, 18.4]]` (`[start, end]` pairs in absolute seconds).

## Do / Don't
- Do give the viewer all 5 s of countdown with nothing else changing; the ticking is the tension.
- Do show the question text for at least 2.5 s before the options appear.
- Do make the flip the loudest, brightest moment (flash, shake, zoom on the right card, impact), then turn the reveal scene green.
- Do ask exactly one thing in the CTA: the comment.
- Do rotate the correct letter across a series and keep a trap option.
- Don't ask a question where two options can be argued correct.
- Don't reveal the answer in the voice during the countdown or in the hook.
- Don't show more than 4 options or option text above 24 characters.
- Don't hold the reveal longer than 4.5 s; no explanation paragraphs.
- Don't use green/red alone to mark right/wrong (add the `icon check` and the "Resposta: B" badge).

## Agent checklist
1. Frame 0 has the hook title; no fade-in; the question is spoken by 4 s at the latest.
2. Timer ring shows 5-4-3-2-1 (red in the last seconds) and disappears (not "0") exactly when the flip starts.
3. 3-4 option cards with `chip` A-D fit inside x 80-940 and y 590-1360 with 15-20 px between them; no text wraps or clips.
4. Captions hidden in the options scene (cards fill the band) and wherever a layer repeats the voice.
5. At the flip the same cards switch in place to `correct`/`wrong`/`dim` (neutral cards end with `exit none`), with a flash effect and a `zoom` whose x/y sit on the right card; the reveal scene has an `icon check` and the answer card (`state correct`) with a reason of <= 7 words.
6. The answer is verifiably true and the wrong options are plausible, not silly.
7. Exactly one CTA, last 3 s, comment-bait.
8. SFX cues present at the card pops, countdown ticks, riser, impact/ding at the reveal.
9. The correct letter is not the same as the previous episode in a series.
10. Total length 15-30 s, reveal at 55-70% of runtime.

## Engine gaps
- `state` is a static style: the flip needs a second set of card layers (no animated recolour on one layer), and the `correct` fill is translucent, so on a purple background it reads teal; only the border and chip are pure green.
- `timer` has no "time's up" state or `onEnd`; the flip timing is matched by hand (`at` of the state cards = timer `at` + `seconds`).
- `captions.hideDuring` is in absolute seconds (not per-scene), so every retiming has to be re-edited by hand.
- No answer-percentage reveal ("62% erraram") layer apart from `bars`/`ring`, and no poll sticker.
