---
name: Product Showcase
slug: product-showcase
input: both           # works with motion graphics only; better with product photos or screen clips
durations: [15, 30, 45]
keywords: [lançamento, produto, app, promo, oferta, divulgação, novidade, anúncio, product launch, app promo, showcase, ad, offer, features]
best_for: [app or product launches, feature announcements, small-business promos, ads with an offer, waitlist and download pushes]
avoid_for: [educational content with no product, products you cannot show in 3 features, comparison reviews (use versus), claims you cannot back with real social proof]
caption_preset: boxed-word
music_mood: upbeat
pairs_with: [top-list, tutorial-screen, fact-bomb, storytime-pov]
---

# Product Showcase

> A problem the viewer feels in 1 second, then the product revealed with a hit, three features that appear as phone notifications or cards (each is a visible "proof" in 2 s), one number of social proof, and a single offer. Retention comes from the relatable problem first (not the logo) and from features shown as things happening, not described.

## When to use

- You have one product or app, 3 features that fit a one-line title plus a one-line body, one proof number (rating, users, result) and one offer or action.
- Works with no footage (motion-graphics ad) and gets much better when the user supplies product photos or a screen recording for the reveal and one feature.
- Pick `tutorial-screen` when the viewer needs to learn to use it. Pick `top-list` when comparing several products. Pick `storytime-pov` when the product is a character in a story.
- Rules: never claim a result, rating or user count the user cannot support; leave placeholders marked in the brief if unknown. Use the user's own brand colors when given (the recipe below is the default).

## Structure

**15 s (about 35-40 words)**

| Beat | Time | Purpose | On screen | Voice / caption |
|---|---|---|---|---|
| Problem + hook | 0.0-2.8 | Relatable pain. 1 s: emoji + hook title on screen; 3 s: pain complete | `emoji` (y 340) + `title` (y 650, 112 px) on `mesh` | Pain question, 8-10 words |
| Reveal | 2.8-5.5 | Name and one-line promise | `badge` "Novo" + `icon` + `title` product name + `text` | "Conheça o X, que faz Y." |
| 2 features | 5.5-11.0 | Proof by notification | 2 `notification`s (y 390, 640) | One short line each |
| Offer + CTA | 11.0-15.0 | One offer, one action | `badge` + `title` + `cta` | "Baixa agora, link na bio." |

**30 s (about 65-75 words)** - the reference cut; `example/timeline.json` is this structure at 25 s.

| Beat | Time | Purpose | On screen | Voice / caption |
|---|---|---|---|---|
| Problem + hook | 0.0-3.6 | Pain in the viewer's words; formula 18 (relatable pain) or 5 | `mesh` (violet/pink), `emoji` (money-with-wings) 170 px (y 340, anim `shake`) + `title` (y 650) | 5-word hook title |
| Reveal | 3.6-7.4 | Product name lands; first micro-payoff | Transition `flash` + effect `flash` lime; `badge` "Novo", `icon` sparkle (spin), `title` "Lume" 260 px, `text` promise (46 px) | "Conheça o X, o app que Y." |
| 3 features | 7.4-14.8 | Three proofs, 2.4 s apart | `notification` x 3 (y 390 / 640 / 890, `at` 0 / 2.4 / 4.8), `mesh` slower | One clause each; rhythm 2.4 s |
| Social proof | 14.8-19.8 | Trust: rating, users or a result | `badge` "App da semana", `counter` 4,8 ★ (250 px, countDur 1.4), `text` result at `at` 1.8 | Number + source of the number |
| Offer + CTA | 19.8-24.8 | Offer, scarcity if true, one action | `badge` "Oferta de lançamento", `title` offer (112 px), `cta` "Baixe o X" arrow-down | "Baixa agora e ganha 7 dias de Pro." |

**45-60 s (about 105-125 words)** - add (a) a "how it works" scene with `card`s (icon + title + body, 880 wide) at 15-23 s, (b) a before/after `split` ("antes / com o app"), (c) a testimonial `text` quote scene. Offer stays in the last 6 s. Visual reset every 10-12 s.

## Visual recipe

