# Repertoire: visual and sound catalog for video-studio

Frame: 1080x1920 (9:16), 30 fps. All durations are in frames at 30 fps (6 f = 200 ms, 15 f = 0.5 s).
Safe zone: keep text and key graphics inside x 60..1020 and y 220..1560 (top 220 px and bottom 360 px are covered by platform UI: handle, caption, buttons). Right edge x > 940 between y 900..1500 is covered by like/share buttons.

Conventions used below:
- `spring(damping, stiffness, mass)` = Remotion `spring({fps:30, config:{damping, stiffness, mass}})`. Presets used everywhere:
  - SNAP = `{damping:20, stiffness:220, mass:0.6}` (settles ~8-10 f, no visible overshoot)
  - POP = `{damping:11, stiffness:240, mass:0.6}` (overshoot ~8%, settles ~14 f)
  - BOUNCE = `{damping:8, stiffness:180, mass:0.7}` (overshoot ~18%, settles ~22 f)
  - SOFT = `{damping:200}` (no bounce, ~25 f, for fades/slides that must look calm)
  Verify settle time with `measureSpring()` before locking a preset.
- Cubic-bezier names: EASE_OUT = (0.16,1,0.3,1) (expo-out feel), EASE_IN_OUT = (0.65,0,0.35,1), EASE_IN = (0.7,0,0.84,0), BACK_OUT = (0.34,1.56,0.64,1). Use `Easing.bezier(...)` with `interpolate`, always with `extrapolateLeft/Right: 'clamp'`.
- Palette tokens are suggestions; the director may override with brand colors. Keep contrast of text vs. background at least 4.5:1.
- Fonts: only free Google Fonts (OFL): Montserrat (800/900), Poppins (700/800), Inter (800/900), Bebas Neue, Anton, Archivo Black, Oswald (700), Space Grotesk (700), DM Sans (800), Bricolage Grotesque (800), Permanent Marker (marker accent), JetBrains Mono (code/typewriter). Load through `@remotion/google-fonts` and wait for load before render.

---

## 1. Caption styles

General rules (all styles): center-bottom placement is outdated; place captions around y = 1100..1250 (about 60% from top), inside the safe zone, never over the speaker's mouth if the face is centered (move to y ~1300 or up to y ~420 then). Max 2 lines. Chunk by speech rhythm, not by character count: break at commas, after verbs, before conjunctions. Each chunk must stay on screen at least 8 f (270 ms) and end no later than the word end + 3 f. Uppercase for impact fonts (Anton, Bebas, Montserrat 900); sentence case for Inter/DM Sans in calm niches. Emphasis words (numbers, negations, nouns that carry the claim, verbs of action) get the highlight color; limit to 1 highlight word per chunk and at most ~30% of chunks.

### 1.1 Karaoke word highlight (default, safe choice)
- Look: 3-4 words per chunk (max 24 characters per line), Montserrat 900, 84 px, line-height 1.05, uppercase, letter-spacing 0.5 px, white `#FFFFFF`.
- Active word: color `#FFE600` (or brand accent), spoken words stay white, upcoming words white at 100% (do not dim; dimmed future words read as low-quality). Switch color on the first frame of the word's audio start (use word timestamps; offset -2 f so the eye leads the sound).
- Stroke/shadow: `-webkit-text-stroke: 10px #000` with `paint-order: stroke fill`, plus `text-shadow: 0 6px 0 #000000cc`. Stroke width 8 px at 72 px size.
- Entry: whole chunk scale 0.92 -> 1 + opacity 0 -> 1 in 5 f with EASE_OUT; active word scale 1.0 -> 1.08 over 4 f (POP) and back to 1.0 when the next word starts.
- Use when: any speech video, tutorials, talking head, voice-over over stock footage. Do not use: when speech is slower than ~1.2 words/s (use two-line punch) or for music-only videos.

### 1.2 Keyword color pop
- Look: same base as 1.1 but the highlight color is assigned semantically: money/positive `#3DDC84`, warning/negative `#FF4D4D`, brand/emphasis `#FFE600`, tech `#4DA3FF`. Words are white until they are spoken, then the keyword stays colored until the chunk ends.
- Keyword entry: scale 1 -> 1.18 -> 1 over 8 f (POP), plus 2 px upward nudge. Non-keywords just fade in 3 f.
- Chunk: 2-4 words, 78 px, stroke 8 px black.
- Use when: persuasive/educational content with clear key terms. Do not use: if more than 1 in 3 chunks would be colored (looks like noise); never use red/green as the only distinction (add the word meaning in text/emoji).

### 1.3 Boxed / pill active word
- Look: chunk of 3-5 words in white 76 px DM Sans 800 over no background; the active word sits on a rounded rectangle (radius 18 px, padding 8 px 22 px) filled `#7C3AED` (violet) or `#FFE600` with dark text `#111111` when yellow.
- Box moves between words: animate x/width with SNAP spring (8-10 f) so it slides rather than jumps; or hard-swap per word at 0 f for a "stamp" feel.
- Shadow: `box-shadow: 0 10px 0 rgba(0,0,0,0.35)`.
- Use when: clean/modern brands, SaaS, productivity, finance. Do not use: with 4 px thin fonts or long words (>12 chars) because box width jitters.

