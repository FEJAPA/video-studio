---
name: Talking Head + Captions
slug: talking-head-captions
input: footage
durations: [15, 30, 45]
keywords: [talking head, face to camera, jump cut, legenda karaoke, corte seco, punch-in, rosto na câmera, creator, opinião, dica falada]
best_for: [opinion, quick tips, personal brand, explainers by the creator, "3 erros" lists, reactions to a fact]
avoid_for: [screen-only demos (use tutorial-screen), long narrative with no face (use storytime-pov), clips with bad audio that cannot be cleaned]
caption_preset: karaoke-pop
music_mood: upbeat
pairs_with: [tutorial-screen, storytime-pov]
---

# Talking Head + Captions

> The viewer sees one person talking straight to camera, but the picture never sits still for more than 3 s: silences are cut, every key sentence gets a punch-in, a keyword pops in big type, and a cutaway card covers the face when the point is easier to show than to say. Retention comes from rhythm: a visible change every 2-3 s while the voice never stops.

## When to use
- The user supplies a face-to-camera clip (phone, 1080x1920 or 4K landscape cropped to vertical) and the value is the person's voice, opinion or personality.
- The topic is 1 idea or a list of up to 3 points that the creator can say in 25-35 s.
- Pick another format when: the value is on a screen (tutorial-screen), there is no footage at all (any "none" format), or the story needs scenes the speaker cannot film (storytime-pov).

## Structure
Footage is a single take; the director builds the edit from the transcript with word timings.

| Beat | 15 s | 30 s | 45 s | Purpose | On screen | Voice / caption |
|---|---|---|---|---|---|---|
| Hook | 0.0-2.0 | 0.0-3.0 | 0.0-3.0 | Claim, number or callout (hooks-retention formulas 1, 2, 4, 13) | Face already talking at frame 0 (no fade-in), hook title 90-110 px with the keyword in accent, first punch-in at 1.2-1.5 s | Spoken hook 7-10 words |
| Promise + open loop | 2.0-5.0 | 3.0-7.0 | 3.0-9.0 | Say how many points and plant "the last one is the best" | Jump cut to a different framing (wide 1.00 <-> punch 1.12), badge "3 detalhes", emoji accent | 1 sentence |
| Point 1 | 5.0-9.0 | 7.0-12.0 | 9.0-17.0 | Smallest point, first micro-payoff by 25-30 % | Cutaway card/image for 2-3 s, then back to the face | Keyword on screen = one word |
| Point 2 | - | 12.0-17.0 | 17.0-27.0 | Visual demo | Cutaway `split`/`video`/`image`, label pill | Number or contrast |
| Re-hook | - | - | 27.0-30.0 | "Mas aqui vem o problema" | Zoom-punch transition + shake, new framing | Short pause 0.4 s then the line |
| Point 3 / payoff | 9.0-12.5 | 17.0-23.0 | 30.0-40.0 | Closes the loop | Big counter or title, punch 1.18, impact sound | Biggest claim |
| CTA + loop | 12.5-15.0 | 23.0-28.0 | 40.0-45.0 | One save/comment CTA, last words lead back into the hook | `cta` layer at the top of the safe box, face below | Question or "salva" |

First 1 s: the face is already mid-sentence, hook title slams in at 0.1 s, a 0.35 s shake lands on the first stressed word. By 3 s the promise is complete and the framing has changed once.

