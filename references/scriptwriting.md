# Scriptwriting

All durations are targets for the finished video. Size the script from the speaking rates in section 2, then check against the beat timings in section 1.

## 1. Structures (beat by beat)

### 15 s (about 35-40 PT words / 38-45 EN words)

| Time | Beat | Content |
|---|---|---|
| 0.0-2.0 | Hook | Claim, number or question. 5-10 words. Hook text on screen |
| 2.0-5.0 | Setup/proof | One line of why it matters + first visual change |
| 5.0-11.0 | Payoff | The single tip/answer/reveal, shown and said |
| 11.0-14.0 | Kicker + CTA | One-line takeaway or twist; 1 soft CTA (save/comment) |
| 14.0-15.0 | Loop | Last words flow into the hook |

One idea only. 6-10 visual changes.

### 30 s (about 75-85 PT words / 80-90 EN words)

| Time | Beat | Content |
|---|---|---|
| 0.0-3.0 | Hook | Formula from hooks-retention.md; promise stated by 3 s |
| 3.0-8.0 | Stakes + open loop | Why it matters, hint at the best part coming |
| 8.0-12.0 | Point 1 | Shortest, easiest, proves value (micro-payoff) |
| 12.0-18.0 | Point 2 | Slightly bigger; visual demo |
| 18.0-24.0 | Point 3 / main payoff | Biggest reveal; closes the open loop |
| 24.0-28.0 | Takeaway + CTA | One sentence summary; question to comment |
| 28.0-30.0 | Loop | Return to hook line or visual |

3 points max (or 2 points plus a story). 10-15 visual changes.

### 45-60 s (about 115-150 PT words / 125-165 EN words)

| Time | Beat | Content |
|---|---|---|
| 0.0-3.0 | Hook | Promise and tension |
| 3.0-10.0 | Context in one breath | Who/what/why; plant open loop #1 |
| 10.0-22.0 | Part A | Step or story act 1; first payoff by about 15 s |
| 22.0-26.0 | Re-hook | "But here's the catch." Pattern interrupt (new scene, sound hit) |
| 26.0-42.0 | Part B | Core content; open loop #2 planted, then answered |
| 42.0-52.0 | Main payoff | Reveal, result or lesson |
| 52.0-57.0 | CTA | One CTA (comment/save/send) |
| 57.0-60.0 | Loop | Final line connects to hook |

Add a visual reset every 10-12 s. Cut anything that does not serve the one promise.

## 2. Speaking rate for TTS and voice-over

Natural (not rushed) delivery, short-form energy. Numbers are working values *(approx.)*; always measure the real audio and adjust.

| Language | Words/second | Words per 15 s | Words per 30 s | Words per 60 s |
|---|---|---|---|---|
| PT-BR (natural TTS) | 2.5-2.8 | 37-42 | 75-84 | 150-168 |
| PT-BR (fast, energetic creator) | 3.0-3.3 | 45-50 | 90-100 | 180-198 |
| English (natural TTS) | 2.5-2.8 | 37-42 | 75-84 | 150-168 |
| English (fast creator) | 3.0-3.3 | 45-50 | 90-100 | 180-198 |

Notes:
- PT-BR has more syllables per word than English, so for equal duration PT carries about 5-10% fewer words *(approx.)*; at the same word count PT runs slightly longer. Use the lower bound for PT.
- Plan the script at 85-90% of the maximum words: reserve silence for hook beat, punches, and the loop gap. Reserve about 1.0-1.5 s at the start and end combined.
- Formula: `target_words = (duration_s - pauses_s) x wps`. Example: 30 s, 3 s of pauses, 2.6 wps => 70 words.
- Pauses: 0.25-0.4 s between sentences; 0.5-0.7 s before a payoff.
- Validate: synthesize the VO, read its duration (ffprobe), then trim the script or raise the TTS speed (max +10-12%, above that it sounds artificial).
- Syllable shortcut for PT: about 6.5-7.5 syllables/second at natural pace *(approx.)*.

## 3. Tone and voice

**PT-BR**
- Conversational Brazilian, second person "você", contractions of speech allowed in script: "pra", "tá", "né" (sparingly), "a gente" instead of formal "nós".
- Short active sentences; verbs first. Avoid gerund chains ("estando fazendo"), avoid translated structures: "Isso é algo que..." -> "Isso aqui..." ; "É importante notar que" -> cut.
- Avoid anglicism calques: "fazer sentido" is fine, but "no final do dia", "tomar vantagem de", "realizar uma compra", "ao invés de" misused. Prefer "no fim das contas", "aproveitar", "comprar".
- Use concrete BR references (reais, Pix, mercado, ônibus) not dollars/Walmart. Format numbers as spoken: "R$ 312" is written, say "trezentos e doze reais" in TTS text; spell digits, symbols and acronyms so TTS reads them right.
- Imperatives and direct address: "Olha isso.", "Repara.", "Salva esse vídeo."
- Avoid empty AI cadence: "Vamos mergulhar", "No mundo de hoje", triple lists of adjectives, em-dash punchlines.

**English**
- Direct, contractions always ("don't", "it's"), second person, concrete nouns, one idea per sentence.
- No filler openers ("So, basically", "In this video"). No hype words stack ("game-changing, revolutionary").
- American default unless the brief says otherwise; spell numbers for TTS if it misreads digits.

