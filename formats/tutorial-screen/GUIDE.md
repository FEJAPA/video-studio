---
name: Tutorial Screen (step by step)
slug: tutorial-screen
input: both
durations: [30, 45, 60]
keywords: [tutorial, passo a passo, como fazer, how to, screen recording, gravação de tela, tela, 3 passos, dica, workflow]
best_for: [software/app how-tos, AI prompt tips, settings and shortcuts, workflows with 3-5 steps, "save this" content]
avoid_for: [opinion or personality content (use talking-head-captions), emotional stories (use storytime-pov), tasks that need more than 5 steps]
caption_preset: boxed-word
music_mood: tech
pairs_with: [talking-head-captions]
---

# Tutorial Screen (step by step)

> A numbered how-to where each step owns one screen state: a segmented step bar at the top, a step title, the action shown on a (recorded or recreated) screen, a callout that says "look here" (spotlight or tap), a zoom on the relevant region, and a recap checklist that ends in a "salva" CTA. The viewer stays because they can see how many steps remain and want the last one.

## When to use
- The user has a screen recording (desktop or phone) or a procedure that can be recreated with cards, a `prompt` box and a `list`.
- 3 steps in 30 s, 4-5 steps in 45-60 s; every step is one action and one result.
- Pick another format when the person matters more than the screen (talking-head-captions) or the tutorial is really a story (storytime-pov).

## Structure

| Beat | 30 s (3 steps) | 45 s (4 steps) | 60 s (5 steps) | Purpose | On screen | Voice / caption |
|---|---|---|---|---|---|---|
| Hook | 0.0-3.3 | 0.0-3.5 | 0.0-3.5 | Show the bad result or the end result, promise N steps | Title "IA enrolando?" (<= 7 words) + the "before" state already typing at 0.3 s | "Sua IA enrola? Três passos resolvem." |
| Step 1 | 3.3-9.0 | 3.5-12.0 | 3.5-14.0 | Quickest win | `steps` 1/N, step title, screen, callout at +3 s, small result card at +3.5 s | "Passo um: ..." one action + why |
| Step 2 | 9.0-14.8 | 12.0-20.0 | 14.0-25.0 | Slightly bigger | Same layout, `steps` advances | Same pattern |
| Step 3 | 14.8-21.0 | 20.0-28.0 | 25.0-36.0 | Main payoff (result shown) | Prompt/screen + response/result | Result stated |
| Step 4-5 | - | 28.0-36.0 | 36.0-52.0 | Only if needed; re-hook "mas aqui vem o pulo do gato" before the last one | Visual reset (`zoom-punch` or `flash`) | - |
| Recap + CTA | 21.0-27.0 | 36.0-45.0 | 52.0-60.0 | One-glance recap and one CTA | `list` check items + `cta` "Salva esse passo a passo" | "Salva pra usar depois e me diz se funcionou." |

First 1 s: the title slams at frame 0 and the broken/vague example is already being typed (`prompt` at `at` 0.3). By 3 s the viewer knows the problem and the number of steps. Each step has a visible change every 2-3 s (typing, callout, result card, zoom).

