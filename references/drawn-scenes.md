# Drawn scenes

How to plan, animate and check an HTML scene recorded with `shot.mjs --video`. Read it when the video has one; for a video
made only of engine layers or footage, section 1 is enough. `human-look.md` still wins.

## 1. The idea before the drawing

**One thing carries the video.** Pick a real object of the topic (a receipt, a message, a file, a price) and let it go from
the first shot to the last: it causes the problem, gets changed, shows the result. If each scene could be swapped with
another, there is no story yet.

**Prefer a world to a slide.** The weakest result this skill makes is a small card with text on a flat ground, moved around
for 30 seconds: correct, readable and dull. Ask what place, machine or ritual already works like the topic, and set the whole
video there. `example-sheet.png` is the level to reach: a tool that finds hidden text in a commit became an airport x-ray;
the commit is the suitcase, the findings are the things inside, the tool is the machine, "clean" is the stamp. The place then
decides colours, letters, sounds, what the camera does and where the captions go, and it brings its own jokes.
A good world passes three tests: anyone knows it in one second, each step of the script is something that happens there, and
the invisible part of the topic becomes a thing with a face or a shape.

Write three concepts of two lines each, in words only, and pick one. They must differ in *what the viewer watches*, not in the
wording of the hook. Ways in:

| The viewer watches | Example |
|---|---|
| an object being changed | a commit message losing two lines |
| the result, then how it got there | the finished shelf, then the plan on a napkin |
| someone's moment | 23h40, the invoice that will not send |
| the old way and the new way on the same thing | the same form, filled twice |
| a number becoming a thing | 90 reais as coffees on a counter |
| a question answered by the picture | "cabe?" and the box closing |

**Then one look line, with numbers instead of adjectives**, in `brief.md`: ground, ink, one accent and the only places it may
appear, font + weight + px, the material (paper, screen, blackboard, photo) and how that material moves (paper is laid down,
a screen answers a click, chalk is drawn). "Moderno e clean" decides nothing; "fundo #123C2E, texto #F3F0E4, amarelo só no
preço, Bricolage 800 em 110 px" does.

What comes out when nothing is decided, so choose something else unless the topic asks for it: small things floating on a
black or navy ground, glow and particles, purple-blue gradients and glass cards, cream paper with a serif title, "01 / 02"
labels, three cards in a row, everything centred, everything fading in from below.

**Fill the frame.** The main thing takes at least 40% of the width or height. Too small? Move the camera in.

**Judge pictures before moving them.** Draw the whole set, then look at 8-10 moments in one image
(`node shot.mjs <page> <sheet.png> --size 1080x1920 --at 0,0.9,3.4,...`). Compare with `example-sheet.png`: big shapes, few flat
colours used without fear, one thing to look at, the frame full down to the captions. If a frame looks like a slide, go back to
the idea; animation will not save it.

## 2. Motion

| What | How long | Curve (`kit.ease`) |
|---|---|---|
| Something arrives | 0.3-0.6 s | `land` (fast, long landing) |
| Something leaves | half of its entrance | `leave` |
| Camera moves, colour of the ground changes | 0.4-0.7 s | `glide` |
| Interface answers a click | 0.15-0.25 s | `snap` |
| Physical object | `kit.spring`, bounce 0.1-0.3 | never on opacity or colour |

- One main move per shot. A second one starts 0.1-0.2 s later and travels about half as far; the rest holds still.
- Overlap: the next element starts when the previous one is a third to half done. Words 0.06-0.12 s apart, list items 0.04-0.08 s.
- A title that has landed does not move again. If the shot needs life, move the camera or the thing behind it.
- Nothing teleports. A character on the floor in one shot and on the table in the next needs a hop, a hand or a real cut between them.
- Vary how things enter within a video. The same entrance three times in a row reads as a template.
- Each piece appears when the voice names it, not all in the first second and then a frozen frame.
- Reading time: 0.5 s + 0.3 s per word; the last line stays at least 2 s. Too many words: cut words, not size.
- Before the main reveal, 0.3-0.7 s of stillness. The reveal plays at normal speed.
- A number that counts takes 1.2-1.6 s, then stays.

**A cut with a reason.** Inside a drawn page you control both sides of the cut, so let something on screen cause it:

- the thing tapped opens into the next scene: `kit.iris(el, k, x, y)` from the point of the tap, 0.2-0.4 s;
- the camera goes into a detail and the detail is the next scene (cut while it is still moving, same direction on both sides);
- a card grows until it is the background, and the new content arrives before it finishes;
- the same shape stays in place while everything around it changes;
- the main object stays and only the ground changes colour, about 0.4 s.