### 1.4 Bounce-in word-by-word (accumulating)
- Look: words appear one at a time and stay (chunk builds up to 5-6 words, then clears all at once). Poppins 800, 80 px, white with black stroke 8 px, last word in accent.
- Entry per word: translateY +36 px -> 0 and scale 0.6 -> 1 with BOUNCE spring, opacity 0 -> 1 in 3 f. Clear: opacity 1 -> 0 in 3 f.
- Use when: energetic, comedic, storytelling, kid/family tone. Do not use: for fast speech (>3.5 words/s): animation would not settle before next word; fall back to 1.1.

### 1.5 Typewriter / terminal
- Look: JetBrains Mono 700, 64 px, color `#E6EDF3` on semi-opaque panel `#0D1117E6` radius 24 px padding 28 px, caret `#3DDC84` blinking every 15 f.
- Reveal: one character every 1 f (30 chars/s) or sync to word timing; no per-char easing. Hold complete text for >= 20 f.
- Use when: code, dev, AI, hacker, "reading a message" content, system prompt reveals. Do not use for emotional or fast-paced storytelling.

### 1.6 Two-line punch (hook / emphasis captions)
- Look: line 1 small (56 px, Inter 800, white 90%), line 2 huge (130-160 px, Anton or Bebas Neue, uppercase, `#FFE600`, stroke 12 px black). Whole block 1-4 words, centered at y ~ 1000.
- Entry: line 2 slams: scale 1.6 -> 1 in 6 f with EASE_OUT, opacity 0 -> 1 in 2 f; line 1 slides down 24 px -> 0 in 8 f. Optional 4 px shake for 6 f on impact.
- Hold 20-45 f. Use when: the key line of a sentence, a punchline, a stat. Do not use for every chunk: max 3-4 per 30 s.

### 1.7 Emoji-accented captions
- Look: 1.1 or 1.2 base, with one emoji (Noto Color Emoji, 90 px) placed after the key noun/verb. Emoji must be semantically tied to the word (money -> coin, idea -> bulb).
- Entry: emoji scale 0 -> 1 with POP spring starting on the word, then idle wobble rotation +/-6 deg over 24 f (sin). Max 1 emoji per chunk, max 40% of chunks.
- Use when: lifestyle, humor, casual tips. Do not use: serious/finance/health/legal topics, or when the emoji repeats the same glyph (cheap).

### 1.8 Soft sentence subtitle (calm, premium)
- Look: full phrase, 2 lines max, Inter 700, 56 px, white, no stroke, bottom gradient scrim `linear-gradient(transparent, #000000B0)` 520 px tall, or a pill background `#000000A6` radius 28 px padding 18 px 30 px. Sentence case. Fade 4 f in / 4 f out.
- Use when: documentary, interview, calm educational or premium brand. Do not use for hook-driven viral content (retention is lower than word-level styles).

---

## 2. Text animations and titles

### 2.1 Hook title slam
- Hook line in the first 0-45 f. Anton 150 px, uppercase, white with `#FF3B30` or `#FFE600` key word, stroke 12 px black, centered y ~ 760, max 3 lines of <= 12 chars.
- Motion: scale 2.2 -> 1 over 6 f EASE_OUT; opacity 1 from frame 0 (no fade: first frame must already have text for thumbnails/autoplay); screen shake 10 px decaying over 8 f; hold 45-75 f; exit scale 1 -> 0.9 and opacity -> 0 in 6 f or let it hand off to captions.
- Pair with bass hit + whoosh (section 7). Use when: first frame of nearly every video. Do not use mid-video more than twice.

### 2.2 Kinetic typography (word stack)
- Words stack vertically, each word a different size (90..180 px) in a Montserrat 900 / Anton mix, aligned left at x = 90 or centered. Each word enters 4-6 f after the previous, from the side it points to: translateX +/-120 -> 0 over 8 f (SNAP), opacity 0 -> 1 in 3 f.
- Emphasized word: scale 1.15, color accent, underline wipe (2.5). Hold 20 f after last word, exit all at once: translateY 0 -> -60 and opacity -> 0 in 6 f.
- Use when: manifesto, list intro, no-footage videos (pair with backgrounds in section 6). Do not use over footage with a face in the center.

### 2.3 Counter roll-up
- Number counts from 0 (or from old value) to target over 36-54 f using EASE_OUT (0.16,1,0.3,1); display with `Math.round`, tabular figures (`font-variant-numeric: tabular-nums`), thousands separator, suffix/prefix (%, $, x) static. Size 200 px Space Grotesk 700 or Anton, color accent.
- On finish: scale 1 -> 1.1 -> 1 over 8 f (POP) and a ding/tick (7.5). For money, wait 6 f after the finish before showing the label (44 px Inter 600, 80% white).
- Use when: stats, results, "from X to Y", revenue, followers. Do not use: for values that are not credible; only animate real data.

