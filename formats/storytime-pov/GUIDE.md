---
name: Storytime / POV
slug: storytime-pov
input: both
durations: [30, 45, 60]
keywords: [storytime, POV, história, narrativa, mistério, plot twist, open loop, creepypasta curta, relato, story]
best_for: [first-person stories, mystery and suspense, "POV:" scenarios, anecdotes with a twist, brand-safe fiction, histórias curtas narradas]
avoid_for: [step-by-step teaching (use tutorial-screen), data-heavy explainers, stories with no real twist or payoff]
caption_preset: minimal
music_mood: mystery
pairs_with: [talking-head-captions]
---

# Storytime / POV

> A narrated first-person story built on one open loop: the hook plants a question in 3 s, tension rises scene by scene on a dark, slow background, a twist lands at about 80 %, and the last line is a question that loops back to the first frame. Captions stay quiet (a boxed subtitle) so the voice and the mood do the work.

## When to use
- The story has: a strange or intense situation, 3-5 escalating beats, a twist and a last line that reframes the start. 100-170 words of voice.
- The user supplies a script, a real anecdote, or only a theme (write it); footage is optional (stock Ken Burns images, gameplay-style loops, or none).
- Pick another format when the viewer must learn a method (tutorial-screen) or the creator's face is the draw (talking-head-captions).

## Structure

| Beat | 30 s | 45 s | 60 s | Purpose | On screen | Voice / caption |
|---|---|---|---|---|---|---|
| Hook (open loop) | 0.0-3.0 | 0.0-3.0 | 0.0-3.5 | Put the viewer inside the weird situation; ask the unspoken question | Glitch-text clock/number or a short POV badge, 1 object (call card) | Story in medias res (formula 12): "Todo dia, às três e dezessete, meu celular tocava." |
| Setup / rising | 3.0-10.0 | 3.0-16.0 | 3.5-22.0 | Rules of the situation, 1st escalation, first micro-payoff (a new fact) by 25-30 % | Counter or card, slow `mesh`, `blur` transition | Short sentences, 3-6 words each |
| Turn | 10.0-15.5 | 16.0-24.0 | 22.0-32.0 | The decision or the voice/message that changes things | `quote` (DM Serif), `glitch` transition + `rgb-split` | The dangerous line |
| Re-hook (45-60 s only) | - | 24.0-27.0 | 32.0-36.0 | "E foi aí que eu percebi." Pattern interrupt | `whip-up`, impact | Pause 0.5 s first |
| Consequence | 15.5-21.8 | 27.0-35.0 | 36.0-46.0 | The cost; the viewer thinks they understand | Warning icon + title, shake | Concrete detail (a time, a number) |
| Twist + payoff | 21.8-28.0 | 35.0-42.0 | 46.0-55.0 | Reframes the hook; closes the loop at about 80 % | `flash` in, glitch clock again, card with the twist | The twist line, slow |
| Final question | 28.0-29.5 | 42.0-45.0 | 55.0-60.0 | One engagement question + loop to frame 0 | Big title question, captions hidden | "Você atenderia?" |

First 1 s: the glitch clock "03:17" is on screen at frame 0 with sound already playing (low drone). By 3 s the strange situation is stated and the call card has slid in. The twist should reuse the hook object (clock, call, door) so the final frame loops into the first.