## Visual recipe
- **Background (real footage):** `{"type":"video","src":"screen.mp4","fit":"contain","zooms":[{"at":3.0,"dur":1.6,"scale":1.6,"x":540,"y":900}]}`. Zoom 1.4-2.0 centered on the click target (x,y in px of the frame) over about 10 frames (the engine eases in 5 f and out 6 f), hold 1-2 s, return. Use `fit:"contain"` on a `grid`/`gradient` scene when the recording is landscape, with a `dim` of 0.15-0.4 on busy screens. Trim idle waiting with a new scene using a later `trimStart`; add a `badge` "2x" when sped up.
- **Recreated screen (no footage, and the example here):** `grid` background (#0A0F1E, lineColor rgba(77,163,255,0.10), glow #4DA3FF33), a `prompt` layer (width 800, so x 140-940; y 790-840; label "Prompt", the step bar already names the step) as the "screen", `card`s (w 800, y 1075) for the result of the step, `list` (style `check`, size 72, width 450, y 590) for the recap. Effect zoom on a recreated screen: `effects` `zoom` with `x`/`y` = the target (scale 1.10-1.15, 1.2-1.6 s; it scales the whole frame around that point).
- **Step indicator:** one `steps` layer per step scene, `total` N, `current` n (1-based), `label` "Passo n de N", y 300 (about 820 px wide, 80 px tall). Done segments are full, the current one fills in 12 frames. `overlays.progress` top also shows total progress.
- **Step title:** `title` Anton 88 px, `highlight` the key noun, y 430, `anim: slam`, maxWidth 860 (prefix "1." etc.).
- **Callouts:** `focus` (spotlight: dims everything outside a w x h rect centred on x/y, accent outline; `dim` 0.65 default, `radius` 40, `anim none`) on the region being explained, w 840 h 330 around a 2-line prompt; `tap` (`size` 80, `anim none`, `dur` 1.2) on the exact click target, e.g. the send button of a `prompt` at width 800 sits about x 866 and 93 px above the box bottom. Layers listed after a `focus` stay bright (the result card), layers before it get dimmed. `shape arrow`/`circle` remain for pointing at a word. Appear at +2.5-4 s of the step, `dur` 1.2-2.4 s, then removed. One callout per step.
- **Transitions:** `slide-up` between steps (same direction each time reads as "next"), `cut` after the hook, `flash` into the recap, `zoom-punch` only for the re-hook. No whips (they blur the UI).
- **Theme:** bg #0A0F1E, fg #FFFFFF, accent #FFD23F, accent2 #4DA3FF, muted #A6A6B3; fontDisplay Anton, font Inter, captionFont Montserrat. `grade: none` for screens (keeps UI colors true).
- **Overlays:** `progress` top accent; `grain` 0.04; `vignette` 0.25.
- **Layout in x 80-940, y 250-1440:** step bar y 300, title y 430, screen/prompt y 790-840 (box about 290 px tall, 630-920), result card y 1075, captions y 1290 (size 74, 2 lines end by y 1440).

## Captions
- Preset `boxed-word` (the box keeps text readable on top of UI), `y` 1290, `size` 74, `maxWords` 3, `activeColor` accent, `color` white.
- `keywords`: the step nouns (`papel`, `contexto`, `formato`) so they get the accent2 color when not active.
- Captions sit below the screen area; the prompt box ends at y 920 and the result card at y 1160, captions start about y 1216. Never let a screen state grow past y 1160.
- Hide captions (`hideDuring`) only if a `cta` repeats the sentence; otherwise keep them.

## Sound
- Music `tech`, 110-120 BPM, volume 0.10-0.12, `duck` 0.35; thin out at the recap.
- SFX: `typing` or `click` under the typed text (volume 0.25), `swipe` on each `slide-up` step change, `pop` on the callout, `ding` on each recap check (ascending pitch if the engine pack allows), `whoosh` once at the re-hook, `notify` on the result card, `impact` only if a big number lands.
- Voice: 2.6-2.8 words/s, calm and clear, 0.5 s pause before each "passo".

## Script recipe
- Hook formulas: result first (6), mistake callout (4), specific number + result (2), list promise (13). Tutorials use 1, 2, 4, 13 (hooks-retention).
- Per step: "Passo N: <imperative>. <one-line why>." 10-14 words. The visible action must happen while the sentence is said.
- Word budget: 30 s about 65-80 PT words (2.6 wps, 3-4 s of pauses), 45 s about 105-120, 60 s about 140-165. Recap sentence max 14 words.
- Spell numbers for TTS; use the real UI labels the viewer will see.

**PT-BR, 27 s, about 62 words (example timeline)**

| Time | Voice | On screen |
|---|---|---|
| 0.0-3.3 | "Sua IA enrola nas respostas? Três passos resolvem isso." | Title IA ENROLANDO?, vague prompt, rambling answer |
| 3.5-9.0 | "Passo um: diga quem ela é. Dar um papel já muda o tom." | Bar 1/3, prompt "Você é um editor de vídeo sênior.", `focus` on the prompt + zoom, card "Papel" |
| 9.2-14.8 | "Passo dois: dê o contexto. Quanto tempo, que tema, pra quem." | Bar 2/3, prompt with context, `tap` on send + zoom, card "Contexto" |
| 15.0-21.0 | "Passo três: peça o formato. Três tópicos curtos, sem enrolação." | Bar 3/3, prompt + response "1. Hook · 2. Demo · 3. Chamada", `focus` on the response |
| 21.2-27.0 | "Pronto: papel, contexto e formato. Salva pra usar depois e me diz se funcionou." | Flash, list 3 checks, cta "Salva esse passo a passo" |

**English, 27 s, about 62 words**

| Time | Voice | On screen |
|---|---|---|
| 0.0-3.3 | "Does your AI ramble? Three steps fix it." | Title AI RAMBLING?, vague prompt, long answer |
| 3.5-9.0 | "Step one: tell it who it is. A role changes the tone right away." | Bar 1/3, prompt "You are a senior video editor.", `focus` on the prompt, card "Role" |
| 9.2-14.8 | "Step two: give context. How long, what topic, for whom." | Bar 2/3, `tap` on send, card "Context" |
| 15.0-21.0 | "Step three: ask for a format. Three short bullets, no fluff." | Bar 3/3, prompt + response, `focus` on the response |
| 21.2-27.0 | "Done: role, context and format. Save this for later and tell me if it worked." | Flash, checklist, cta "Save this guide" |

## Timeline skeleton
```json
{
  "scenes": [
    {"id": "hook", "duration": 3.3, "transitionIn": "cut", "background": {"type": "grid", "color": "#0A0F1E"},
     "layers": [{"type": "title", "text": "Problem in 3 words", "highlight": ["problem"], "size": 130, "y": 400},
                {"type": "prompt", "text": "bad example", "label": "Antes", "response": "rambling answer", "y": 840, "at": 0.3, "width": 800}]},
    {"id": "passo1", "duration": 5.7, "transitionIn": "slide-up", "background": {"type": "grid", "color": "#0A0F1E"},
     "layers": [{"type": "steps", "total": 3, "current": 1, "label": "Passo 1 de 3", "y": 300},
                {"type": "title", "text": "1. Step title", "highlight": ["title"], "size": 88, "y": 430},
                {"type": "prompt", "text": "action typed", "label": "Prompt", "y": 790, "at": 0.4, "width": 800},
                {"type": "focus", "w": 840, "h": 330, "radius": 40, "y": 790, "at": 3.2, "dur": 2.4, "anim": "none"},
                {"type": "card", "title": "Result", "body": "short", "emoji": "🎬", "w": 800, "y": 1075, "at": 3.6}]},
    {"id": "passo2", "duration": 5.8, "transitionIn": "slide-up",
     "layers": [{"type": "steps", "total": 3, "current": 2, "label": "Passo 2 de 3", "y": 300},
                {"type": "prompt", "text": "action typed", "label": "Prompt", "y": 800, "at": 0.4, "width": 800},
                {"type": "tap", "size": 80, "x": 866, "y": 893, "at": 2.5, "dur": 1.2, "anim": "none"}]},
    {"id": "recap", "duration": 6, "transitionIn": "flash",
     "layers": [{"type": "list", "items": ["A", "B", "C"], "style": "check", "size": 72, "width": 450, "y": 590},
                {"type": "cta", "text": "Salva esse passo a passo", "icon": "star", "y": 940, "at": 2.4}]}
  ],
  "captions": {"preset": "boxed-word", "y": 1290, "size": 74, "maxWords": 3, "words": []},
  "effects": [{"type": "zoom", "at": 6.6, "dur": 1.4, "scale": 1.12, "x": 540, "y": 790}],
  "overlays": {"progress": true, "grain": 0.04, "vignette": 0.25}
}
```

## Do / Don't
- Do show the number of steps from the first second ("N passos" in the hook, then the `steps` bar).
- Do make each step one action, one result; callout appears when the narrator names the target.
- Do zoom to 1.4-2.0 on the target region (footage) and hold 1-2 s; return before the next step.
- Do recap in 3 words per item and give exactly one CTA.
- Don't use whip transitions or shake on UI; don't put text over the region being explained.
- Don't exceed 5 steps; don't show passwords, tokens, emails or real account data in recordings (blur or recreate).
- Don't let the result card or screen cross y 1160; don't hide the step title.
- Don't run two callouts at once (one `focus` or one `tap` per step).

## Agent checklist
1. Hook visible at frame 0 and promises a number of steps by 3 s.
2. A `steps` layer (`current` = step number, `total` = N) and the step title are present in every step scene.
3. Each step shows its result within 6 s, with one callout (`focus` around the region or `tap` on the target) and a `zoom` whose x/y sit on that region.
4. Typed text finishes before the narrator moves on (check `cps` against the voice).
5. Screen/prompt box ends above y 1160; captions (y 1290) never overlap it.
6. First step payoff by 30 % of runtime; last step is the biggest result.
7. Recap list has at most 5 items; one CTA (save) in the last 25 %.
8. Callout color contrast against the UI is readable in the still.
9. No private data on screen; UI text is at least 40 px on the 1080 frame after zoom.
10. Total length is the shortest that carries all steps (30 s for 3 steps).

## Engine gaps
- `effects.zoom` x/y scales the whole frame (captions and overlays too); there is no per-layer zoom.
- No moving cursor (a pointer that travels to the target); `tap` is a ripple at a fixed x/y, and its position on a `prompt` button is computed by hand from the box height.
- `prompt.highlight` marks whole words in the typed text (accent box); it cannot mark phrases or parts of words.
- No device-frame layer for a recording (phone/laptop bezel with radius and shadow).
