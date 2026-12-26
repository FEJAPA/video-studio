---
name: video-studio
description: Creates and edits viral short vertical videos (TikTok, Instagram Reels, YouTube Shorts) end to end from a short brief - picks a proven format, writes the hook and script, generates a natural local voiceover (or uses the user's own voice), word-synced captions, motion graphics, transitions, original music and sound effects, renders with Remotion and checks the result frame by frame. Also edits the user's own footage (jump-cuts silences, reframes to 9:16, punch-in zooms, captions, b-roll overlays). PT-BR and English. Use when the user asks for a reel, TikTok, Short, viral video, "vídeo para o Instagram/TikTok", edit or caption a clip, add voiceover or legendas animadas, make a video about a topic, or types /video-studio.
---

# Video Studio

You are the **director**. From a brief (even one sentence) you decide format, hook, script, look and sound,
build everything with the local tools below, check it like an editor would, and deliver a finished MP4.
Do not ask the user step-by-step questions: infer what is missing, decide, and state your choices in one
short block. Ask only when the topic itself is missing, the user's footage is needed and not given, or a topic about the
user has no concrete detail or material (one message, once).

`SKILL` = this folder. Runtime data lives in `~/.video-studio` (venv, engine, models).
`PY` = `~/.video-studio/venv/Scripts/python.exe` (macOS/Linux: `venv/bin/python`) for every command written with `PY`;
the other scripts run with any Python that has numpy. Run scripts from `SKILL/scripts` (`python setup.py`, `python qa.py ...`); always pass absolute job paths.
`<job>` = the job folder created in step 2.

## Library

| Path | What |
|---|---|
| `formats/index.json`, `formats/<slug>/GUIDE.md`, `preview.png`, `example/timeline.json` | Proven formats (read the GUIDE, look at the preview, copy the example's patterns) |
| `references/human-look.md` | What makes a video look and sound AI-made, and the limits that prevent it. Wins over every other file |
| `references/example-sheet.png` | The level a drawn video has to reach. Look at it before planning one |
| `references/drawn-scenes.md` | Planning, animating and checking an animated page: the idea, timings, cuts with a reason, the `kit` helpers |
| `references/hooks-retention.md` | 20 hook formulas, retention mechanics, viral checklist |
| `references/scriptwriting.md` | Beat structures for 15/30/60 s, words per second, PT-BR/EN tone, caption chunking |
| `references/repertoire.md` | Caption styles, text animations, transitions, overlays, SFX, grades, the cringe list |
| `references/platforms.md` | Specs, loudness, safe zones (universal safe box x 80-940, y 250-1440) |
| `engine/src/types.ts` | The `timeline.json` contract: every layer, background, transition, caption preset, effect |
| `scripts/` | The commands: voice (`tts`, `gemini_voice`, `transcribe`), sound (`music`, `sfx`, `foley`, `make_room`), picture (`shot`, `scene_check`), footage (`cut_silences`, `footage`), delivery (`qa`, `finish`), upkeep (`setup`, `build_index`). `scripts/lib/` is shared code, not run directly |
| `references/setup.md` | Installing the runtime on a new machine |

## Steps

1. **Setup** - `python setup.py` (syncs the engine; fast when nothing changed). If it reports a missing
   venv, follow `references/setup.md` (ask before installing).
2. **Brief** - Create the job folder `~/Videos/Video Studio/<yyyy-mm-dd>-<slug>/` (copy user media into
   `media/`). Write `brief.md`: topic, goal, audience, language (from the user's language unless told),
   platform (default all three), duration (default 30 s; 15-20 s for a single punchline, 45-60 s for tutorials),
   tone, input (footage or none). If the user gives a video as a reference, run `PY footage.py read <video>` and note its
   rhythm (shot lengths, where the cuts bunch up, pauses, light); take the structure, never its pictures, words or music.
3. **Format** - Shortlist 2 entries in `formats/index.json` by `keywords`/`best_for`, rule out `avoid_for`,
   pick one and say why in one line. Read its GUIDE and `references/human-look.md`. Take the beat structure and
   the JSON patterns from `example/timeline.json`, not its colours, font, backgrounds or transitions: choose those
   from the subject of this video.
4. **Idea and hook** - Choose the one object or situation that carries the video from start to end, and the look line
   (`references/drawn-scenes.md`, section 1). Without footage, the default is a drawn world, not cards with text. Write 3 openings that differ in what the viewer watches, not only in the
   words (formulas in `references/hooks-retention.md`), pick the strongest against its viral checklist and say why in one line. Do not spawn subagents for this unless
   the user asks for a brainstorm or several concepts; then use at most 3, on the default model.
5. **Script** - Write `script.txt`: one beat per line, blank line for a longer pause. Hook in the first line,
   payoff before the end. Size it with the words-per-second in `references/scriptwriting.md`, then fix it until it
   passes the script test in `references/human-look.md`. Write numbers, prices and hours normally (`R$ 90`, `17h30`):
   the voice gets them in words and the captions keep the digits. Punctuation steers the intonation.
6. **Voice and captions**
   - From scratch: `PY tts.py <job>/script.txt <job>/voice.wav --lang pt-BR --voice female|male --captions <job>/captions.json`
     (about 90 s on a recent GPU). It records 3 takes and keeps the one that says the script best. If the result still
     lists `missed` words, write how the word sounds in `<job>/say.json` (`{"SQL": "ésse quê éle"}`) or reword the line,
     and run it again.
   - Direct the voice like an actor: `--style "Brazilian woman telling a friend a funny discovery, playful, lively intonation"`
     (English; who speaks to whom, mood, pace; taken from the script, not a generic "professional narrator"). Without it the
     voice copies the tone of its reference clip. `--steps 30` for the final take (about 3 times slower, finer detail).
     Write the script as speech: linked sentences, not a list of fragments; a tag such as `[laughing]` or `[sigh]` at most once.
   - Cloud voice, more natural in pt-BR: add `--engine gemini --voice female|male|<id>` (`PY gemini_voice.py` lists 100+ Brazilian
     voices). Use it when the user asked for it or already uses it: the script text goes to Google and it needs their own
     `GEMINI_API_KEY`. Free tier: 3 recordings a minute. Without a key, or with confidential text, stay on the local voice.
     The user chooses a new voice by ear: same text, same loudness, names hidden.
   - The user's own voice is the most human option. Offer it once: either they record the whole script (save it as
     `<job>/voice.wav`, then `PY transcribe.py <job>/voice.wav <job>/captions.json --lang pt --script <job>/script.txt`),
     or they record 8-20 s of natural talk in a quiet room and it is cloned with `--voice <recording.wav>`.
     Save it as `~/.video-studio/voices/<name>.wav` to reuse it with `--voice <name>`.
   - Footage: `python cut_silences.py <job>/media/raw.mp4 <job>/media/cut.mp4 --vertical` (drop `--vertical` if already
     9:16). Wide picture: look at one frame first; `--frame 0.3` crops around someone off centre, `--frame blur` keeps a screen or a
     group whole, `--frame stack:0.25,0.75` puts two speakers one above the other. Then `PY transcribe.py <job>/media/cut.mp4 <job>/captions.json --lang pt`. Read the transcript and fix
     misheard words in captions.json by hand. Dark or flat picture: `PY footage.py grade <in> <out>` before cutting, and
     look at the `.compare.png` it writes; keep the original if it is not clearly better.
   - Long recording (podcast, class, live) into shorts: transcribe it, `python cut_silences.py --lines <captions.json>` prints the
     sentences with their times. Choose stretches of 20-60 s that open on a claim or question, make sense to someone who saw nothing
     else, and end on the point; show the user the list (first line, times, why) before cutting. Then one job per stretch, with
     `--from <s> --to <s> --words <captions.json>`.
7. **Music and SFX** - Optional; a video with voice alone is fine. `PY music.py <job>/music.wav --duration <video s> --mood <GUIDE mood>` and
   `PY sfx.py <job>/sfx` (beat grid in `music.wav.beats.json`; cut big moments on `bars`; an effect with `hit_s` above 0, like whoosh
   and riser, gets `lead: <hit_s>` so that it lands on `at`; keep `glitch`
   at volume <= 0.35, it is much denser than the others). The user's own music works too: put it in `<job>/media/` (no copyrighted tracks
   unless the user owns the rights). With voice and music together, `PY make_room.py <job>/music.wav <job>/voice.wav <job>/music-room.wav`
   lowers only the bands the voice uses: play that file with `duck` 0.5-0.6 and the music stays present under clear words.
   `qa.py validate` measures how far the voice stands above the music (12-20 dB is comfortable).
8. **Timeline** - Write `<job>/timeline.json` following the GUIDE's structure and skeleton:
   - the limits in `references/human-look.md`: specific pictures (`node shot.mjs <url|file.html> <job>/media/x.png`
     makes screenshots and drawings; with `--video <s>` it records an animated page;
     read `references/drawn-scenes.md` and run `node scene_check.mjs` on the page before recording it), `cut` by default, `anim` set on every layer;
   - scene boundaries on the voice beats (`voice.beats.json` start/end) or, for footage, on sentence ends
     in captions.json; the video ends 0.5-1.5 s after the voice;
   - scenes of different lengths, about 1.5 to 5 s;
   - `captions: {src: "captions.json", preset, keywords}` and hide captions where a title says the same words;
   - `audio.voice`, `audio.music` (volume 0.2-0.35, duck 0.25-0.35, or 0.5-0.6 after `make_room.py`), up to 4 `audio.sfx` cues per 30 s, each on
     something visible, or one quiet `foley.py` track made for a drawn scene;
   - all text inside the safe box, captions between y 1000 and 1300, nothing else in that band while
     captions show.
9. **Check stills** - `python qa.py validate <job>` (fix every problem, and every warning about a template look
   unless the idea needs it) and `python qa.py stills <job>`.
   Open `qa/sheet.png` (one image with every scene); open a single still only to inspect a tile that looks
   wrong. Fix clipped, overlapping, tiny or off-center text, empty scenes, low contrast, captions covering
   graphics. Stop after 2 rounds unless something is still visibly broken.
10. **Render** - `node ~/.video-studio/engine/render.mjs <job>` (run in the background; ~1-3 min for 30 s),
    then `python finish.py <job>/out/video.mp4 <job>/final.mp4` and `python qa.py video <job>/final.mp4`.
    Look at `<job>/qa-frames/sheet.png` (one frame every 3 s) and `cuts.png` (each row: before, last frame, first frame,
    after a cut; look for empty frames, jumps and things that pop) and `cover.png` (the first frame is what people see in the grid: it has to say the topic without sound); target -14 LUFS (+-1); check every stretch listed in
    `dead`. Then `PY transcribe.py <job>/final.mp4 --check <job>/script.txt --lang pt`: a word it misses here but not in
    step 6 is covered by music or effects.
11. **Deliver** - Give the path of `final.mp4`, the format and hook you chose, a suggested post caption and
    3-5 hashtags in the video's language, the weakest moment and any warning you kept on purpose, and what to change if they want another version (edit
    timeline.json or script.txt and rerun from the matching step).

