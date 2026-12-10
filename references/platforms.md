# Platforms: TikTok, Instagram Reels, YouTube Shorts

Verification note: platforms rarely publish pixel-exact UI overlays. Safe-zone numbers below come from third-party guides (they roughly agree) and are rounded conservatively. Preview the real upload before publishing; overlays are not part of the exported file.

## 1. Technical spec (one master file for all three)

| Item | Value |
|---|---|
| Resolution / aspect | 1080 x 1920, 9:16 (never upload below 720 x 1280) |
| Frame rate | 30 fps default; 60 fps only for fast screen/gameplay motion. Keep constant (CFR). 24 fps feels cinematic but is rarely needed |
| Container / codec | MP4, H.264 (High profile, yuv420p), AAC-LC audio, 48 kHz stereo |
| Video bitrate | 8-12 Mbps for 1080x1920 at 30 fps *(approx.)*; platforms recompress, so feed a clean source. Remotion: `--codec=h264 --crf=16` to `18` |
| Audio bitrate | 128-192 kbps AAC *(approx.)* |
| File size | Keep under ~250 MB *(approx.)*; a 30 s master at 10 Mbps is about 40 MB |
| Color | SDR Rec.709, sRGB graphics. Avoid HDR unless needed |
| Metadata | `-movflags +faststart` so it starts playing before full upload |

## 2. Duration

| Platform | Max length *(check in-app, limits change)* | Sweet spot for this skill |
|---|---|---|
| TikTok | Varies by account: 3 min typical, up to 10 min for many, longer uploads exist (sources disagree) | 15-35 s; 45-60 s for story/tutorial |
| Instagram Reels | 3 min in-app recording (since Jan 2025); longer uploads possible | 15-30 s; 45-60 s max for cold audiences |
| YouTube Shorts | 3 min (since Oct 2024) | 20-45 s; loops reward 15-30 s *(approx.)* |

Rule for the director: default to 30 s; go to 45-60 s only when the content has real beats to justify it. Never exceed 60 s by default.

## 3. Audio loudness

Platforms normalize loudness; none publishes a hard target for Reels/TikTok. Sources disagree between -10 and -16 LUFS.
- Integrated loudness: **-14 LUFS** for the full mix *(approx.; middle of the -12..-16 range)*.
- True peak: **-1.0 dBTP** max (some guides say -1.5; use -1.5 if the track is heavy in bass).
- Voice-over should sit around -16 to -14 LUFS alone; music bed 12-18 dB below the voice during speech (about -28 to -30 LUFS) and duck with 150-300 ms attack.
- Loudness range kept tight (LRA under ~7 LU) *(approx.)* so phone speakers stay intelligible.
- Design for sound-off: 40-70% of views may start muted (unverified claim from blogs), so every spoken line is also on screen.
- Check with `ffmpeg -i out.mp4 -af loudnorm=I=-14:TP=-1.5:LRA=7:print_format=summary -f null -`.

## 4. Cover / thumbnail

- Cover is a still from the video or an uploaded image at 1080 x 1920; the profile grid crops it (Instagram grid shows 3:4 or 4:5 crops, so keep key text in the central 1080 x 1350 area *(approx.)*).
- Put the title (2-5 words, 100+ px font) inside the universal safe box.
- Make frame 0 meaningful: it is often used as the auto cover. Hook text visible from frame 0.
- Shorts: thumbnail is rarely shown in the feed; choose a frame, or upload a custom one from desktop.

## 5. Safe zones on a 1080 x 1920 frame

Values are the UI-covered bands in px, measured from each edge *(approx.; third-party measurements)*.

| Platform | Top | Bottom | Right rail | Left |
|---|---|---|---|---|
| TikTok | 110-130 | 320-480 (caption, username, sound ticker; up to 480 when long caption) | 120-140 (like, comment, share, avatar) | 60 |
| Instagram Reels | 210-250 (header, tabs) | 310-440 (username, caption, audio) | 84-120 | 60 |
| YouTube Shorts | 120-200 (search, channel bar) | 300-480 (title, subscribe, channel) | 96-140 | 60 |

