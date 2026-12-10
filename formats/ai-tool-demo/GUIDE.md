---
name: AI Tool Demo
slug: ai-tool-demo
input: none            # works from text only; optional screen footage for the "proof" beat
durations: [15, 30, 45]
keywords: [ia, prompt, chatgpt-style, ferramenta de ia, truque, automação, produtividade, ai tool, prompt trick, workflow, demo, tutorial de ia]
best_for: [one AI tool or prompt that produces a visible result, productivity hacks, "do X in N seconds" claims, prompt libraries, workflow automation, tech and dev audiences]
avoid_for: [opinion or news about AI without a concrete output, tools that need a long setup, emotional storytelling, anything where the result cannot be shown in one screen]
caption_preset: neon
music_mood: tech
pairs_with: [tutorial-screen, top-list, myth-vs-fact, fact-bomb]
---

# AI Tool Demo

> The viewer sees the finished result in the first second, then watches the exact prompt type itself, the AI answer in a chat, the output revealed, and a three-step recipe they can copy. Retention comes from result-first (the payoff is promised visually at frame 0) and from the typing/chat layers, which create tiny open loops: "what will it answer?".

## When to use

- You have one tool or prompt with a result that fits on one screen (a table, a plan, a rewritten text, a summary, an image prompt).
- The claim is measurable: "9 seconds", "40 lines", "3 clicks". A number in the hook doubles the click-through.
- Audience is productivity, creators, devs, students, small business.
- Pick `tutorial-screen` instead when the value is the sequence of clicks in a real app (it needs footage). Pick `top-list` for "5 AI tools" roundups. Pick `myth-vs-fact` for "AI can't do X" corrections.
- If the output is long (more than about 4 lines), do not type it: show a 3-item `list` of the best lines and say "the rest is in the pinned comment".

## Structure

Scene = one engine scene. Windows are scene times; the voice runs at 2.6-3.0 words/s.

**15 s (about 38-42 words)**

| Beat | Time | Purpose | On screen | Voice / caption |
|---|---|---|---|---|
| Hook | 0.0-2.8 | Result first. By 1 s the result card is on screen; by 3 s the promise ("N in 9 s") is complete | `title` (y 440, 112 px, accent on the number) + `card` with emoji and the result (y 880) | Claim with number, 9-12 words |
| Prompt | 2.8-6.5 | Show the trick | `badge` "O prompt" (y 330) + `prompt` (y 760, cps 28) | "Cola as notas e pede X." |
| Reveal | 6.5-11.5 | Output | `list` check (y 740, size 54) or `chat` (y 740) | Read the 2-3 key outputs |
| CTA | 11.5-15.0 | One save CTA + loop | `title` (the hook number) + `cta` (y 800) | "Salva e testa hoje." |

**30 s (about 70-80 words)** - the reference cut; `example/timeline.json` is this structure at 25 s with a fast voice.

| Beat | Time | Purpose | On screen | Voice / caption |
|---|---|---|---|---|
| Hook | 0.0-3.4 | Result first, no intro. 1 s: card visible. 3 s: number + promise stated | `title` + `card` (as above), `grid` background, effect `rgb-split` 0-0.3 | Hook formula 6 (result first) or 2 (number + result) |
| Setup + prompt | 3.4-7.6 | The one trick, typed live | `badge` + `prompt` with `response`, `spotlight` background (violet light) | "O truque é um prompt só." |
| Chat exchange | 7.6-12.6 | Proof it is a real conversation; micro-payoff | `chat` stagger 1.5 s: `me` message, 2 `ai` replies (typing dots show before each `ai`) | Explain what the AI did |
| Output reveal | 12.6-17.0 | Main payoff, closes the loop opened by the hook | `list` style `check`, 3 rows, stagger 0.7 s; transition `flash` + effect `flash` (accent, 0.15 s) | Name the 3 outputs |
| Steps | 17.0-22.0 | How to copy it | `title` "Faça em 3 passos" + `list` style `number` size 68, stagger 1.1 s | "Um, dois, três" |
| CTA + loop | 22.0-25.2 | One CTA; hook number again for the loop | `title` big number in accent (y 470) + `cta` "Salva pra testar" | Last words flow into hook line |

**45-60 s (about 115-140 words)** - same beats, add (a) a second prompt iteration ("agora peça mais curto") as a second `prompt` or `chat` scene at 17-24 s, (b) a re-hook at 22-26 s ("Mas o prompt ruim dá isso:" with `split` or `versus` bad vs good), (c) steps as 4 items. Visual reset every 10-12 s.

## Visual recipe