### 2.4 Strike-through reveal (wrong -> right)
- Show wrong text (Montserrat 800, 90 px, `#FFFFFF`), a line grows left to right across it over 8 f (EASE_IN_OUT), 10 px thick, `#FF3B30`, text opacity drops to 45% at the end; 6 f later the right text slides in below (translateY +30 -> 0, 10 f SNAP) in `#3DDC84`.
- Use when: myths vs facts, "stop saying X, say Y", before/after wording. Do not use if the contrast is not literal.

### 2.5 Highlight marker sweep
- A rectangle behind a word/phrase in `#FFE600` (or `#FF5CAA`), height 0.62 x font-size, skewed -3 deg, wipes from left to right via `clip-path: inset(0 100% 0 0)` -> `inset(0 0 0 0)` over 10 f EASE_OUT, starting 2 f before the spoken word. Text switches to `#111111` when the marker covers it (via color transition across 4 f).
- Use when: a key phrase in a title or an on-screen sentence. Do not stack more than 1 marker on screen.

### 2.6 Masked line reveal
- Each line of a title sits in an `overflow:hidden` container; text translateY 110% -> 0 over 12 f EASE_OUT, lines staggered by 4 f. Inter/Bricolage Grotesque 800, 96 px.
- Use when: calm, premium, editorial titles and chapter cards. Exit with the reverse in 8 f.

### 2.7 Glitch text
- RGB split: three copies (`#FF004D`, `#00E5FF`, white) with x offsets +/-8 px for 4-8 f, `clip-path` horizontal slices jittering by 12 px on frames 0,2,4. Settle in 10 f total.
- Use when: tech, gaming, cyber, "error" moments. Do not use for friendly or wellness topics; max 2 per video.

### 2.8 Typed-then-deleted correction (mid-sentence swap)
- Type phrase at 30 cps, hold 12 f, backspace at 60 cps, type the new one. Caret blink 15 f.
- Use when: humor, "I mean..." beats, search-box style hooks ("how to ..."). Searchbar variant: rounded pill 900x120 px `#FFFFFF`, text `#202124` 44 px.

---

## 3. Transitions

Overall rules: transitions are punctuation, not decoration. Cut on action or on a spoken beat; target 1 transition per 3-6 s for visually driven videos, and for talking heads use hard cuts + zoom punches instead. Never repeat the same transition more than twice in a row. Total video should use at most 3 different transition types. Default is a hard cut (0 f). In Remotion use `<TransitionSeries>` with `linearTiming`/`springTiming` for presentations; for overlaps remember the sequence length shrinks by the transition duration.

### 3.1 Zoom punch cut
- Outgoing last 5 f: scale 1 -> 1.25 (EASE_IN), incoming first 5 f: scale 1.25 -> 1 (EASE_OUT). Add 6 px blur on peak (frames 4-6). Total 10 f, hard cut at the midpoint. Pair with whoosh 7.1 short.
- Use when: topic change inside a talking head, on a beat. Frequency: every 4-8 s max. Do not use between two similar shots of the same face (it feels like a repeat).

### 3.2 Whip pan (directional blur slide)
- Both clips translate horizontally by 1080 px over 10 f with EASE_IN_OUT (0.65,0,0.35,1); `filter: blur(0 -> 28px -> 0)` horizontally (use directional blur through SVG `feGaussianBlur stdDeviation="28 0"`), cut at frame 5. Scale 1.06 during the move to hide edges.
- Use when: scene changes, location/step changes, B-roll hand-offs. Frequency: <= 1 per 5 s. Do not use for continuous screen recordings where it hides the UI.

### 3.3 Glitch transition
- 8 f: frames 0-2 RGB split 10 px, 3-5 slice displacement (4 horizontal bars shifted 40..120 px), a hard cut at frame 4, 6-8 settle. Add 15% noise overlay for the duration.
- Use when: tech/gaming/"plot twist" beats. Frequency: <= 2 per video. Do not use in lifestyle/wellness.

### 3.4 Flash (white or color)
- Overlay solid `#FFFFFF` opacity 0 -> 0.9 in 2 f, cut at frame 2, 0.9 -> 0 in 6 f EASE_OUT (8 f total). Color variant: brand color at 0.85.
- Use when: reveal moments, product shows, bass-hit beats, impact. Frequency: <= 3 per 30 s. Do not use for photosensitive content with repeated flashes (never more than 3 flashes per second).

### 3.5 Slide / push
- Incoming slides from the right (or bottom) 1080 (or 1920) px over 12 f, outgoing pushes 40% of the distance (parallax), curve EASE_OUT or SOFT spring, 12 f. Shadow on the incoming edge `0 0 60px #00000066`.
- Use when: lists (item 1, 2, 3), steps, swipe-like storytelling. Direction must stay consistent for the same sequence. Do not mix with whip pan in the same scene.