Overlap of the worst case on each edge (maximum of the three, rounded up):
- Top: 250. Bottom: 480. Right: 140. Left: 60 (use 80 for symmetry).

### Universal safe box (all text, captions, logos, CTAs live inside)

```
x: 80 .. 940     (width 860; left margin 80, right margin 140)
y: 250 .. 1440   (height 1190; top margin 250, bottom margin 480)
```

- Box center: x = 510, y = 845. Center text on x = 510 if you want it optically centered between rail and left edge; centering on 540 is acceptable if width stays under 800.
- Conservative variant for tiny phones and long captions: x 100..920, y 270..1420.
- Backgrounds, video, color, and non-essential decoration may bleed to the full 1080 x 1920.
- Faces: keep eyes between y = 350 and y = 1000; mouth/face never under y = 1440.
- Never place a key object in the right 140 px column between y = 900 and y = 1600 (action rail).

## 6. Caption placement norms

| Caption type | Vertical band (top edge to bottom edge) | Notes |
|---|---|---|
| Hook / headline text | y 300-600 | Top third, inside the box; first 3 s |
| Word-by-word or phrase captions (main) | y 1000-1300; anchor center line near y = 1150 | Lower-middle: clear of bottom UI (starts ~1440), still near eye level |
| Lower-third labels, sources | y 1250-1420 | Never below 1440 |
| CTA end card | y 700-1100 | Centered, large |

- Do not place captions at y > 1440: they collide with username/caption on every platform.
- Do not use the top 250 px for text.
- Keep one caption position for the whole video; moving it every cut hurts reading.
- Stroke 6-10 px dark outline or a 60-80% black pill behind text to keep contrast over any footage. Minimum contrast ratio 4.5:1.

## 7. Platform-specific behavior to plan for

- TikTok: strongest with trending audio and native-feeling, rough-edged style; text over video must clear the long-caption area (up to 480 px from the bottom).
- Reels: top header is the tallest overlay (about 210-250 px); heavier on polished visuals; shares and sends weigh heavily in distribution.
- Shorts: loops count as repeat views, so a seamless loop helps; the subscribe button and title sit bottom-left.
- Export one master and verify on all three; do not make separate exports unless the safe-zone preview fails.

## Sources

- Adaptly, social media safe zones 2026 guide (per-platform pixel margins, 900x1400 cross-platform box): https://adaptlypost.com/blog/social-media-safe-zones-2026-complete-guide
- Reap, safe zones for Shorts, Reels and TikTok (warns there is no permanent pixel box; preview each upload): https://reap.video/blog/short-form-video-safe-zones
- Adobe Express, social safe zones help: https://helpx.adobe.com/express/web/publish-and-share/share-to-social-media/optimize-your-design-for-social-media-using-social-safezones.html
- Jon Loomer, TikTok and Reels safe-zone templates: https://www.jonloomer.com/tiktok-instagram-reels-safe-zones-templates/
- Sprout Social, video specs guide: https://sproutsocial.com/insights/social-media-video-specs-guide/
- SocialPilot, video sizes and limits (Reels 3 min since Jan 2025): https://www.socialpilot.co/insights/social-media-video-sizes-cheat-sheet
- Tella, social publishing requirements (Shorts 3 min, TikTok varies): https://www.tella.com/docs/help/sharing/social-publishing-requirements.md
- Hootsuite, ideal video length: https://blog.hootsuite.com/social-media-video-length/
- Loudness: DEV Community, LUFS -14 for Reels/TikTok/Shorts: https://dev.to/arthurvalle1_a2586dd2b4bc/mastering-for-reels-tiktok-and-youtube-shorts-the-lufs-14-standard-2ck5
- Loudness presets overview: https://www.opus.pro/blog/best-loudness-normalizers
- Export settings reference: https://thepostflow.com/post-production/post-production-workflows/export-settings-youtube-instagram-tiktok/