- Theme: `bg #07090F`, `fg #FFFFFF`, `accent #39FFB6` (neon mint), `accent2 #7C5CFF` (violet), `muted #8B93A7`, `font` and `fontDisplay` = Space Grotesk, `captionFont` = JetBrains Mono. `grade none`. Keep two accents only (mint = result/active, violet = user/prompt).
- Backgrounds: `grid` (lineColor `rgba(57,255,182,0.08)`, size 90, glow `#39FFB633`) for result and steps scenes; `spotlight` (light `#7C5CFF44`) behind the prompt; `gradient` `[#07090F, #1B1048]` for the CTA. Alternate grid and spotlight so consecutive scenes look different.
- Layers by engine name: `title` (upper false, Space Grotesk 104-150 px), `card` (emoji + result), `badge` (mint on dark text, label above the main layer at y 330), `prompt`, `chat`, `list` (check/number), `cta`.
- Placement in the universal safe box (x 80-940, y 250-1440): badges y 330; main component y 740-800 (prompt width 940, chat width 900, list width 880); nothing below y 1000 except captions (y 1190) so the lower third stays clean.
- Transitions: `zoom-punch` into the prompt, `whip-left` into the chat, `flash` into the result, `slide-left` into steps, `zoom-punch` into the CTA. Max 3 distinct types per video; `cut` for scene 1.
- Effects: `rgb-split` 0-0.3 s at the start (tech-only glitch, the one place it fits), one `flash` accent at the reveal. Overlays: `progress` mint at top, `grain` 0.05, `vignette` 0.35.
- Screen footage option (input both): replace the `prompt` scene with `video` background `fit: contain`, `zooms` punch-in (scale 1.15) on the field being typed; keep the `badge` and captions.

## Captions

- Preset `neon` (white text with mint glow) in JetBrains Mono, `size 64`, `y 1190`, `maxWords 3`, `upper false`, `activeColor #39FFB6`. Mono + glow reads as terminal without extra layers.
- `keywords` are not needed with `neon`; the glow marks the active word. If you switch to `keyword-pop`, key words are the numbers and tool names.
- Hide captions (`hideDuring`) only if a layer prints the same sentence at the same time (rare here, because the layers show data and the voice explains it).
- Captions never overlap the `prompt` response (it ends at y ~1010).

## Sound

- Music: `tech`, 100-120 BPM, low synth pulse; 14 dB under voice, `duck` on, `fadeOut` 0.5 s only if not looping.
- SFX (scripts/sfx.py names): `impact` at 0.0 (hook), `typing` under the prompt typing (starts with the layer, volume 0.5), `swipe` into the chat, `notify` on each `ai` reply, `riser` 0.8 s before the reveal then `ding` on the reveal, `pop` on each list row (sparingly: only the first and last), `whoosh` on transitions (max 3), `ding` on the CTA. No SFX on every caption.
- Voice: confident, quick, 2.8-3.0 words/s (fast creator), flat-friendly tone, no vocal fry; pause 0.5 s before the reveal.

## Script recipe

- Hook formulas: 6 (result first), 2 (number + result), 4 (mistake callout: "Você usa a IA errado"), 13 (list promise). The hook must name the result and the number, not the tool.
- Beat rules: one tool, one prompt, one output. Prompt text on screen under 55 characters (two lines at most). The AI reply in the chat is 3-8 words per bubble. Output rows under 28 characters.
- Words: 38-42 for 15 s, 70-80 for 30 s, 115-140 for 60 s (references/scriptwriting.md).
- Never name a real product on screen unless the user owns the right to; use "a IA" or a neutral tool name.
- CTA: save ("salva pra testar") or comment keyword ("comenta PROMPT que eu mando"), one only.

**Example PT-BR (about 76 words, 25 s fast voice; about 29 s at natural pace)**

| Time | VO | On screen |
|---|---|---|
| 0.0-3.4 | "Uma reunião de uma hora virou um plano de ação em nove segundos." | Title "Reunião de 1h em 9 segundos" + result card |
| 3.4-7.6 | "O truque é um prompt só. Cola as notas e pede tarefa com dono e prazo." | Prompt types, response |
| 7.6-12.6 | "A IA lê tudo, separa quem faz o quê e já põe a data." | Chat with typing dots |
| 12.6-17.0 | "Saiu pronto: Ana revisa, Beto fecha o preço, Cris avisa o cliente." | 3 check rows |
| 17.0-22.0 | "Um: cola as notas. Dois: pede dono e prazo. Três: copia pro app." | 3 numbered steps |
| 22.0-25.2 | "Salva esse vídeo e testa na sua próxima reunião." | "9 segundos" + CTA; loops into the hook |

**Example English (about 78 words, 28 s)**

| Time | VO | On screen |
|---|---|---|
| 0.0-3.2 | "This hour-long meeting just became an action plan in nine seconds." | Title "1-hour meeting in 9 seconds" + card |
| 3.2-7.6 | "The trick is one prompt. Paste your notes and ask for tasks with an owner and a deadline." | Prompt types |
| 7.6-12.4 | "The AI reads everything, splits who does what, and adds the dates." | Chat |
| 12.4-17.0 | "Done: Ana edits the copy, Ben locks the price, Chloe warns the client." | 3 check rows |
| 17.0-22.5 | "One: paste the notes. Two: ask for owner and deadline. Three: copy it into your app." | 3 steps |
| 22.5-28.0 | "Save this and try it in your next meeting." | "9 seconds" + CTA |