### 3.6 Shape wipe (circle / diagonal)
- Circle reveal: `clip-path: circle(r at cx cy)` where r goes 0 -> 1500 px over 14 f EASE_IN_OUT, center at the subject or the last tap point (`transitionFrom: {x, y}` in the scene). Diagonal bar: a 140 px band in accent color sweeps across at 45 deg over 12 f and reveals the next clip behind it (the band covers the cut at frame 6).
- Use when: before/after, chapter changes, brand-colored moments. Frequency: <= 2 per video.

### 3.7 Match cut on beat
- Cut on the audio beat (frame snapped to nearest beat within +/-2 f) between two shots whose subject has the same position/size/motion direction (same screen x,y center within 80 px). Hard cut, 0 f. Optional 4 f zoom-in tail on the outgoing clip to hide the mismatch.
- Use when: montage, music-driven edits, hook b-roll. Do not use when shots do not align; fall back to zoom punch.

### 3.8 Blur dissolve (soft)
- Crossfade 12 f with blur 0 -> 16 -> 0 px and opacity linear; for time jumps ("later that day").
- Use when: calm/emotional pacing only. Avoid in fast videos: it reads as slow and stock-templated.

---

## 4. Camera / footage moves

### 4.1 Punch-in zoom on emphasis (talking head)
- On a key word/sentence: scale 1.0 -> 1.12 over 6 f EASE_OUT (the zoom begins 3 f before the word), hold until the sentence end, snap back with a jump cut or ease back over 8 f. Alternate base 1.0 and punch 1.12/1.18 between segments to hide jump cuts. Transform-origin on the face (eyes at ~38% from top of the crop).
- Max 1 punch per 2-3 s; never punch beyond 1.3 on 1080p source (softness). Use when: any talking head. Do not use on screen recordings (use 4.5).

### 4.2 Slow Ken Burns
- scale 1.00 -> 1.08 (or 1.12 for stills) over the whole shot, linear or EASE_IN_OUT, with a drift of 20-40 px; alternate zoom in/out and pan direction between consecutive stills. For clips shorter than 90 f use 1.05 max.
- Use when: still images, B-roll that is static, long holds. Do not use: on busy UI screens (text shimmer).

### 4.3 Impact shake
- 8-12 f; offset x,y = A * decay * noise where A = 14 px, decay = exp(-frame/4), noise from deterministic sin mix (e.g. sin(f*7.3), cos(f*9.1)); optional rotation +/-0.8 deg; scale 1.04 to hide edges. Align with the bass hit.
- Use when: hook slam, bass drop, reveal. Do not use: constant shake, more than 4 per 30 s, and not on a caption layer unless it is the hit text (keep captions stable).

### 4.4 Jump-cut silence removal norms
- Detect silence at -32 dB (adjust: noise floor + 8 dB). Remove gaps longer than 0.35 s (10 f) for fast niches, 0.5 s (15 f) for calm/educational. Keep a natural breath pause of 4-6 f at sentence ends (do not remove below 0.25 s: robotic).
- Padding: 80 ms (2-3 f) before the first word of a segment, 120 ms (3-4 f) after the last word (words trail off). Never cut inside a word; cut at the nearest zero-crossing or fade 1-2 f (30 ms) audio crossfade to avoid clicks.
- Remove filler words (um, tipo, né) only when clean; filler removal changes rhythm.
- Cover visible jumps with punch-ins (4.1), B-roll or screen inserts; avoid more than 3 consecutive same-framing cuts.

### 4.5 Screen recording focus zoom
- Zoom to the active UI region: scale 1 -> 1.6..2.2 over 10 f EASE_IN_OUT, center on the cursor/click target, hold while the action lasts, return over 10 f. Use a vignette/dimmer of 40% black on the area outside a rounded rect for focus. Cursor: 56 px arrow, click ripple 40 -> 90 px over 10 f at opacity 0.5 -> 0.
- Crop phone/desktop screens into a 1080-wide device frame (radius 40 px) on a background (section 6) with shadow `0 40px 80px #00000066`.
- Use when: tutorials, demos. Speed up idle parts 2-4x with a "2x" badge (section 5).

### 4.6 Speed ramp
- Slow 100% -> 35% over 6 f before an action peak, normal after; or 100% -> 250% for filler transitions. Use easing EASE_IN_OUT; keep audio pitch-corrected or mute.
- Use when: sports/product action, reveals. Do not use on talking-head speech.

### 4.7 Subtle handheld
- Offset <= 4 px, rotate <= 0.3 deg, noise frequency 0.7 Hz (sum of 2 sines); use on static B-roll or generated backgrounds to avoid a dead frame. Not on text.

---

## 5. Overlays and graphics

Safe zone reminder: UI panels at y 220..1560.

### 5.1 Progress bar
- Top (y = 24) or just above the bottom UI (y = 1540): height 10 px, width 960 px (x 60), radius 5 px, track `#FFFFFF33`, fill accent. Fill follows playback linearly (fill = frame/duration). Alternatives: segmented bar for step counts (gap 8 px), step indicator "2/5" pill.
- Use when: tutorials, lists, "wait for the end" retention hooks. Do not use for under 12 s videos.