## Visual recipe
- **Background (real footage):** `{"type":"video","src":"footage.mp4","fit":"cover","volume":1,"zooms":[{"at":1.4,"dur":1.4,"scale":1.15,"x":540,"y":620}]}`. `zooms[].at` is scene-relative; put the origin (`x`,`y` px) on the eyes (about 33-38 % from the top: y 620-720). Split the single take into several scenes by re-using the same `src` with a different `trimStart` for each jump cut (silence removed). Keep the face eyes between y 350 and 1000.
- **Example in this folder:** no footage, so the face is simulated with `spotlight` (#08090F with light #3B4BFF55) plus a `shape ring` 520 px and an `icon user` 330 px at y 780. Cutaways use `gradient` backgrounds with `card`, `split`, `counter`. The engine `zoom` effect stands in for `zooms`.
- **Punch-in rhythm:** alternate base 1.00 and punch 1.10-1.18 per sentence; at most 1 punch per 2-3 s; never above 1.3. `zooms` scale 1.12-1.18 (real) or `effects.zoom` 1.08-1.12 (simulated), dur 1.2-1.8 s.
- **Layers by purpose:** `title` for the hook and for 1-word keyword slams (Anton, 100-170 px, `highlight` the one key word); `badge` for counters like "Detalhe 2/3" (38 px, y 330); `emoji` accents 150 px at x 790-800, y 560, rotate +/-10, `at` 1.2-1.5 s, max 1 per 2 s, never over the face; `card`/`split`/`counter` or `image`/`video` (w 860, radius 36, y 640-830) as b-roll cutaways; `cta` y 390-420 at the end.
- **Transitions:** `cut` for jump cuts inside the same take (most of them); `whip-left` into a cutaway; `zoom-punch` at the re-hook/payoff; `flash` once into the CTA. At most 1 transition effect per 4 s.
- **Theme:** bg #08090F, fg #FFFFFF, accent #FFE14D, accent2 #FF4D8D, muted #A6A6B3; fontDisplay Anton, captionFont Montserrat, font Inter. `grade`: `warm` for lifestyle, `vivid` for tech/finance, `none` if the footage is already graded.
- **Overlays:** `progress` top, color accent; `grain` 0.05; `vignette` 0.3 (hides uneven room lighting).
- **Layout inside x 80-940, y 250-1440:** hook title y 360-380; badge y 330; face/eyes y 350-1000; captions y 1200; cutaway card y 820.

## Captions
- Preset `karaoke-pop`, `y` 1200, `size` 84, `maxWords` 3 (4 for fast talkers; never more than 5), `upper` default.
- `keywords`: 3-6 lowercase words that match the on-screen keyword titles (here `amador`, `áudio`, `luz`, `silêncio`); they take accent2 when not active. Also mark `emph: true` on the 1 word per chunk the creator stresses.
- The captions carry the whole sentence; titles carry one word. Do not hide captions while a 1-word title is up. Hide captions (`hideDuring`) only while a `cta` or a counter says the full sentence.
- Never put a cutaway card in y 1000-1300; the card sits at y 640-830 and ends before y 1000.

## Sound
- Voice is the footage audio, cleaned: high-pass 80 Hz, loudness about -14 LUFS, silence cut at -32 dB for gaps over 0.35 s (fast niches) or 0.5 s (calm). Padding 80 ms before and 120 ms after each word run; keep 0.25 s breaths at sentence ends.
- Music `upbeat`, 100-110 BPM, volume 0.10-0.14 with `duck` 0.35 under the voice; cut on beat 1 of bars. `fadeOut` 0.3 or loop-cut, no long fade.
- SFX: `swoosh-up` on each punch-in (quiet), `whoosh` on `whip-left`, `pop` on emoji/badge (max 1 per 2 s, none on caption words), `impact` on hook shake and payoff, `ding` on the counter landing, `riser` 1.2 s before the payoff if there is a re-hook.
- Voice style: 3.0-3.3 words/s, energetic, first word on frame 0-3.

## Script recipe
- Hook formulas that fit: contrarian claim (1), specific number + result (2), mistake callout (4), list promise with a twist (13), call out the audience (10). 7-10 spoken words, topic named in the first 4 words.
- Beats: hook > count the points > point 1 (shortest) > point 2 (demo) > point 3 (biggest, closes the loop) > one CTA question > last words lead into the hook.
- Word budget (creator voice 3.0 wps, 3 s pauses): 15 s about 36-42 words, 30 s about 75-85 PT / 80-90 EN, 45 s about 115-130. Write at 85-90 % of max.
- One idea per sentence; verbs first; "você" and "pra"; no "Oi pessoal".

**PT-BR, 30 s, about 63 words (example timeline)**

| Time | Voice | On screen |
|---|---|---|
| 0.0-3.0 | "Seu vídeo parece amador por causa de três detalhes." | Hook title, shake, punch 1.10 on "amador" |
| 3.2-7.0 | "O último você corrige em dez segundos, sem gastar nada." | Badge "3 detalhes", emoji clock, jump cut |
| 7.0-12.0 | "Primeiro: áudio. Grave perto do microfone e longe do eco." | Cutaway title ÁUDIO + card |
| 12.0-17.0 | "Segundo: luz. Fique de frente pra janela, nunca de costas." | Cutaway title LUZ + split contraluz/luz de frente |
| 17.0-22.8 | "Terceiro: corte o silêncio. Pausa maior que meio segundo faz o vídeo parecer lento." | Face + title kinetic + scissors, then counter 0,4 s |
| 22.8-27.8 | "Salva pra gravar o próximo. Qual desses você ainda erra?" | Flash, cta "Salva esse vídeo" |

**English, 30 s, about 66 words**

| Time | Voice | On screen |
|---|---|---|
| 0.0-3.0 | "Your video looks amateur because of three small things." | Hook title, shake, punch-in on "amateur" |
| 3.2-7.0 | "The last one takes ten seconds to fix, and it costs nothing." | Badge "3 fixes", clock emoji, jump cut |
| 7.0-12.0 | "One: audio. Get close to the mic and away from the echo." | Cutaway title AUDIO + card |
| 12.0-17.0 | "Two: light. Face the window, never put it behind you." | Cutaway title LIGHT + split |
| 17.0-22.8 | "Three: cut the silence. A pause past half a second makes it feel slow." | Face + kinetic title, counter 0.4 s |
| 22.8-27.8 | "Save this for your next take. Which one do you still get wrong?" | Flash, cta "Save this" |

## Timeline skeleton
```json
{
  "scenes": [
    {"id": "hook", "duration": 3.2, "transitionIn": "cut",
     "background": {"type": "video", "src": "footage.mp4", "trimStart": 0, "fit": "cover",
                    "zooms": [{"at": 1.4, "dur": 1.4, "scale": 1.15, "x": 540, "y": 620}]},
     "layers": [{"type": "title", "text": "HOOK WITH ONE KEYWORD", "highlight": ["keyword"], "size": 104, "y": 370}]},
    {"id": "cut-2", "duration": 3.8, "transitionIn": "cut",
     "background": {"type": "video", "src": "footage.mp4", "trimStart": 3.3, "zooms": [{"at": 1.0, "scale": 1.12}]},
     "layers": [{"type": "badge", "text": "3 detalhes", "y": 330}]},
    {"id": "broll-1", "duration": 5, "transitionIn": "whip-left",
     "background": {"type": "gradient", "colors": ["#08090F", "#14204D"]},
     "layers": [{"type": "image", "src": "broll1.jpg", "w": 860, "h": 560, "y": 700}]}
  ],
  "captions": {"preset": "karaoke-pop", "y": 1200, "maxWords": 3, "keywords": ["amador"], "words": []},
  "overlays": {"progress": true, "grain": 0.05, "vignette": 0.3}
}
```
In the real timeline `captions.src` points to the transcript `captions.json`; the cutaway scenes keep the footage audio by repeating the speaker `src` as a muted-visual background (`dim`) or by using the voice track (`audio.voice`).

## Do / Don't
- Do change framing at every sentence (1.00 / 1.12 / 1.18); do cut any silence over 0.35-0.5 s; do cover visible jumps with a punch-in or cutaway.
- Do keep exactly one on-screen keyword per beat and one emphasis word per caption chunk.
- Do keep eyes in y 350-1000 and captions in y 1000-1300 so they never cover the mouth.
- Do end on a line that leads into the first frame.
- Don't hold the same framing longer than 3 s; don't use more than 3 consecutive same-framing cuts.
- Don't put an emoji over the face or more than 1 per 2 s; don't use sound on every caption word.
- Don't cut inside a word; don't remove breaths below 0.25 s (robotic).
- Don't open with "Oi, pessoal" or a logo.

## Agent checklist
1. Frame 0 shows the speaker mid-sentence with the hook title already visible.
2. The promise is stated and the framing has changed at least once by 3 s.
3. No framing lasts longer than 3 s; at least 10 visible changes in 30 s.
4. Every spoken line is captioned, 3 words per chunk, active word in accent, in y 1000-1300.
5. Face eyes in y 350-1000; no layer covers the mouth.
6. First micro-payoff by 30 % and main payoff at 70-85 %.
7. Exactly one CTA in the last 25 %, as a question or save prompt.
8. All text inside x 80-940, y 250-1440; hook title at most 7 words.
9. Music ducked, voice about -14 LUFS, SFX at most 1 per 0.6 s.
10. The last line or visual loops into frame 0.

## Engine gaps
- `effects.zoom` scales the whole frame (captions included) and has no origin; only `background.video.zooms` zooms the footage alone with an x/y origin. A flag such as `effects.zoom.target: "background"` would let the simulated example behave like the real one.
- No automatic silence-cut or word-timing step in the engine (the director must split scenes by hand with `trimStart` and supply `captions.words`).
- `video` layer has no `fit` or `zooms`; b-roll clips cannot get a Ken Burns.
- No per-word emoji/icon accent tied to caption timing (emoji layers must be timed by hand).