## Timeline skeleton

```json
{
  "theme": {"bg": "#07090F", "accent": "#39FFB6", "accent2": "#7C5CFF", "font": "Space Grotesk", "fontDisplay": "Space Grotesk", "captionFont": "JetBrains Mono"},
  "scenes": [
    {"id": "hook", "duration": 3.4, "background": {"type": "grid", "glow": "#39FFB633"},
     "layers": [{"type": "title", "text": "<RESULT in N s>", "highlight": ["N"], "size": 112, "y": 440, "upper": false},
                {"type": "card", "emoji": "✅", "title": "<output name>", "body": "<3 facts>", "w": 900, "y": 880, "at": 0.5, "anim": "slide-up"}]},
    {"id": "prompt", "duration": 4.2, "transitionIn": "zoom-punch", "background": {"type": "spotlight", "light": "#7C5CFF44"},
     "layers": [{"type": "badge", "text": "O prompt", "y": 330, "color": "#39FFB6", "textColor": "#07090F"},
                {"type": "prompt", "text": "<prompt under 55 chars>", "response": "<short reply>", "cps": 28, "y": 760, "at": 0.2}]},
    {"id": "chat", "duration": 5, "transitionIn": "whip-left", "layers": [{"type": "chat", "stagger": 1.5, "y": 740, "messages": [{"from": "me", "text": "..."}, {"from": "ai", "text": "..."}]}]},
    {"id": "result", "duration": 4.4, "transitionIn": "flash", "layers": [{"type": "list", "style": "check", "size": 54, "y": 740, "items": ["...", "...", "..."]}]},
    {"id": "steps", "duration": 5, "layers": [{"type": "list", "style": "number", "size": 68, "y": 800, "items": ["...", "...", "..."]}]},
    {"id": "cta", "duration": 3.2, "layers": [{"type": "cta", "text": "Salva pra testar", "icon": "bolt", "y": 800}]}
  ],
  "captions": {"preset": "neon", "y": 1190, "size": 64, "upper": false, "activeColor": "#39FFB6"}
}
```

## Do / Don't

- Do show the finished result at 0.0 s (frame 0 has the card or title; never fade in).
- Do keep the prompt under 55 characters; viewers copy what they can read in 2 s.
- Do reveal the output with `flash` + `ding` and hold it 3-4 s.
- Do use real, specific numbers (9 seconds, 3 tasks), not "super fast".
- Do end with the hook number again so the loop works.
- Don't open with the tool name, a logo, or "hoje vou te mostrar".
- Don't type more than one prompt on screen at a time; don't stack `prompt` and `chat` in the same scene.
- Don't use rainbow colors: mint and violet only.
- Don't put chat or prompt below y 1000: it collides with captions.
- Don't use `rgb-split` or `glitch` more than once; it is a tech seasoning, not a rhythm.

## Agent checklist

1. Frame 0 shows the result (title + card), no black or fade.
2. Hook text is 7 words or fewer and contains a number.
3. Prompt text is 55 characters or fewer and finishes typing before the scene ends (`cps` x scene seconds > characters + 12 frames for the response).
4. Chat bubbles are not clipped; each `ai` reply is 8 words or fewer.
5. The `list` rows do not wrap (28 characters max at size 54) and the 3rd row is visible by 70% of the scene.
6. Nothing sits between y 1100 and y 1300 except captions; nothing above y 250 or below y 1440.
7. Only 2 accent colors are used and every scene background differs from the previous one.
8. One CTA, in the last 3 s; the last scene repeats the hook number.
9. Stills at the end of each scene (use `--at`) show the completed state of typing, chat and lists, not a mid-animation frame.
10. Voice and captions agree word for word; the `prompt` text is not read aloud verbatim if longer than 8 words.

## Engine gaps

- `prompt` layer: no model-name chip, no multi-line code styling, response always types at 70 cps and cannot contain bold/markdown or a table.
- `chat`: bubbles are fixed 78% width and fixed font; no way to show the user's message being typed, no image/attachment bubble, no timestamp, no per-message color.
- `list`: row text does not shrink to fit; no per-row `at`, no highlight of one row; wrapped rows shift the layout.
- No phone or window frame (macOS-style window chrome) to wrap `video` screen recordings; `video` layer is only a rounded rectangle.
- No `code` block layer with syntax highlighting (prompt engineering and dev demos want it).
- Captions `neon` lacks a font-weight option (JetBrains Mono loads 400/700 only, so the caption is 700).