### 5.2 Emoji / sticker pop
- 120-200 px, scale 0 -> 1 with POP, rotation random in [-12, 12] deg, drop shadow `0 8px 0 #00000055`, white sticker outline 8 px (via `drop-shadow` stack) for a die-cut feel. Hold 30-60 f, exit scale 1 -> 0 in 6 f or drift up 40 px while fading in 10 f. Place near speaker, never over the face. Use Noto Color Emoji (free) or SVG shapes.
- Max 1 sticker per 2 s. Do not use when the tone is serious.

### 5.3 Arrows and circle callouts
- Hand-drawn feel: SVG path with `stroke-dasharray` draw-on over 10-14 f (EASE_OUT), stroke 10 px, round caps, color `#FFE600` or `#FF3B30`, slight 1 px jitter wobble (roughness). Circle: ellipse stroke 8 px draw-on in 12 f, slight overshoot (close the loop by 12 px). Arrow head drawn 4 f after the shaft.
- Use when: pointing at UI/regions in screen recordings or images. Remove after 45-75 f. Do not use random decoration arrows.

### 5.4 Lower third
- Panel at x 60, y 1380, size up to 640x150 px, radius 20, fill `#0B0B0F` 90%, left accent bar 10 px `#FFE600`; name 48 px Inter 800 white, role 30 px Inter 500 `#FFFFFFB3`. Enter: slide from left 700 px -> 0 in 12 f EASE_OUT, text fades in at +4 f; hold 90-120 f; exit reverse 8 f.
- Use when: introducing a guest/speaker/source at 2-5 s. Do not show it for self-evident solo videos.

### 5.5 Checklist ticks
- Row height 110 px, text Inter 700 54 px; checkbox 64 px rounded square `#FFFFFF` outline 5 px; tick draws via path 8 f (EASE_OUT) with fill pop (scale 1 -> 1.15 -> 1, POP) and color `#3DDC84`; item text slides in 10 f. Rows stagger 12-18 f; tick appears when the item is said. Pair with ding (7.6).
- Use when: lists, requirements, checklists. Max 5 items visible. Cross (x, `#FF4D4D`) variant for do/don't.

### 5.6 Number badges
- Circle 120 px, fill accent, number Anton 80 px dark; scale 0 -> 1 POP; sits at left of a headline. Rank counters ("#3") rise from below with 14 f SNAP.
- Use when: ranked lists ("5 tools"), steps. Keep numbering consistent in position across items.

### 5.7 Split screen
- Vertical split: two 1080x960 panels (top/bottom), 8 px divider `#FFFFFF`; enter by each panel sliding from its edge in 10 f SNAP; or left/right 540x1920 panels for comparisons. Labels (pill 40 px) at the top of each panel.
- Use when: reaction, comparison, speaker + screen recording (talking head top, screen bottom). Do not use for more than two panels.

### 5.8 Before/after slider
- A divider line (6 px white, handle circle 80 px) sweeps from x = 0 to x = 1080 over 45 f with EASE_IN_OUT (0.65,0,0.35,1), revealing "after" via `clip-path: inset(0 0 0 X)`. Labels "BEFORE" / "AFTER" pills (44 px) at the top corners, fading as divider passes. Optional pause 10 f in the middle.
- Use when: design, edits, transformations. Both images must be the same framing.

### 5.9 CTA end card
- Last 60-90 f (2-3 s). Dim the video to 45% black, show: one-line CTA (Poppins 800 84 px, max 6 words, "Follow for part 2"), a pill button 640x140 px radius 70 in accent with 44 px label, and a handle in 44 px. Entry: elements stagger 6 f, SNAP; button idle pulse scale 1 -> 1.04 -> 1 every 30 f.
- Make the CTA specific and singular (one action); do not ask for like + comment + follow + share together. Do not put a logo plate longer than 1.5 s.

### 5.9b Time/speed and source badges
- Small pills: "2x" (56 px, radius 28), source citation (28 px, 70% opacity) bottom-left above UI at y 1480. Use when a claim needs a source or footage is sped up.

---

## 6. Backgrounds for no-footage videos

Always keep background contrast low enough for white text (luminance <= 25% behind text) and animate slowly (cycle >= 8 s) so text stays the focus. Render at the full frame, scale 1.15 to allow drift. In Remotion use CSS gradients, SVG, or `<Canvas>`; avoid heavy WebGL unless necessary (render time).

### 6.1 Animated gradient mesh
- 3-4 large radial blobs (700-1100 px, `filter: blur(120px)`) over a base color, each moving on a Lissajous path: x = cx + 220 sin(2 pi f/300 + phi), y = cy + 320 cos(2 pi f/360 + phi2). Opacity 0.85.
- Palettes: Aurora base `#0B1020`, blobs `#7C3AED`, `#2563EB`, `#06B6D4`; Sunset base `#1A0B2E`, blobs `#FF5E7E`, `#FF9A3C`, `#8B5CF6`; Mint base `#071A17`, blobs `#10B981`, `#22D3EE`, `#A3E635`.
- Use when: most explainers, quote cards, finance/tech. Do not use bright pastel blobs behind small text.

