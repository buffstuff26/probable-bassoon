---
name: editreel
description: Edit raw talking-head footage into one finished Instagram reel with the 7-step system (hook, rough cut, subtitles, music, b-roll, transitions, call to action). Use when the user runs /editreel, or shares raw footage or a Drive link and wants a reel edited. For 5 trial-reel variations of an already finished video, use /trialreels instead.
---

# /editreel

Learned from @aidendjohnston's "how I edit reels with Claude Code" and fitted to this repo's tools.
Input: raw clip(s) (Drive link or files), the topic, and optionally b-roll, a song and a comment keyword.
If there is no keyword, work it out from the topic and existing ones (BRACE, SLACK PULL, DEADLIFT, BENCH, SQUAT, UNRACK).
Work in the scratchpad, one folder per job. Download from Drive as in step 1 of `/trialreels`.

## 1. Hook
- Read `hooks.md` (next to this file). Pick the 3 patterns that fit the topic best.
- Compare them with Calvin's own best reels: Metricool `getAnalyticsDataByMetrics`, brand 8315051, last 90 days,
  metrics IGRE03 caption, IGRE06 url, IGRE23 views, IGRE30 skip rate (lower is better), IGRE27 retention, IGRE12 saves.
  Judge by skip rate and saves as well as views; ignore reels with under 500 views. The same video reposted can get
  wildly different views, so treat this as a hint, not proof.
- The spoken first line matters as much as the text. If a stronger opening line exists later in the raw footage, start
  with it. Use the winner; give the other 2 in the report. Never put analytics numbers in the repo (it is public).

## 2. Rough cut
```
python3 tools/trial_reel/transcribe.py <job> raw1=<file> ...     # words
python3 tools/trial_reel/align.py      <job> raw1=<file> ...     # exact word times (what WhisperX does)
python3 tools/trial_reel/rough_cut.py  <job>/raw1.json           # numbered words, fillers, retakes, keep list
```
Cut every breath, pause, filler and false start. If a line is said twice, keep the better take: complete, fluent and
confident; look at frames of both if the words are equal. The renderer closes pauses over 0.18 s down to about 0.12 s.
Never cut words in a way that changes what Calvin meant.

## 3. Subtitles
Automatic with `"style": "clean"`: same transcript, up to 3 words at a time, capitals, white with a black outline, at
75% height. Read every caption for mishearings and correct them in `fix` (lift names, kg numbers, "slack", "wedge").

## 4. Music
- Set `"music": "<file>"` and `music_start` (seconds). Match the vibe to the topic: hype, uplifting, emotional, tense, fun.
- Use a song Calvin supplies. The YouTube hosts yt-dlp needs are not in this environment's allowed network.
- A song baked into the file can be muted or claimed, and business accounts have fewer licensed songs. For trending audio,
  tell Calvin to add it in the Instagram app instead. Never commit songs to this public repo.
- With no song, the renderer makes a plain beat (`bpm`, `root`); say so in the report.

## 5. B-roll
- Look at every supplied clip (frame tile), rename it to what it shows, and sort: Calvin talking to camera = raw take;
  reusable lift or gym shot = b-roll; only useful for this reel = this job's folder.
- Show the thing as he says it: each `popups` entry runs from word `word` to word `to`. Framed for screenshots, images and
  comparisons; `"full": true` for lifting footage. Never cover the body part being taught while he demonstrates it.
- Web screenshots: Playwright, phone-width viewport, only sites the network allows. Credit photos that need it on screen.

## 6. Transitions
Hard cuts and an occasional zoom only, no fancy effects. Something should change every 3 seconds. The renderer zooms on
cuts by itself and prints `nothing changes for >3s: ...`; fix each stretch with a popup, b-roll or a new block, unless it
is a demo rep that must stay unbroken.

## 7. Call to action
`cta` in the variant: `Comment "<KEYWORD>" for my free\N<blueprint name>`. It shows at 64% of the video (Calvin's rule,
do not move it to the end). Keep framed popups out of that window; the renderer warns on overlap. During the hook (first 6 s) give framed popups `"y": 440` or more, so they do not slide under the hook box.

## Render
Write `reels/<name>/edl.json`:
```json
{"name": "x", "style": "clean", "keyword": "BENCH",
 "sources": {"raw1": "<file>"}, "words": {"raw1": "<job>/raw1.json"}, "fix": {"raw1": {"12": "slack"}},
 "blocks": [{"src": "raw1", "keep": [[0, 30]], "title": ""},
            {"src": "raw1", "keep": [[35, 60], [64, 80]], "title": "1: Grip"}],
 "popups": [{"file": "<img or video>", "src": "raw1", "word": 40, "to": 48, "w": 760, "y": 330, "tilt": -2},
            {"file": "<lift.mp4>", "start": 3, "src": "raw1", "word": 66, "to": 78, "full": true}],
 "music": "<song.mp3>", "cards": {},
 "variants": {"1": {"sp": 1.05, "mir": false, "zoom": 1.0, "eq": "eq=brightness=0.02:contrast=1.04", "font": "DejaVu Sans",
   "cap_y": 1440, "acc": "E04038", "cold": null, "bpm": 86, "root": 47, "hook": "Line one\\Nline two",
   "cta": "Comment \"BENCH\" for my free\\N100kg bench blueprint"}}}
```
`python3 tools/trial_reel/render.py reels/<name>/edl.json <job>/work <job>/out 1`

## Calvin's own look (use this unless he asks for another)
Matches his Bulldog grip reel: small lowercase captions, big three-line title for 2.8 s, no labels, no music, animated CTA.
Copy `reels/rack_height/edl.json`. It sets `caption.lower`, `music: false`, `level: true`, empty `hook`/`cta`, and `overlays`
with the title and CTA lettering lifted from that reel (`tools/trial_reel/assets/`). CTAs exist for "Bulldog" and "Rack".
Structure: title and promise, why it matters, how to do it, right vs wrong demo, a real set with the CTA over it, "follow for more".
Put a comma in `fix` where a caption should break. The CTA word on screen must match the word he says, if he says one.

## Check before showing it
1. `python3 tools/trial_reel/verify.py <out>` shows no fillers, repeats or clipped words. For a bad edge set `times`.
2. Look at a one-frame-per-second tile and full-size frames of the hook, each label, each popup and the CTA: nothing
   overlaps, no face or working joint is covered, captions are spelled right.
3. Length: aim for 30 to 60 s. No warnings left from the renderer, or explain why.

Then send the video with: hook used and 2 alternatives, length, what was cut, music, anything not verified.
Only publish or schedule in Metricool when Calvin says so. Commit the EDL; commit the video only if it is being scheduled
(Metricool fetches it from the public repo, see `/trialreels` step 6).
