---
name: Myth vs Fact
slug: myth-vs-fact
input: none
durations: [15, 30, 45]
keywords: [mito ou verdade, mito vs fato, myth vs fact, versus, antes e depois, before after, isso ou aquilo, comparação, errado vs certo, debunk]
best_for: [desmentir crenças populares, comparações isso vs aquilo, antes e depois, erro vs acerto, escolhas entre duas opções, saúde e hábitos (com fonte), tecnologia e finanças básicas]
avoid_for: [temas onde a verdade é "depende" sem resposta curta, política e assuntos polarizados sem fonte, listas sem contraste (use top-list)]
caption_preset: boxed-word
music_mood: upbeat
pairs_with: [fact-bomb, quiz-challenge, top-list]
---

# Myth vs Fact

> A belief the viewer holds is put on the left in red, the truth on the right in green, and a hard cut or
> `flash` makes the swap. The viewer gets the pleasure of being corrected in under 5 s per item. The idea that
> retains: "do I believe this one?" is asked three times, and the recap forces a self-count.

## When to use
- The content is a pair: myth/truth, this/that, before/after, mistake/fix, option A/option B.
- 3 pairs for 30 s (reference), 2 for 15 s, 4-5 for 45-60 s. Each pair gets 4.5-5 s.
- Input `none`: pure motion graphics. Input `both`: replace the `split` cell text with `src` images (before/after photos), keeping the labels; a `video` background (dim 0.5) can sit behind the hook.
- The truth must be sourced. If the honest answer is nuanced, say the nuance in the Fato cell ("Estudos não acharam ligação") instead of overclaiming.
- A single belief with a long explanation: use a story format. Numbers as the surprise: `fact-bomb`.

## Structure
Red before green, always. The most believed myth goes last (biggest payoff).

**15 s (2 pairs)**

| Beat | Time | Purpose | On screen | Voice / caption |
|---|---|---|---|---|
| Hook | 0.0-2.4 | Challenge belief. Frame 0: `versus` MITO / FATO visible. By 2.4 s the viewer knows the format | `title`, `versus` | "Mito ou fato? Duas coisas que você acredita errado." |
| Pair 1 | 2.4-6.6 | Myth then truth | `split` + `badge` | "Mito: X. Fato: Y." |
| Pair 2 | 6.6-11.8 | Stronger myth, `flash` | same | same |
| CTA | 11.8-15.0 | Count question | `cta` | "Quantos você acreditava?" |

**30 s (3 pairs; reference timeline in `example/`)**

| Beat | Time | Purpose | On screen | Voice / caption |
|---|---|---|---|---|
| Hook | 0.0-3.2 | Promise 3 myths; title at frame 0, `versus` slams in by 0.3 s | `title` 100 px y 400, `versus` y 800, gradient red to green | "Mito ou fato? Três coisas que você acredita errado." (9 words) |
| Pair 1 | 3.2-8.0 | Easy myth, micro-payoff | `badge` "Mito 1 de 3" y 340, `split` h 520 y 740, myth side `strike` | "Mito: X. Fato: Y." 11-13 words |
| Pair 2 | 8.0-12.6 | Same layout, different transition | same | same |
| Pair 3 | 12.6-17.4 | The most believed myth | same + green `flash` at the Fato | same |
| Recap | 17.4-20.4 | Self-count | one `list` with `marks` alternating cross (myth) / check (fact), y 620 | "Mito, mito e mito. Quantos você acreditava?" |
| CTA + loop | 20.4-22.6 | One question | `cta` | "Comenta o número." |

**45-60 s (5 pairs)**: hook 0-3.5; pairs at 4.5 s; re-hook before pair 4 ("Agora o que mais engana") with a `zoom-punch`
and a `riser`; recap 3.5 s; CTA 3 s. Alternate between `split` pairs and one `versus` full-screen reset (this vs that, 2.5 s).

