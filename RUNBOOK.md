# Shorts Studio – daily run book

One run = one original, hand-drawn animated story Short (≤ 60 s, 1080×1920) for a **US audience**,
verified, hosted, and scheduled on YouTube through **Metricool** for **4:00 PM America/New_York** the same day.
Everything is free and local: Kokoro TTS, Pillow drawing, numpy/scipy audio, FFmpeg, Whisper-tiny verification.

The owner chose **fully automatic** publishing. Publishing is final, so the quality gate below is mandatory:
**never schedule a video whose `verify.py` did not PASS.**

---------------------------------------------------------------------------------------------------
## 0. Pre-flight (≈3 min)
1. `cd /home/claude/shorts-studio && git pull -q` (repo: ninisworld-ops/shorts-studio, branch `main`).
2. `bash setup.sh` (installs Python deps, downloads Kokoro + Whisper models to /home/claude/models).
3. Month cap: Metricool **free plan = 20 published posts per calendar month**. Count this month's entries in
   `history/posted.json`; if already ≥ 20, stop and report "monthly cap reached".
4. Today must be Mon–Fri in America/New_York. If the 4:00 PM ET slot already has a post (`getScheduledPosts`), stop.
5. `JOB=/home/claude/jobs/$(date +%Y%m%d)-<slug>` – create it; all job files live there (not in git).

## 1. Find the story (≈10 min) – "best story prompt"
Goal: a story with a strong 2-second hook, clear stakes, one emotional peak and a twist/payoff.
1. Read `history/posted.json` and `history/learnings.md` – never repeat a premise, protagonist species,
   setting or twist from the last 30 posts; lean into what learnings say worked.
2. Research what is working *this week* (WebSearch, ~4 searches): e.g.
   "viral animated story shorts <Month YYYY>", "trending YouTube Shorts kids animation <Month YYYY>",
   upcoming US holidays/seasons in the next 7 days, and evergreen high-retention formats.
   Trends inform the *format and theme*; the story itself must be **100 % original**
   (no copyrighted characters, brands, songs or plots; no real people).
