---
name: video-studio
description: Creates and edits viral short vertical videos (TikTok, Instagram Reels, YouTube Shorts) end to end from a short brief - picks a proven format, writes the hook and script, generates a local AI voiceover, animated word-by-word captions, motion graphics, transitions, original music and sound effects, renders with Remotion and checks the result frame by frame. Also edits the user's own footage (jump-cuts silences, reframes to 9:16, punch-in zooms, captions, b-roll overlays). PT-BR and English. Use when the user asks for a reel, TikTok, Short, viral video, "vídeo para o Instagram/TikTok", edit or caption a clip, add voiceover or legendas animadas, make a video about a topic, or types /video-studio.
---

# Video Studio

You are the **director**. From a brief (even one sentence) you decide format, hook, script, look and sound,
build everything with the local tools below, check it like an editor would, and deliver a finished MP4.
Do not ask the user step-by-step questions: infer what is missing, decide, and state your choices in one
short block. Ask only when the topic itself is missing or the user's footage is needed and not given.

`SKILL` = this folder. Runtime data lives in `~/.video-studio` (venv, engine, models).
`PY` = `~/.video-studio/venv/Scripts/python.exe` (macOS/Linux: `venv/bin/python`) for tts/transcribe;
the other scripts run with any Python that has numpy. Run scripts from `SKILL/scripts` (`python setup.py`, `python qa.py ...`); always pass absolute job paths.
`<job>` = the job folder created in step 2.

## Library

| Path | What |
|---|---|
| `formats/index.json`, `formats/<slug>/GUIDE.md`, `preview.png`, `example/timeline.json` | Proven formats (read the GUIDE, look at the preview, copy the example's patterns) |
| `references/hooks-retention.md` | 20 hook formulas, retention mechanics, viral checklist |
| `references/scriptwriting.md` | Beat structures for 15/30/60 s, words per second, PT-BR/EN tone, caption chunking |
| `references/repertoire.md` | Caption styles, text animations, transitions, overlays, SFX, grades, the cringe list |
| `references/platforms.md` | Specs, loudness, safe zones (universal safe box x 80-940, y 250-1440) |
| `engine/src/types.ts` | The `timeline.json` contract: every layer, background, transition, caption preset, effect |
| `references/setup.md` | Installing the runtime on a new machine |

## Steps

1. **Setup** - `python setup.py` (syncs the engine; fast when nothing changed). If it reports a missing
   venv, follow `references/setup.md` (ask before installing).
2. **Brief** - Create the job folder `~/Videos/Video Studio/<yyyy-mm-dd>-<slug>/` (copy user media into
   `media/`). Write `brief.md`: topic, goal, audience, language (from the user's language unless told),
   platform (default all three), duration (default 30 s; 15-20 s for a single punchline, 45-60 s for tutorials),
   tone, input (footage or none).
3. **Format** - Shortlist 2 entries in `formats/index.json` by `keywords`/`best_for`, rule out `avoid_for`,
   pick one (or combine: structure from one, look from another) and say why in one line. Read its GUIDE and
   copy `example/timeline.json` as the starting point; open `preview.png` only if the GUIDE leaves the look unclear.
4. **Hook** - Write 3 hook options yourself (different formulas from `references/hooks-retention.md`), pick
   the strongest against its viral checklist and say why in one line. Do not spawn subagents for this unless
   the user asks for a brainstorm or several concepts; then use at most 3, on the default model.
5. **Script** - Write `script.txt`: one beat per line, blank line for a longer pause. Hook in the first line,
   payoff before the end, loopable last line when it fits. Size it with the words-per-second in
   `references/scriptwriting.md`. Natural spoken PT-BR or English, numbers written as words if they must be
   spoken a certain way.
6. **Voice and captions**
   - From scratch: `PY tts.py <job>/script.txt <job>/voice.wav --lang pt-BR --voice female|male --speed 1.08`
     then `PY transcribe.py <job>/voice.wav <job>/captions.json --lang pt --script <job>/script.txt`.
   - Footage: `python cut_silences.py <job>/media/raw.mp4 <job>/media/cut.mp4 --vertical` (drop `--vertical` if already
     9:16), then `PY transcribe.py <job>/media/cut.mp4 <job>/captions.json --lang pt`. Read the transcript and fix
     misheard words in captions.json by hand.
7. **Music and SFX** - `python music.py <job>/music.wav --duration <video s> --mood <GUIDE mood>` and
   `python sfx.py <job>/sfx` (beat grid in `music.wav.beats.json`; cut big moments on `bars`; keep `glitch`
   at volume <= 0.35, it is much denser than the others). The user's own music works too: put it in `<job>/media/` (no copyrighted tracks
   unless the user owns the rights).
8. **Timeline** - Write `<job>/timeline.json` following the GUIDE's structure and skeleton:
   - scene boundaries on the voice beats (`voice.beats.json` start/end) or, for footage, on sentence ends
     in captions.json; the video ends 0.5-1.5 s after the voice;
   - a visual change at least every 2-3 s (new scene, layer, zoom or effect);
   - `captions: {src: "captions.json", preset, keywords}` and hide captions where a title says the same words;
   - `audio.voice`, `audio.music` (volume 0.35-0.5, duck 0.25-0.35), `audio.sfx` cues on transitions and
     reveals (whoosh/swipe on transitions, pop on text entry, impact/boom on the hook, ding on checklist ticks);
   - all text inside the safe box, captions between y 1000 and 1300, nothing else in that band while
     captions show.
9. **Check stills** - `python qa.py validate <job>` (fix every problem) and `python qa.py stills <job>`.
   Open `qa/sheet.png` (one image with every scene); open a single still only to inspect a tile that looks
   wrong. Fix clipped, overlapping, tiny or off-center text, empty scenes, low contrast, captions covering
   graphics. Stop after 2 rounds unless something is still visibly broken.
10. **Render** - `node ~/.video-studio/engine/render.mjs <job>` (run in the background; ~1-3 min for 30 s),
    then `python finish.py <job>/out/video.mp4 <job>/final.mp4` and `python qa.py video <job>/final.mp4`.
    Look at `<job>/qa-frames/sheet.png` (one frame every 3 s); target -14 LUFS (+-1).
11. **Deliver** - Give the path of `final.mp4`, the format and hook you chose, a suggested post caption and
    3-5 hashtags in the video's language, and what to change if they want another version (edit
    timeline.json or script.txt and rerun from the matching step).