## Visual recipe
- **Backgrounds:** slow and dark. `gradient` (#07060C to #1B1038, angle 180) for calm beats, `mesh` (#2A1160, #5B1034, #101030, #1B1038, speed 0.35) for tension, `spotlight` (color #07060C, light #5B1034AA or #2A1160CC) for the reveal/impact beat. Never bright; never two different color families.
- **Real media options:** `{"type":"image","src":"still.jpg","kenBurns":true,"from":1.0,"to":1.12,"dim":0.5,"blur":2}` (alternate zoom-in/out between consecutive stills) or `{"type":"video","src":"gameplay.mp4","muted":true,"dim":0.5,"blur":6,"fit":"cover","trimStart":N}` as a gameplay-style loop under the story. Dim 0.45-0.6 so the captions and titles read.
- **Layers by purpose:** `glitch-text` 200-300 px for the recurring clock/number (the story's motif; y 450-600); `badge` "POV: ..." 34 px, color accent2, y 330; `counter` 330 px for escalation (0 to 6 "chamadas ignoradas"); `card` w 860 as a fake call/notification (icon `phone` or `user`, y 740-930); `quote` size 76 for the key line (DM Serif Display, y 760); `icon warning` 240 px accent2 + `title` Anton 150-230 px for the consequence; final `title` 112 px with `highlight`, y 1010.
- **Transitions:** `cut` at the open, `blur` for soft time jumps, `zoom-punch` on the reveal word, `glitch` on the strange line, `whip-up` on the re-hook, `flash` once into the twist. One per scene change, never repeated twice in a row.
- **Effects:** `shake` 0.4 s at the reveal (intensity 0.8-0.9) and at the consequence; `flash` color accent2 0.12 s with the reveal; `rgb-split` 0.3-0.4 s on the strange line and on the final name; max 4 effects in 30 s.
- **Theme:** bg #07060C, fg #F4F1FF, accent #B79CFF (violet), accent2 #FF4D6A (red), muted #8E88A6; fontDisplay Anton, font Inter, captionFont Montserrat; `grade` none or `cool`.
- **Overlays:** `progress` false (do not show the end), `grain` 0.10, `vignette` 0.6.
- **Layout in x 80-940, y 250-1440:** badge y 330, motif y 450-620, card y 740-930, titles y 800-1010, captions y 1290.
- Pace: a new scene every 3-6 s; inside a scene something changes at least every 3 s (a layer `at`, a counter, an effect).

## Captions
- Preset `minimal` (boxed subtitle, semi-opaque black), `y` 1290, `size` 54, `maxWords` 6, `upper: false`, color #F4F1FF, `activeColor` accent #B79CFF. Sentence case reads calmer than caps.
- Alternative for TikTok-native feel: `boxed-word` with `maxWords` 3, size 76; use when the story is loud and fast.
- `keywords`: none needed; mark at most 1 `emph` per story at the pivot word ("atendi").
- `hideDuring`: the range where a `title` says the same words (the final question, 27.5-29.5 s in the example).
- Keep captions in y 1230-1350, below all layers; no layer below y 1180.

## Sound
- Music `mystery`: sparse minor pad/drone with a slow pulse, 70-85 BPM, volume 0.12-0.16, `duck` 0.4, `start` 0. Thin out the pulse during the turn; cut music 0.4 s before the twist, then `impact`.
- SFX: `notify` or `click` on the call card, `riser` 1.5-2.0 s into the reveal (`atendi`), `impact`/`boom` on the reveal and the twist, `glitch` on the strange line, `swipe` on `whip-up`, `ding` never (wrong mood). One sound per 0.6 s at most.
- Voice: slower than other formats, 2.2-2.5 words/s, low energy and close mic, 0.4-0.6 s pause before the twist and before the final question. Whisper-quiet is fine; clarity first.

## Script recipe
- Hook formulas: story in medias res (12), result first/flash-forward (6), relatable pain (18) or before/after teaser (14); POV variant: "POV: você ...".
- Write beats as 1 sentence each, 6-12 words, concrete nouns (a time, a place, an object). One thing the narrator does and one thing that happens.
- Open loop by 3-8 s ("quem ligava?"); give the first new fact by 25-30 %; twist at 70-85 %; the last line is a question or reframes the hook. Do not explain the twist.
- Word budget at 2.3-2.5 wps: 30 s about 60-70 words, 45 s about 95-110, 60 s about 130-145. Keep sentences short for the pauses.
- Brand-safe: no real people, brands, tragedies or graphic harm; make the stakes personal and ambiguous.

**PT-BR, 29 s, about 66 words (example timeline)**

| Time | Voice | On screen |
|---|---|---|
| 0.0-3.1 | "Todo dia, às três e dezessete, meu celular tocava." | Glitch 03:17, badge POV, call card "Número oculto" |
| 3.1-6.6 | "Número desconhecido. Eu sempre ignorava." | Counter 0 > 6 "chamadas ignoradas", mesh |
| 6.6-10.0 | "Até que na quarta-feira, eu atendi." | Phone icon, title ATENDI, flash + shake |
| 10.0-15.6 | "Silêncio. Depois, uma voz igual à minha: não pega o elevador amanhã." | Quote, glitch transition, rgb-split |
| 15.6-21.8 | "Achei trote. Fui de escada, por teimosia. Às nove, o cabo do elevador rompeu." | Warning icon, title "Às nove", shake |
| 21.8-29.4 | "Naquela noite, três e dezessete, o celular tocou. Na tela, meu próprio nome. Você atenderia?" | 03:17 again, card "Eu", final title (captions hidden) |

**English, 29 s, about 68 words**

| Time | Voice | On screen |
|---|---|---|
| 0.0-3.1 | "Every night at three seventeen, my phone rang." | Glitch 03:17, badge POV, call card "Hidden number" |
| 3.1-6.6 | "Unknown number. I always ignored it." | Counter 0 > 6 "ignored calls" |
| 6.6-10.0 | "Until Wednesday, when I picked up." | Phone icon, title ANSWERED, flash + shake |
| 10.0-15.6 | "Silence. Then a voice just like mine: don't take the elevator tomorrow." | Quote, glitch transition |
| 15.6-21.8 | "I thought it was a prank. I took the stairs, out of stubbornness. At nine, the elevator cable snapped." | Warning icon, title "At nine" |
| 21.8-29.4 | "That night, three seventeen, the phone rang again. On the screen, my own name. Would you answer?" | 03:17, card "Me", final title |

## Timeline skeleton
```json
{
  "theme": {"bg": "#07060C", "fg": "#F4F1FF", "accent": "#B79CFF", "accent2": "#FF4D6A"},
  "scenes": [
    {"id": "hook", "duration": 3.1, "transitionIn": "cut",
     "background": {"type": "gradient", "colors": ["#07060C", "#1B1038"], "angle": 180},
     "layers": [{"type": "badge", "text": "POV: ...", "size": 34, "y": 330, "color": "#FF4D6A"},
                {"type": "glitch-text", "text": "03:17", "size": 300, "y": 600, "anim": "none"},
                {"type": "card", "title": "Número oculto", "body": "chamando…", "icon": "phone", "w": 860, "y": 930, "at": 0.8, "anim": "slide-up"}]},
    {"id": "turn", "duration": 5.6, "transitionIn": "glitch",
     "background": {"type": "mesh", "colors": ["#2A1160", "#5B1034", "#101030", "#1B1038"], "speed": 0.35},
     "layers": [{"type": "quote", "text": "The key line.", "author": "who said it", "size": 76, "y": 760, "at": 1.4, "anim": "blur-in"}]},
    {"id": "twist", "duration": 7.6, "transitionIn": "flash",
     "layers": [{"type": "title", "text": "Final question?", "highlight": ["question"], "size": 112, "y": 1010, "at": 5.8}]}
  ],
  "captions": {"preset": "minimal", "y": 1290, "size": 54, "maxWords": 6, "upper": false, "hideDuring": [[27.5, 29.5]], "words": []},
  "effects": [{"type": "shake", "at": 6.9, "dur": 0.4, "intensity": 0.9}, {"type": "rgb-split", "at": 10.0, "dur": 0.3}],
  "overlays": {"progress": false, "grain": 0.1, "vignette": 0.6}
}
```

## Do / Don't
- Do open mid-scene with a strange fact and one visual motif (clock, number, object) that returns at the twist.
- Do keep the voice slower, with pauses before the twist and the last line; leave 10-15 % of runtime for the ending.
- Do reuse the hook object in the final frame so the loop is natural.
- Do hide captions while the final title says the same words.
- Don't use bright backgrounds, confetti, emojis, `pop` sounds or `ding` in a suspense story.
- Don't explain the twist or add a recap; don't end on a fade or a thank-you.
- Don't use more than 4 effects in 30 s; don't shake captions.
- Don't use real brands, people or graphic content.

## Agent checklist
1. The motif is visible and a sound plays at frame 0; no fade-in.
2. The open-loop question is clear by 3 s and the first new fact lands by 30 %.
3. A scene change or a layer change happens at least every 3-4 s even though the pace is slow.
4. The twist occurs at 70-85 % and closes the loop; the last line is a question or a reframe.
5. All layers sit inside x 80-940, y 250-1440 and above the caption band (y < 1180).
6. Captions use `minimal` (or `boxed-word`), sentence case, and are hidden where a title repeats them.
7. Background stays dark (no scene brighter than about 25 % luminance) and `vignette` 0.5-0.6.
8. At most 4 effects, one `flash`, no repeated transition twice in a row.
9. Audio: voice clear above a low mystery bed, music silent 0.4 s before the twist.
10. The ending loops into frame 0 and has no outro.

## Engine gaps
- `notification` has a fixed 940 px width, wider than the safe box (x 80-940); the example uses `card` instead. A `w` option would allow a real "incoming call" look.
- No built-in "call screen" or message-thread timer layer; `chat` has no timestamps.
- No ducked-silence or timed music dropout field in `audio.music` (the 0.4 s silence before the twist must be baked into the file).
- `quote` is 900 px wide with no width option, so long lines wrap close to the safe edge.
- No per-scene `kenBurns` for `video` backgrounds (only `image` has it) and no loop/slow-motion setting for gameplay-style clips.