- Theme: `bg #0F0B1E`, `fg #FFFFFF`, `accent #B6FF3B` (lime), `accent2 #8B5CF6` (violet), `muted #B9B3D6`, `font Poppins`, `fontDisplay Archivo Black`, `captionFont Poppins`. Lime = action and numbers; violet = brand and support. If the brand has colors, map brand primary to `accent2`, brand highlight to `accent`.
- Backgrounds: `mesh` for problem and features (problem: `["#3A1C71","#8B5CF6","#FF4D8D","#1A1040"]` speed 0.6, warm = tension; features: purples only, speed 0.4 = calm resolution), `spotlight` (light `#8B5CF666`) for the reveal, `spotlight` lime `#B6FF3B33` for proof, `gradient [#0F0B1E, #3B1D8F]` for the offer. With product media: `image` background with `kenBurns` and `dim 0.35`, or a `video` background `fit: cover`, `dim 0.3`, and keep layers the same.
- Layers by engine name: `emoji`, `title` (upper false), `badge`, `icon`, `notification` (app = product name, title = feature name, body = concrete example with a number, icon from the engine set: warning, target, chart-up, bell, clock, lock, bolt, heart), `card` for 45-60 s, `counter`, `cta`.
- Placement: problem emoji y 340, hook title y 650 (3 lines max); reveal stack: badge y 360, icon y 560, title y 800, promise y 990; notifications stacked at y 390 / 640 / 890 (they are about 220 px tall, 940 wide); counter y 640; offer badge y 340, title y 600, cta y 900; captions y 1200.
- Transitions: `cut` first, `flash` into the reveal, `zoom-punch` into features, `slide-left` into proof, `whip-up` into the offer. Effects: one lime `flash` on the reveal. Overlays: `progress` lime top, `grain` 0.04, `vignette` 0.3.
- Product media (input both): use a `video` or `image` layer (w 760, h 1000, radius 48) at y 700 in the reveal, and keep notifications for the features; never cover the media with captions.

## Captions

- Preset `boxed-word` (active word in a lime box with dark text), `size 68`, `y 1200`, `maxWords 3`, `upper false`, `activeColor #B6FF3B`. It reads as an ad without shouting.
- Hide captions (`hideDuring`) only for a CTA end card of 1.5 s or less where the `cta` repeats the sentence. Otherwise keep them: ads are watched muted.
- Keep captions out of the notification stack (stack ends at about y 1000; captions start at y 1130).

## Sound

- Music: `upbeat`, 105-120 BPM, major, bright pluck + soft kick; start at frame 0; 12-14 dB under voice with ducking; a 0.3 s drop of the music before the reveal (silence then `impact`).
- SFX: `impact` or `boom` at the reveal, `whoosh` into the reveal, one `notify` per notification (sync with `at`: 0.0 / 2.4 / 4.8 s into the features scene), `ding` for the rating, `pop` on the offer badge, `swoosh-up` into the CTA. No SFX on the problem scene except a low `riser` that ends at the reveal.
- Voice: warm, upbeat, 2.6-2.9 words/s; the product name is slower and stressed; smile in the voice on the offer.

## Script recipe

- Hook formulas: 18 (relatable pain), 5 (direct question), 4 (mistake callout), 14 (before/after), 9 (warning). Never start with the product name.
- Beat rules: pain (1 sentence) -> product (name + promise, 1 sentence) -> 3 features (1 clause each, with a number) -> proof (1 number) -> offer (1 sentence) -> action. Feature clauses are "verb + benefit": "avisa gasto fora do padrão".
- Words: 35-40 for 15 s, 65-75 for 30 s, 105-125 for 60 s.
- Only true claims: ratings, percentages and prices must come from the brief; mark any placeholder with `[CONFIRMAR]` in the plan and do not render until confirmed.
- CTA: one action (download, link in bio, waitlist). Mention the offer once.

**Example PT-BR (66 words, 25 s; fictional app)**

| Time | VO | On screen |
|---|---|---|
| 0.0-3.6 | "Seu dinheiro some todo mês e você nem sabe pra onde?" | Emoji + title |
| 3.6-7.4 | "Conheça o Lume, o app que organiza seus gastos sozinho." | Reveal |
| 7.4-14.8 | "Ele avisa gasto fora do padrão, mostra a meta batida e prevê a fatura antes de ela chegar." | 3 notifications |
| 14.8-19.8 | "Nota quatro vírgula oito em doze mil avaliações. Quem usa corta dezoito por cento." | Counter + result |
| 19.8-24.8 | "Baixa agora e ganha sete dias do Pro de graça. Link na bio." | Offer + CTA |

**Example English (about 68 words, 26 s; fictional app)**

| Time | VO | On screen |
|---|---|---|
| 0.0-3.4 | "Your money vanishes every month and you don't know where?" | Emoji + title "Where does your money go?" |
| 3.4-7.4 | "Meet Lume, the app that sorts your spending for you." | Reveal |
| 7.4-14.8 | "It flags odd charges, shows the goal you hit, and predicts your bill before it lands." | 3 notifications |
| 14.8-19.8 | "Four point eight stars from twelve thousand reviews. Users cut eighteen percent of spending." | Counter + result |
| 19.8-25.0 | "Download now and get seven days of Pro free. Link in bio." | Offer + CTA |

## Timeline skeleton