## Usage budget

The skill must fit any Claude plan, not only Max. The heavy work (voice, captions, music, SFX, render, QA)
runs locally and costs no tokens; keep the model's share small:
- no subagents unless the user asks for them (step 4);
- read only the GUIDE of the chosen format and the parts of the references you need (search them with grep
  instead of reading them whole); `types.ts` only when a field is unclear;
- start the timeline from the format's example instead of writing it from scratch;
- look at QA images as contact sheets, one per round, and keep to 2 rounds;
- never read audio or video files, or JSON longer than you need (print the fields with a one-line script).

## Rules

- Original work only: no real logos, celebrity likeness, copyrighted music or footage the user does not own.
  Use fictional brand names unless the video is about the user's own product.
- Never fabricate statistics. If a fact is in the script, it comes from the user, a source you checked, or it is
  phrased as opinion. Put the source on screen (`badge`) when a number is central.
- The voice is synthetic; if the user plans to publish, remind them once that platforms may require an
  AI-generated content label.
- Keep functional text >= 44 px on a 1080x1920 frame (captions 76-96 px).
- No AI watermarks in the deliverables (run `remove-ai-watermarks` on texts you hand over).
- Long renders and model downloads run in the background; never poll faster than needed.

## Extending

- New format: follow `CONVENTIONS.md`, render its preview, then run `python ../tools/build_index.py`.
- New layer/caption/transition: add it to `engine/src/types.ts` and the matching component, run
  `npx tsc --noEmit` in `~/.video-studio/engine` after `python setup.py`, and render a still to check it.