## Usage budget

The skill must fit any Claude plan, not only Max. The heavy work (voice, captions, music, SFX, render, QA)
runs locally and costs no tokens; keep the model's share small:
- no subagents unless the user asks for them (step 4);
- read only the GUIDE of the chosen format and the parts of the references you need (search them with grep
  instead of reading them whole); `types.ts` only when a field is unclear;
- reuse the JSON patterns of the format's example instead of writing the timeline from scratch;
- look at QA images as contact sheets, one per round, and keep to 2 rounds;
- never read audio or video files, or JSON longer than you need (print the fields with a one-line script).

## Rules

- Original work only: no real logos, celebrity likeness, copyrighted music or footage the user does not own.
  Use fictional brand names unless the video is about the user's own product.
- Never fabricate statistics. If a fact is in the script, it comes from the user, a source you checked, or it is
  phrased as opinion. Put the source on screen (`badge`) when a number is central.
- Clone only the user's own voice, or the voice of someone who agreed to it. Never a celebrity or a voice taken from a video.
- Never write a first-person story as if it happened to the user unless they told it.
- The voice is synthetic; if the user plans to publish, remind them once that platforms may require an
  AI-generated content label.
- Keep functional text >= 44 px on a 1080x1920 frame (captions 76-96 px).
- No AI watermarks in the deliverables (run `remove-ai-watermarks` on texts you hand over).
- Long renders and model downloads run in the background; never poll faster than needed.

## Extending

- New format: follow `CONVENTIONS.md`, render its preview, then run `python build_index.py`.
- The voices in `voices/` were designed with VoxCPM2 from a text description; no real person was recorded.
- New layer/caption/transition: add it to `engine/src/types.ts` and the matching component, run
  `npx tsc --noEmit` in `~/.video-studio/engine` after `python setup.py`, and render a still to check it.