**Both**: write for the ear, read it aloud; if you run out of breath, split. One thought per sentence; cut adverbs.

## 4. Caption rules (1080 x 1920 frame)

- Chunk size: **2-5 words** per caption (target 3-4); hard max 6 words. Word-by-word highlight allowed within a chunk.
- Display time per chunk: 0.4-1.2 s *(approx.)*; minimum 0.3 s; match audio start within 50-100 ms.
- Lines: max **2 lines** on screen; prefer 1.
- Max characters per line: at 70-90 px font in a 860 px wide safe box (bold sans, avg glyph about 0.55 em), use **14-18 chars/line at 90 px, 17-22 at 72 px** *(approx.)*. Practical cap: 20 chars per line, 36 per chunk.
- Font size: 70-90 px for captions, 100-140 px for hook text, never below 64 px.
- Breaking: split at phrase boundaries, never between article and noun or preposition and object ("o / carro" wrong).
- Uppercase only for single emphasis words; sentence case reads faster for long text.
- Numbers and keywords get color or scale emphasis (one per chunk).
- Keep captions in the band y 1000-1300 and inside x 80-940 (see platforms.md).

## 5. Example script (PT-BR, 30 s, tutorial, about 72 words)

Topic: economizar na conta de luz. Voice natural at about 2.6 wps; 3 s of pauses.

| Time | Beat | VO line | On-screen / visual |
|---|---|---|---|
| 0.0-2.8 | Hook (number + result) | "Cortei 90 reais da conta de luz sem trocar nenhum aparelho." | Hook text "-R$ 90 NA LUZ" (y 300-600); close-up of the bill, hard cut at 1.4 s |
| 2.8-7.0 | Stakes + open loop | "Foram três ajustes bobos. O terceiro eu só descobri depois de ver a fatura." | Text "3 ajustes"; counter "1/3" appears; zoom 108% |
| 7.0-12.0 | Point 1 (micro-payoff) | "Primeiro: tira da tomada o que fica em espera. Carregador e TV gastam o dia inteiro." | B-roll TV standby light; label "stand-by"; cut every 2 s |
| 12.0-18.0 | Point 2 | "Segundo: máquina de lavar só cheia. Duas meias cargas gastam mais que uma inteira." | Split screen 2 loads vs 1; bar graph pop |
| 18.0-24.0 | Point 3 (main payoff) | "Terceiro: o chuveiro. Trocar de inverno pra verão desce a conta em até vinte por cento." | Shower knob close-up; big number "-20%"; sound hit; loop answered |
| 24.0-28.0 | Takeaway + CTA | "Pequeno, mas no fim do ano dá mais de mil reais. Qual você já faz?" | Text "+R$ 1.000/ano"; comment prompt, caption band |
| 28.0-30.0 | Loop | "Cortei 90 reais..." (hook cut back in, last word of VO leads into first frame) | Return to bill close-up, same frame as 0.0 s |

Checks: 72 words, 2.4 wps average including pauses; 12 visual changes; 1 CTA; hook claim closed at 24 s.

## 6. Example script (English, 30 s, story/explainer, about 76 words)

Topic: a phone habit that drains the battery. Natural voice, 2.6 wps.

| Time | Beat | VO line | On-screen / visual |
|---|---|---|---|
| 0.0-2.5 | Hook (mistake callout) | "You're charging your phone wrong, and it's killing the battery." | Hook text "CHARGING WRONG?"; phone at 3% shaking; cut at 1.2 s |
| 2.5-7.0 | Stakes + open loop | "Most people do it every night. I'll show the fix, and the last one takes five seconds." | Text "Fix in 5 s"; fast zoom; battery icon dropping |
| 7.0-12.0 | Point 1 | "One: stop going to zero. Lithium cells hate a full drain. Plug in around twenty percent." | Battery graph 0-100 with red zone; label "20%" |
| 12.0-18.0 | Point 2 | "Two: skip the fast charger overnight. Heat is the real enemy, not the cable." | Thermal-style color shift; sound hit on "heat" |
| 18.0-24.0 | Point 3 (main payoff) | "Three: turn on optimized charging. It holds you at eighty until you wake up." | Settings screen demo, highlight toggle; "80%" big number |
| 24.0-28.0 | Takeaway + CTA | "Same phone, two more years of battery life. Send this to someone who sleeps with their charger." | Text "+2 years"; share prompt in y 1000-1300 band |
| 28.0-30.0 | Loop | "You're charging your phone..." (VO ends on "...and now you know why") | Cut back to the 3% phone, same framing as 0.0 s |

Checks: 76 words; 3 points in 3 beats; micro-payoff at 12 s (40%); main payoff at 24 s (80%); 1 CTA (send); 11 visual changes.

## Sources

- CapCut hook and first-3-second patterns: https://www.capcut.com/create/short-form-video-hooks
- Opus, hook formulas and 3-second holds: https://www.opus.pro/blog/youtube-shorts-hook-formulas
- Hootsuite, video length guidance: https://blog.hootsuite.com/social-media-video-length/
- Adaptly, safe zones (caption area basis): https://adaptlypost.com/blog/social-media-safe-zones-2026-complete-guide
- Speaking rates (2.5-3.3 wps, PT vs EN syllable difference), caption chunk sizes and chars-per-line are working estimates *(approx.)* from common subtitle/TTS practice, not from a single published source; verify with the actual TTS output.