```json
{
  "theme": {"bg": "#0F0B1E", "accent": "#B6FF3B", "accent2": "#8B5CF6", "muted": "#B9B3D6", "font": "Poppins", "fontDisplay": "Archivo Black", "captionFont": "Poppins"},
  "scenes": [
    {"id": "problem", "duration": 3.6, "background": {"type": "mesh", "colors": ["#3A1C71", "#8B5CF6", "#FF4D8D", "#1A1040"], "speed": 0.6},
     "layers": [{"type": "emoji", "char": "💸", "size": 170, "y": 340, "anim": "shake"},
                {"type": "title", "text": "<pain in 5 words>", "highlight": ["<word>"], "size": 112, "y": 650, "upper": false}]},
    {"id": "reveal", "duration": 3.8, "transitionIn": "flash", "background": {"type": "spotlight", "light": "#8B5CF666"},
     "layers": [{"type": "badge", "text": "Novo", "color": "#B6FF3B", "textColor": "#0F0B1E", "y": 360},
                {"type": "icon", "name": "sparkle", "size": 220, "y": 560, "anim": "spin"},
                {"type": "title", "text": "<Product>", "size": 260, "y": 800, "upper": false, "at": 0.2},
                {"type": "text", "text": "<one-line promise>", "size": 46, "y": 990, "at": 0.8}]},
    {"id": "features", "duration": 7.6, "transitionIn": "zoom-punch", "background": {"type": "mesh", "speed": 0.4},
     "layers": [{"type": "notification", "app": "<Product>", "title": "<feature 1>", "body": "<example with a number>", "icon": "warning", "at": 0, "y": 390},
                {"type": "notification", "app": "<Product>", "title": "<feature 2>", "body": "...", "icon": "target", "at": 2.4, "y": 640},
                {"type": "notification", "app": "<Product>", "title": "<feature 3>", "body": "...", "icon": "chart-up", "at": 4.8, "y": 890}]},
    {"id": "proof", "duration": 5, "layers": [{"type": "counter", "to": 4.8, "decimals": 1, "suffix": " ★", "size": 250, "label": "<n> avaliações", "y": 640}]},
    {"id": "offer", "duration": 5, "layers": [{"type": "title", "text": "<offer>", "size": 112, "y": 600, "upper": false}, {"type": "cta", "text": "Baixe o <Product>", "icon": "arrow-down", "y": 900}]}
  ],
  "captions": {"preset": "boxed-word", "y": 1200, "size": 68, "upper": false, "activeColor": "#B6FF3B"}
}
```

## Do / Don't

- Do start with the problem, in the viewer's words, and put the product name second.
- Do show features as things that happen (notifications, cards with a number), not as bullet lists.
- Do sync each notification with its voice clause (2.4 s apart) and an SFX.
- Do show the offer once, with a deadline or bonus only if real.
- Do use product photos or a screen clip in the reveal when the user has them.
- Don't show the logo or name in the first 3 s.
- Don't pile more than 3 features; a fourth makes the rest unreadable.
- Don't invent ratings, user counts or percentages; use `[CONFIRMAR]` until supplied.
- Don't repeat the CTA; one action only.
- Don't cover product media with captions; move captions to y 1250 if needed (still above 1300).

## Agent checklist

1. Frame 0 shows the pain (emoji + title), no logo or fade.
2. The product name first appears between 2.8 and 4.0 s and is the biggest text in the video (200 px or more).
3. Exactly 3 features, each with a title (4 words or fewer) and a body with a number or concrete example.
4. Notification stack does not overlap captions (last notification ends before y 1100).
5. A proof number exists and is flagged as supplied or placeholder.
6. One offer and one CTA in the last 25%; the CTA has a single verb.
7. All layer centers sit in x 80-940, y 250-1440; check the right edge of notifications (see Engine gaps).
8. Problem scene background is warm/tense; features and offer are calmer; no more than 3 transition types.
9. Stills at the end of the features scene show all 3 notifications; stills at the end of proof show the final counter and result.
10. Media layers, if any, are original or user-owned; no third-party logos.

## Engine gaps

- `notification`: width is fixed at 940 px, so it extends to x 1010 when centered at 540 (beyond the universal safe box right edge 940); "agora" is hard-coded in Portuguese (no `time` field, wrong for English videos); icon tile color is fixed to `accent2`; no multiple lines of body control; no stacking or "swipe away".
- No device/phone mockup layer to frame product screens or photos; `image` and `video` layers are plain rounded rectangles.
- No price tag/discount layer (strike-through old price + new price) or countdown to offer end (the `timer` layer counts seconds only).
- No star-rating row layer (a `counter` with a star suffix is the workaround); no avatar-stack social proof.
- No app-store badge or QR layer for the CTA.
- `card` has no `at`-driven stagger inside a group; each card needs its own layer.