## Visual recipe
- Semantics (never colour alone): MITO = red `#FF4D4D` + cross icon + the word "MITO"; FATO = green `#2BD47D` + check icon + the word "FATO". Neutral highlight = `accent #FFD23F`.
- Theme: `bg #0E1116`, `accent #FFD23F`, `accent2 #2BD47D`, `fontDisplay Anton`, `font Inter`, `captionFont Montserrat`.
- Hook background: `gradient` colors #2A0F0F, #0E1116, #0F2A1A, `angle 90` (red left, green right, a built-in versus). Pair scenes: `gradient` #0E1116 to #171C28, angle 170 (dark and quiet so the red/green cards pop). Recap: same gradient.
- `versus` layer: left "Mito" `leftColor #FF4D4D`, right "Fato" `rightColor #2BD47D`, y 800 (the layer is about 470 px tall: it spans y 565-1035, so keep the title above y 500).
- `split` layer: `h 520`, y 740 (spans 480-1000), `left.label "Mito"` with `left.strike true` (red line-through, text at 75% opacity: the myth reads as crossed out), `right.label "Fato"`, text <= 28 characters per cell (cells are 468 px wide and wrap to 3-4 lines at 50 px; 4 lines is the limit). When one cell runs longer (up to about 42 characters), set `textSize 44` on that split (it applies to both cells) instead of cutting meaning. Leave `color` default (#3A1A1A / #13361F) for the red/green washes.
- Neutral comparisons (Antes/Depois, Isso/Aquilo, Opção A/B where neither side is wrong): set `labelColor` on both sides to a neutral (`#4A5568` slate, or `#2B6CB0` blue; label text is always white, so avoid yellow), `color` to a neutral wash such as `#1E2533`, and no `strike`.
- Recap `list`: one list, `items` myth, fact, myth, fact... in pair order, `marks` `["cross", "check", ...]` matching, `size 52`, `width 680`, `stagger 0.3`, y 620 (6 rows span about y 365-875), `badge` "Resumo" y 300. At most 3 pairs (6 rows) or the list reaches the caption band.
- Transitions: hook `cut`; pairs `whip-left` and `slide-left` alternating; recap `zoom-punch`; CTA `flash`.
- Effects: green `flash` (0.15 s, `#2BD47D`) when the Fato is spoken in each pair (about 1.8 s into the pair).
- Overlays: `progress true`, `grain 0.04`, `vignette 0.3`.
- Before/after (input both): use `split` with `src` on both cells, labels "Antes" / "Depois", no text in the cells; keep red/green only when "Antes" is really the bad side, otherwise use a neutral `labelColor`.

## Captions
- Preset `boxed-word`, `y 1180`, `maxWords 3`, `keywords ["mito", "fato"]` so the verdict words get the box.
- The split cells carry the short form (<= 5 words), the caption carries the spoken sentence: do not copy the same words into both.
- `hideDuring` the CTA scene. Keep captions in the recap (the voice there adds the question).

## Sound
- Music `upbeat`, volume 0.15, `duck` 0.5.
- SFX: `impact` on the hook `versus` slam; `swipe` on each pair transition; a low `boom` or `glitch` on the Mito (red) line; `ding` on the Fato (green) line; `click` per recap row; `pop` on the CTA.
- Voice: confident, a short beat (0.3 s) between "Mito: ..." and "Fato: ...", slight emphasis on the verdict words.

## Script recipe
- Hooks that fit: 11 (myth bust), 15 (comparison), 4 (mistake callout), 17 (bet).
- Pair writing: `Mito: <belief, <= 7 words>. Fato: <truth, <= 7 words>.` Same pattern every time.
- The myth phrase is the one the viewer actually thinks ("só 10%", "estalar os dedos dá artrite"), not a strawman.
- Fato cells report what evidence shows, with the right strength ("não há ligação comprovada", "não mostram esse efeito").
- Order: easiest to the most widely believed. Recap in the same order.
- Word budget: 15 s = 32-36, 30 s = 60-72 PT words (the example uses 54 words in 22.6 s).

**PT-BR, 30 s (about 62 words)**
> Mito ou fato? Três coisas que você acredita errado.
> Mito: usamos só dez por cento do cérebro. Fato: usamos o cérebro todo.
> Mito: estalar os dedos dá artrite. Fato: não há ligação comprovada.
> Mito: açúcar deixa criança agitada. Fato: testes controlados não acharam esse efeito.
> Mito, mito e mito. Quantos você acreditava? Comenta o número.

**English, 30 s (about 62 words)**
> Myth or fact? Three things you've been told wrong.
> Myth: we only use ten percent of our brains. Fact: we use the whole brain.
> Myth: cracking your knuckles gives you arthritis. Fact: no proven link.
> Myth: sugar makes kids hyper. Fact: controlled tests didn't find that effect.
> Myth, myth, and myth. How many did you believe? Comment the number.

## Timeline skeleton
```json
{"id": "mito-1", "duration": 4.8, "transitionIn": "whip-left",
 "background": {"type": "gradient", "colors": ["#0E1116", "#171C28"], "angle": 170},
 "layers": [
  {"type": "badge", "text": "Mito 1 de 3", "color": "#FF4D4D", "size": 38, "y": 340},
  {"type": "split", "left": {"label": "Mito", "text": "Usamos só 10% do cérebro", "strike": true},
   "right": {"label": "Fato", "text": "Usamos o cérebro todo"}, "h": 520, "y": 740}]}
```
Recap layer: `{"type": "list", "items": ["10% do cérebro", "Cérebro inteiro", "Estalar dá artrite", "Sem ligação provada", "Açúcar agita criança", "Sem efeito provado"], "marks": ["cross", "check", "cross", "check", "cross", "check"], "size": 52, "width": 680, "stagger": 0.3, "y": 620, "at": 0.2}`.

## Do / Don't
- Do show red first, green second, in the same left/right order in every pair.
- Do pair colour with a word and an icon (accessibility; red/green is not enough).
- Do keep each cell to 3-4 lines; shorten the wording, never the font below 50 px.
- Do end with a recap where the viewer can count their own score.
- Don't put a myth the audience does not hold; a strawman wastes 5 s.
- Don't state a "fact" you cannot source; soften instead.
- Don't use the myth text in green or the fact text in red.
- Don't put more than 3 pairs (6 rows) in the recap `list`, or it collides with the captions at y 1000+.
- Don't touch health claims beyond debunking widely documented myths; add "consulte um profissional" in the description, not in the video.

## Agent checklist
1. Frame 0: title and `versus` visible, no fade; hook complete by 3.2 s.
2. Every pair uses the same layout, red left / green right, with labels "Mito" and "Fato" and `strike: true` on the myth side (neutral `labelColor` and no strike only for non-myth comparisons).
3. Cell text fits (<= 4 lines, no overflow of the 468 px cell; `textSize 44` for a long cell); the struck myth is still readable; no clipped glyphs in the stills.
4. The pair scenes end above y 1000; captions at y 1180 are not overlapped by `split`, `versus` or lists.
5. Each Fato is sourced and worded at the strength the evidence allows.
6. A sound and a green `flash` mark each Fato; the Mito has a different (lower) sound.
7. The recap is one `list` with `marks` alternating cross/check, rows in pair order, <= 3 pairs.
8. One CTA, comment-bait ("Quantos você achava?"), in the last 3 s; captions hidden there.
9. Transitions alternate; the hook uses `cut`, no fade-in.
10. Total duration is the shortest that carries the pairs (about 4.5-5 s per pair).

## Engine gaps
- `split` defaults to 860 px wide (x 110-970); pass `w` to narrow it further when side labels must clear the right-edge UI.
- `split` is horizontal only; a vertical top/bottom comparison or a wipe-reveal (myth wiped out by the fact) does not exist. `strike` is static from the first frame (no line drawn at the moment the Fato is spoken), `textSize` applies to both cells, and the label text colour is always white.
- `versus` is a fixed vertical stack (word, VS, word) at 120 px; long words wrap and the VS badge cannot be restyled.
- `list` has one text `color` for all rows (myth and fact rows cannot be tinted differently) and no per-row emphasis.