Two or three of these in a video, plain cuts for the rest. In `timeline.json` the same idea is `transitionFrom: {x, y}` with
`circle-wipe` or `zoom-punch`.

**One set, one camera.** Draw the place as a single SVG wider than the frame (several screens side by side) and travel in it with
`kit.view`: arrive, look closer, pull back to show the whole, move on. Three or four changes of size (1x, 2x, 0.7x, very
close) do more than any transition. Keep the ground line of the set at one height for all sizes. Things obey the place: a
belt pushes, a sudden stop makes the case lean and the tag swing (`Math.exp(-6 * s) * Math.sin(17 * s)`), a character blinks,
looks at what is being accused and dips before it jumps.

**Captions belong to the place.** Give them a surface (the front of the counter, a sign, a screen) with `kit.captions`; the
lower third is then part of the picture and not an empty area. In `timeline.json` use `captions: {src, preset: "none"}`, so the
music still lowers under the voice.

**Sound belongs to the place too.** `foley.py` makes one track with the noise of each thing on its exact word (motor, thud,
beep, bell, slide, air). Quiet and complete is better than four loud effects: start at `volume` 0.3.

## 3. The page

Every local page gets `window.kit` (`scripts/lib/scene-kit.js`), so do not write easing, typing or camera code again:

```html
<!doctype html><meta charset="utf-8">
<link href="https://fonts.googleapis.com/css2?family=Bricolage+Grotesque:wght@500;800&display=swap" rel="stylesheet">
<style>body{margin:0;background:#123C2E;color:#F3F0E4;font-family:"Bricolage Grotesque"} h1{position:absolute;left:100px;top:420px;width:800px;margin:0;font-size:110px}</style>
<script>addEventListener('DOMContentLoaded', () => {
  const k = kit;
  k.shot(0, 3.2, '<h1>Custa <span class="p">R$ 90</span> por mês</h1>', (t, $) => {   // t = 0 when the shot starts
    k.mark($('.p'), k.go(t, 1.1, 0.4), '#2F7D5F');
    k.camera($('h1').parentElement, t, [{at: 0}, {at: 2, look: '.p', zoom: 1.8, dur: 0.6}]);
  });
  window.expect = [{see: '.p', word: '90'}];   // checked against the voice
})</script>
```

| Helper | Does |
|---|---|
| `shot(from, to, html, (t, $, $$, el) => …)` | one shot; defines `window.seek` |
| `go(t, at, dur, curve)` / `move(t, at, dur, a, b, curve)` / `hold(t, in, out)` | progress 0-1 / value / in and out |
| `spring(t, at, {dur, bounce})` | 0 to 1 with a settle |
| `focus(el, t, at)` | words come into focus one by one, no sliding |
| `type(el, k)` · `count(el, k, a, b, {prefix, decimals})` | typing · counting, without the layout jumping |
| `mark(el, k, color)` · `draw(path, k)` | highlighter · SVG line drawing itself |
| `camera(stage, t, keys)` | looks at an element or point with a zoom, never drifts |
| `view(t, keys)` | the same camera for one big SVG world (string for `transform`) |
| `said(word, nth)` | the second a word is said; time everything from it, not from typed numbers |
| `captions(el, t, {color, active})` | captions as part of the scene, in whole clauses; `stay: true` keeps the last one to the end |
| `iris(el, k, x, y)` · `fit(el, width)` · `rng(seed)` | opening circle · largest size that fits · repeatable random |

Rules: everything comes from `t`. No CSS `animation` or `transition`, timers, `Date.now()` or `Math.random()`. The first
frame is the cover: something is already on screen at `t = 0`. Shoot a moment with `--at`, record with `--video`; `--blur 8`
gives real motion blur (8 times slower, about 1 min for 20 s; with 3 or 4 fast things show separate copies). Not for digits that count.

## 4. Check, then look

`node scene_check.mjs <page> --video <s> --words <job>/captions.json --captions <y0>-<y1>` watches the page ten times a
second and lists text that is cut, covered, overlapping, off the frame, too small, too pale or gone before it can be read;
long still stretches; an empty first frame; missing fonts and files; movement that does not follow `t`; and broken
`window.expect` promises (`by`, `before`, or `word`). Fix every problem. A warning is a question: fix it, or keep it and mark
the element with `data-ok="read"` (also `frame overlap contrast small band`).

It cannot see taste. On the sheet, ask once:

1. Covering the text, does the order of the pictures still tell the story?
2. Would a stranger name each object without its label?
3. Is there one place to look in each frame?
4. Which frame would you be embarrassed to post? Fix that one first.

Write each fix as time, place, problem and exact change. If it feels busy, remove a third of the movement.