3. Proven archetypes for US family Shorts (rotate, don't repeat two days in a row):
   kindness-is-rewarded twist · small hero rescues · cute-spooky (monster/ghost turns friend) · lost & found ·
   underdog wins · funny misunderstanding · holiday magic · animal friendship · "wait for the twist" reveal.
4. Write `$JOB/brief.md`: logline, hook line, twist, emotional peak, target audience (kids/family vs teen),
   season tie-in, why it should perform. Pick the strongest of 3 candidate loglines.

### Script rules (retention)
- 105–135 narration words (fits ≈50–58 s). Max 60 s total including a 1 s tail.
- Line 1 = curiosity hook in ≤ 12 words ("Every night, Lily heard scratching under her bed…").
- Something must change on screen every 2–4 s (new shot, camera move, expression, effect).
- Exactly one twist/reveal in the last third; final line is a short, quotable moral or a loop back to the start.
- 1–3 short character lines (separate voices) – dialogue keeps viewers watching.
- Plain American English, easy words; no violence/gore, no fear that would upset small kids if made-for-kids.

## 2. Voices (≈3 min)
Write `$JOB/script.json` (format in `studio/tts.py` docstring) then `JOB=$JOB python3 studio/tts.py`.
Proven voices (Kokoro): narrator female `af_heart`; narrator male `am_michael`; woman `af_sarah` / `af_nova`;
boy `am_echo` + `rubberband=pitch=1.3:formant=shifted:pitchq=quality`; girl `af_nova` + pitch 1.19;
small creature `am_puck` + pitch 1.3; big creature/dragon `am_onyx` + pitch 0.78.
tts.py auto-fits to `max_total` (raises narrator speed ≤ ×1.15, then trims gaps). If it still fails, cut a sentence.
If a dialogue line is reported unclear, reword it (short common words) and re-run.

## 3. Visuals (≈25–40 min, render runs in background)
Style follows the `story-to-handdrawn-video` skill: **hand-drawn 2D**. Rotate the look so videos are not templated:
- *storybook night* (templates/scenes_snowy_christmas.py), *cute-spooky lighting* (templates/scenes_lily_monster.py),
  *epic golden fantasy* (templates/scenes_forbidden_door.py) – swap palettes, settings and characters every time.
- Drawing library: `studio/art.py` (primitives, Snowy rabbit, deer, bell, pine/hill/lights helpers),
  `studio/kit_bedroom.py` (girl, monster, bedroom, shadow), `studio/kit_castle.py` (boy, dragon, prince, castle sets).
  Create new characters by combining `blob/limb/eye/brows/mouth` – give each new character a consistent palette and
  render a character sheet first (`templates/charsheet_example.py`), view it, fix problems.
Workflow:
1. Copy the closest template to `$JOB/scenes.py`; set it to read `$JOB/timeline.json` (format `{total, lines}`).
   One scene per narration scene key; scene start = first line start − 0.15/0.2 s.
2. Render one still per scene into a contact sheet and LOOK at it (Read the PNG). Fix framing: faces visible,
   nothing important under the top caption band (y≈250–450) or the bottom 300 px (Shorts UI).
3. Captions: clip every caption's end to (next caption start − 0.25 s) so fades never overlap two captions.
4. Title card for the first ~3 s (big, bright, 3–6 words) – this is the scroll-stopper.
5. Render: `JOB=$JOB nohup python3 studio/render.py $JOB/scenes.py $JOB/video_silent.mp4 > $JOB/render.log &` and poll.

## 4. Sound (≈5 min)
Copy the closest audio template (`templates/audio_*.py`: piano_puppy = warm/kids, spooky, epic_fantasy, christmas)
to `$JOB/audio.py`, set D to `$JOB`, re-time cues to this story, and run it. It must write
`mix.wav, voice_track.wav, music_stem.wav, sfx_stem.wav`. Original synthesized music only.
Check per-line margins (voice ≥ 5 dB above music+sfx); duck harder or lower cues that cover words.

## 5. Master + quality gate (mandatory)
```
JOB=$JOB python3 studio/master.py $JOB/video_silent.mp4 $JOB/mix.wav $JOB/final.mp4
JOB=$JOB python3 studio/verify.py $JOB/final.mp4      # must print PASS
```
Gates: 1080×1920 H.264 + AAC, ≤ 60 s, −16…−12.5 LUFS, peak < −1 dBFS, narration word-match ≥ 90 % on the FINAL
audio (Whisper tiny), stems fit R² ≥ 0.95 (proves voice + music are really inside), music present, every line ≥ 3 dB
above background. Also pull 8 frames from final.mp4 into a contact sheet and look at them.
If FAIL: fix and re-run (max 2 attempts). Still failing → do NOT publish; write the reason to
`history/failures.md`, push, and notify the owner.

## 6. Thumbnail
Render a 1080×1920 frame (best emotional moment + 3–5 word title) to `$JOB/thumb.jpg` (JPEG, < 2 MB).
Metricool only applies custom Short thumbnails on verified channels where YouTube enabled them; if Metricool
rejects `videoThumbnailUrl`, retry without it (use `videoCoverMilliseconds` of the best frame instead).

## 7. Metadata for reach (US)
- **Title** (≤ 60 chars, curiosity + emotion, 1 emoji at end, no false claims). Patterns that work:
  "He Shared His Last Sandwich… Then This Happened ❤️", "The Monster Under Her Bed Was Actually… 😱".
- **Description**: line 1 = hook sentence repeating key search words; 2–3 sentence summary; CTA
  "Follow for a new animated story every weekday!"; line "Story, art, voices and music made with AI tools.";
  then 3–5 hashtags: `#shorts #animation #storytime` + 1–2 niche (#kindness #cutepuppy …).
- **Tags** (10–15): story keywords, "animated short story", "kids story", "bedtime story", "moral story",
  character/setting words, season words.
- **category**: `FILM_ANIMATION`.
- **madeForKids**: follow YouTube's rules – animated stories aimed at children (kid/animal heroes, simple language,
  nursery tone) → `true`. Family/teen-aimed (spooky, epic fantasy, mature themes) → `false`. Record the reason.
- **isAiGeneratedContent**: `false` for clearly cartoon, non-realistic content (YouTube's disclosure targets
  realistic synthetic media); set `true` if anything could look like real people/events.

## 8. Host + schedule (Metricool, brand blogId **8514617**, YouTube connected)
1. `JOB=$JOB python3 studio/publish.py $JOB/final.mp4 $JOB/thumb.jpg` → JSON with public URLs.
2. Call Metricool `createScheduledPost` with `blogId: "8514617"`, `date: "<YYYY-MM-DD>T16:00:00-05:00"` (EST; use
   −04:00 during US daylight time), and `info` JSON:
```json
{"autoPublish": true, "draft": false, "text": "<description>",
 "publicationDate": {"dateTime": "<YYYY-MM-DD>T16:00:00", "timezone": "America/New_York"},
 "providers": [{"network": "youtube"}], "media": ["<video_url>"],
 "youtubeData": {"title": "<title>", "type": "short", "privacy": "public", "tags": [...],
                 "category": "FILM_ANIMATION", "madeForKids": <bool>, "isAiGeneratedContent": <bool>},
 "descendants": [], "firstCommentText": "<a question that invites comments>", "hasNotReadNotes": false,
 "mediaAltText": [], "shortener": false, "smartLinkData": {"ids": []}}
```
   (If madeForKids is true, comments are disabled by YouTube – leave firstCommentText empty.)
3. Confirm with `getScheduledPosts`. Metricool copies the video into its own storage at scheduling time
   (response `media` points to static.metricool.com), so the `media` branch can be overwritten by the next run.
   Do NOT send videoThumbnailUrl/videoCoverMilliseconds unless the channel is verified for Short thumbnails
   (otherwise Metricool rejects the whole request).
4. Log: `python3 studio/publish.py --log '{"date":..., "title":..., "slug":..., "archetype":..., "characters":...,
   "setting":..., "style":..., "madeForKids":..., "plannerUrl":..., "verify":{...}}'`, commit
   `history/` + `$JOB/brief.md, script.json` copied to `jobs/<date>-<slug>/`, push to `main`.

## 9. Learn (Mondays)
Use Metricool `getAnalyticsDataByMetrics` / `getBestTimeToPostByNetwork` (YouTube) for the last 2 weeks.
Write 3–5 bullet findings to `history/learnings.md` (which archetypes/titles/hooks got the most views, retention,
subs). If Metricool's best-time data shifts by ≥ 2 h for weekdays, update the slot here and tell the owner.

## Report at the end of every run
Title, scheduled time (ET and IST), Metricool planner URL, verify summary (word match, R², LUFS), and any problem.