### 6.2 Grid / dots
- Grid lines 2 px `#FFFFFF14`, spacing 96 px, translate Y 0 -> 96 px per 90 f loop (seamless); dot grid: dots 5 px `#FFFFFF2E`, spacing 72 px, radial mask fades toward edges `radial-gradient(circle at 50% 45%, #000 20%, transparent 75%)`. Add a soft accent glow `radial-gradient(#7C3AED55, transparent 60%)` behind the title.
- Base `#0A0A0F` or `#F5F3EE` (light paper, grid `#00000012`). Use when: tech, productivity, data, blueprint topics.

### 6.3 Film noise / grain overlay
- Overlay a noise tile (SVG `feTurbulence` baseFrequency 0.8, 3 octaves) at 6-10% opacity with `mix-blend-mode: overlay`, regenerate seed every 2 f (12 fps flicker). Reduces gradient banding too.
- Use when: any background or footage that needs "texture". Keep at <= 10%: heavy grain reduces encoder quality.

### 6.4 Particles / floating shapes
- 30-60 particles, size 4-16 px (or 40-120 px blurred circles for bokeh), speed 0.3-1.2 px/f upward with sin drift, opacity 0.15-0.5, deterministic from index (seeded). Colors from the palette. Parallax: 3 layers with speeds 0.4/0.8/1.2.
- Use when: dreamy, motivational, spiritual, finance "glow". Do not use for dense data or code videos.

### 6.5 Big-type background
- Giant outlined word (Anton/Archivo Black, 600-900 px, color `#FFFFFF10` or stroke 3 px `#FFFFFF22`) rotated -90 deg or tiled in rows moving in opposite directions (marquee: 1 row = 120 px/s alternating). The foreground has the actual message.
- Palette: Brutal `#F4F1EA` bg + `#111111` type + `#FF3B30` accent; Dark `#0B0B0F` + `#FFFFFF10` + `#FFE600`.
- Use when: bold/Gen-Z/brutalist branding, tip lists, quote cards.

### 6.6 Solid color + shape rhythm
- Flat color changes per scene (palette of 4: `#FFE600`, `#111111`, `#FF3B30`, `#F4F1EA`) with a big circle/blob morph (scale 0.8 -> 1.1, 60 f loop). Text contrasts strictly (black on yellow).
- Use when: punchy, friendly, list-based videos; transitions between scenes via 3.6.

### 6.7 Paper / notebook
- Off-white `#F7F3EA`, subtle lines 2 px `#0000000F` each 72 px, hand-marker accent (Permanent Marker, `#E11D48`). Use for explainers about study/organization.

---

## 7. Sound design (procedural, numpy)

Sample rate 44.1 kHz (or 48 kHz to match the video mix), float32 mono/stereo, final render at 16-bit/48 kHz AAC. Define `t = np.arange(n)/sr`. Phase of a swept sine: `phase = 2*pi*cumsum(f(t))/sr` (integrate frequency, never `sin(2*pi*f(t)*t)`). Every sound needs a fade-out of at least 5 ms and a 1-2 ms fade-in to avoid clicks; peak-normalize each SFX to the target level below and apply `np.tanh` soft clip if layered. Add 10-20 ms of stereo delay offset or reverb tail (convolution with exponentially decaying noise, 0.25 s, mixed 12%) for width.

Levels (peak relative to voice peak at 0 dB): voice 0, music bed -22 to -18 dB under voice (when no voice: -12 dB; sidechain duck -10 to -14 dB with 80 ms attack, 350 ms release, 150 ms lookahead so the music dips before the word), SFX -12 to -6 dB (hit/bass up to -3 dB). Master: integrated loudness about -14 LUFS, true-peak <= -1 dBTP.

### 7.1 Whoosh (transitions)
- 0.25-0.45 s (8-14 f). Pink/white noise through a band-pass whose center sweeps 400 Hz -> 5 kHz (up for incoming, down for outgoing), Q ~ 1.2 (implement using a time-varying biquad or by mixing 6 octave-band filtered copies with moving gains). Envelope: attack 60% of length (raised cosine), decay 40%. Add stereo pan sweeping -0.6 -> 0.6 for whip pans. Level -9 dB. Place the peak at the cut frame, starting ~5 f earlier.
- Short punch whoosh: 0.18 s, 1.5 -> 6 kHz.

### 7.2 Pop (text/sticker entry)
- 80-120 ms. Sine with exponential pitch drop 700 Hz -> 220 Hz: `f(t)=220+480*exp(-t/0.02)`, amplitude envelope `exp(-t/0.03)` with 1 ms attack, plus 5 ms noise click high-passed at 3 kHz at -18 dB. Level -12 dB. Randomize pitch +/-8% per instance to avoid machine-gun repetition. For caption words use a quieter variant (-20 dB) or skip entirely (see cringe list).

### 7.3 Riser (before a reveal)
- 1.0-2.5 s. Noise high-passed with cutoff sweeping 300 Hz -> 9 kHz (exponential), plus a saw/sine stack rising 200 -> 1200 Hz (exponential), amplitude ramp 0 -> 1 with t^2 curve; end with 80 ms of silence before the hit so the impact lands (the "gap"). Level -14 dB at start up to -8 dB at the end. Cut audio at the hit frame.

### 7.4 Bass hit / impact (hook)
- 0.5-0.9 s. Sub sine 60 Hz with a pitch drop from 140 Hz -> 45 Hz in 0.15 s (`f=45+95*exp(-t/0.05)`), envelope `exp(-t/0.25)`; add a click transient (5 ms white noise, high-passed 1.5 kHz, -10 dB) and a short reverb-like noise tail 0.4 s low-passed at 2 kHz. Soft clip with tanh(1.8x) for harmonics so it is audible on phone speakers (add 2nd/3rd harmonic at -6/-12 dB). Level -4 dB. Sync to the slam frame (see 2.1) exactly.

### 7.5 Click/tick (UI, typing)
- 15-30 ms. Noise burst band-passed at 3.5 kHz (Q 4) with envelope `exp(-t/0.006)`, level -18 dB; typing: one per character with random +/-10% pitch and amplitude +/-3 dB.

### 7.6 Ding (checklist, success)
- 0.6-1.0 s. Sum of sines at f0 = 1318 Hz (E6) with partials 2.0x (-6 dB), 2.76x (-12 dB), 5.4x (-18 dB), envelope `exp(-t/0.35)` with 2 ms attack: a bell-like tone. Variant for ascending checklist: pitch steps along a major pentatonic (1046, 1175, 1318, 1568, 1760 Hz) per tick. Level -12 dB.

### 7.7 Sweep/zoom swoosh (punch-in)
- 0.12-0.2 s: noise band-passed 800 -> 3000 Hz, envelope sharp attack (10 ms) and decay 100 ms, level -14 dB.

### 7.8 Error/glitch
- 0.2-0.4 s: square wave 220 Hz sample-and-hold bit-crushed (reduce to 6 bits, hold every 16 samples) with random gates every 20-40 ms, level -12 dB. Use only with glitch visuals.

### 7.9 Music bed (procedural)
- Without downloaded packs, synthesize a loopable bed at BPM 96-128: kick (sine drop 120 -> 45 Hz, 0.25 s), hat (noise high-passed 7 kHz, 40 ms), pad/chords (detuned saws filtered at 1.2 kHz, minor 7th chords i-VI-III-VII), bass (sine/saw octave 2, sidechained). Seed deterministically. Keep it sparse and low (-22 dB under voice) so speech stays intelligible; stop or thin out at CTA.
- Beat grid: beat length in frames = 1800/BPM (at 120 BPM: 15 f; at 100 BPM: 18 f). Snap cuts, text entries and flashes to the grid within +/-2 f. Cut on beat 1 of each bar for scene changes, on every beat or every 2 beats for montage.

### 7.10 Mixing checklist
- Duck music under voice with an envelope follower on the voice track (RMS 20 ms window, threshold -40 dB), smoothed attack 80 ms / release 350 ms.
- High-pass SFX at 120 Hz except bass hits; limit the SFX density: no more than 1 sound per 0.6 s on average and none on every caption word.
- Silence matters: remove music for 0.3-0.5 s before a key reveal, then hit.

---

## 8. Color / grade looks (CSS filter values)

Apply to the footage layer only (not to captions). Combine with an overlay gradient/vignette. Values are starting points; the director adjusts by +/-10%.

| Look | CSS filter on footage | Extra overlay | Use when |
|---|---|---|---|
| Warm creator (default friendly) | `brightness(1.05) contrast(1.08) saturate(1.12) sepia(0.12) hue-rotate(-6deg)` | warm light leak `radial-gradient(circle at 20% 10%, #FFB36655, transparent 55%)` with `mix-blend-mode: screen` | lifestyle, personal brand, coaching |
| Teal-orange cinematic | `contrast(1.15) saturate(1.2) hue-rotate(-8deg) brightness(0.98)` | shadow tint `#0A4A5A` at 18% `mix-blend-mode: soft-light` top, highlight tint `#FF8A3D` at 14% `mix-blend-mode: soft-light` bottom | story, travel, trailers, product |
| High-contrast mono | `grayscale(1) contrast(1.35) brightness(1.02)` | vignette `radial-gradient(transparent 55%, #000000AA)` and grain 8% | serious/dramatic, quotes, opinion |
| Neon dark | `brightness(0.8) contrast(1.25) saturate(1.5) hue-rotate(12deg)` | gradient `linear-gradient(135deg, #7C3AED44, #06B6D444)` `mix-blend-mode: color-dodge` at 0.5, text glow `0 0 24px accent` | tech, gaming, night, music |
| Clean bright | `brightness(1.1) contrast(1.05) saturate(1.05)` | none | education, product, health |
| Faded film | `contrast(0.92) saturate(0.85) brightness(1.04) sepia(0.15)` | grain 8%, black lift `#1A1A1A22` overlay | nostalgia, vlogs |

- Skin tones: cap `saturate` at 1.2 and `hue-rotate` within +/-10 deg or faces turn orange/green.
- Apply the same look across the whole video; switching looks per scene only for intentional flashbacks.

---

## 9. Overused / cringe list (avoid in 2026)

1. Rainbow multi-color words in every caption chunk (every word a different color): reads like a 2022 template; choose one accent.
2. Word-by-word captions with spin/shake/rotate on every word; motion beyond a 4-8 f pop distracts from content.
3. Pop/ding sound on every caption word or every text appearing; use sound on key beats only.
4. Same transition (e.g. zoom/whip) between all cuts; more than 3 transition types in one video.
5. Meme SFX overload (vine boom, airhorn, bruh) and constant stock "swoosh" at every cut; tolerated only as a deliberate joke, max 1-2 per video.
6. Stock emoji spam and sticker/GIF clutter, especially covering faces or repeating the same emoji; no more than 1 per 2 s.
7. Glitch/VHS/RGB-split everywhere outside tech/gaming; Instagram-2019 "retro VHS" overlay on every clip.
8. Heavy zoom on every sentence (jitter): vary with static framing; punch-ins 1.12-1.2 not 1.5.
9. Bottom-third subtitles hidden by platform UI; captions below y 1560 or over right-side buttons.
10. Over-compressed fake "bass boost" and music louder than the voice; unintelligible speech.
11. Trending audio copying a specific creator's music or sound pack; never use copyrighted music or fonts under non-free licenses: synthesize or use free-license assets.
12. Wall-of-text on screen, more than 2 lines/10 words in the hook; slow first 2 seconds (logo intros, "hey guys welcome back").
13. Fake countdown timers, fake progress bars that do not reflect real progress, clickbait arrows toward nothing.
14. Template-looking "AI neon gradient + glossy 3D orbs" backgrounds with generic stock motion graphics; bland default presets with centered Arial-like text.
15. Constant slow-mo/speed ramp on every action; heavy letterbox bars on vertical video; watermark logos of other apps.
16. Cutting out all breaths: robotic zero-gap speech (pauses under 0.25 s removed everywhere) fatigues the viewer.

---

## Top picks (quick reference for the director)

The limits in `human-look.md` come first; this is a catalogue to pick one or two things from, not a recipe. Strongest options: 1.1 karaoke captions with 1.2 keyword pop, 2.1 hook slam with 7.4 bass hit, 4.4 jump-cut silence removal, 4.1 punch-ins, 3.1 zoom punch, 5.1 progress bar, 5.5 checklist + 7.6 ding, 6.1 gradient mesh for no-footage, 7.9 ducked music with beat-snapped cuts, 5.9 single-action CTA end card.

---

## Sources

- CapCut caption styles guide: https://www.capcut.com/resource/caption-style
- Kapwing, social media caption styles: https://www.kapwing.com/resources/social-media-captions-styles-a-complete-guide/
- Kapwing, CapCut caption styles and alternatives: https://www.kapwing.com/resources/how-to-get-capcut-caption-styles-and-best-alternatives/
- Blitzcut, TikTok caption trends 2026: https://blitzcutai.com/blog/tiktok-caption-trends-2026
- Opus, caption features overview: https://www.opus.pro/blog/best-video-editors-with-caption-features
- Dev.to, AI caption styles and watch time: https://dev.to/clamper_ai/how-ai-caption-styles-affect-watch-time-and-engagement-409i
- Remotion, spring(): https://www.remotion.dev/docs/spring
- Remotion, measureSpring(): https://www.remotion.dev/docs/measure-spring
- Remotion, transitions: https://www.remotion.dev/docs/transitions/transitionseries
- Remotion, custom presentations: https://remotion.dev/docs/transitions/presentations/custom
- Remotion, springTiming: https://cloudrun.remotion.dev/docs/transitions/timings/springtiming
- AutoCut, silence parameters: https://www.autocut.com/en/blogs/autocut-silences-parameters/
- Blitzcut, remove silence from Shorts (2026): https://blitzcutai.com/blog/how-to-remove-silence-youtube-shorts
- Opus, silence removers for talking-head videos: https://www.opus.pro/blog/best-ai-silence-removers
- Vidrush, removing silence without clipping words: https://vidrush.ai/blog/remove-silence-from-video

Notes on evidence: dB, frame and pixel values in sections 1-8 are recommended starting points synthesized from the sources above plus common motion-design practice; vendor blogs are marketing and their performance claims (for example about caption placement) are unverified. Test on real footage and tune.
