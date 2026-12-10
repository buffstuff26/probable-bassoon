---
name: trialreels
description: Turn raw talking-head footage plus a finished reference video (Google Drive folder link) into 5 Instagram trial-reel variations, then schedule them in Metricool 5 days apart. Use when the user runs /trialreels or shares a Drive folder of raw footage + reference video for trial reels.
---

# /trialreels

Input: a public Google Drive folder with raw clip(s) and a "Reference video" (the finished edit),
plus the comment keyword (e.g. BRACE, SLACK PULL, DEADLIFT). If no keyword was given, ask once.
Pipeline code lives in `tools/trial_reel/`; each reel gets `reels/<name>/edl.json` + `reels/<name>/out/`.

## 1. Download (scratchpad, one dir per job)
- List: `python3 -I -c "import gdown; [print(f.id,'|',f.path) for f in gdown.download_folder('<url>',skip_download=True,quiet=True)]"`
- Fetch each id: `curl -sL -o <name>.bin "https://drive.usercontent.google.com/download?id=<id>&export=download&confirm=t"`
  (drive.usercontent.google.com is allowed; googleusercontent doc hosts are not, so don't use gdown to download).
- `ffprobe` each file (duration, rotation). iPhone .MOV is HEVC with rotation; ffmpeg auto-rotates.

## 2. Transcribe
`python3 tools/trial_reel/transcribe.py <job_dir> ref=<ref.bin> raw1=<raw1.bin> ...` (large-v3-turbo, word timestamps).
If faster-whisper/av errors, `pip install -U faster-whisper av`.

## 3. Match the reference
- Print each transcript as numbered words (`i:start-end word`). Map every sentence in the reference to the raw clip + word indices it came from. Follow the reference's clip order closely.
- Tile reference frames (`fps=1/3,tile`) to copy its section titles and spot silent b-roll/demo shots (find them in the raw by frames; add as `{"src","t":[a,b],"silent":true,"card":...}`).
- Remove: stutters/repeats, restarted sentences (keep the last clean take), uh/um, filler "so", "basically", "okay", "lah", "and then" used as filler, dead air. Keep grammar intact.

## 4. Write `reels/<name>/edl.json`
Copy `reels/slack_pull/edl.json` as the template: `blocks` (keep ranges by word index, a top `title` per block),
`fix` (caption spelling: "fog lift"->forklift etc.), `cards`, `caption_keywords`, 5 `variants`.
Variants must differ (duplicate-detector hacks): speed 1.05–1.12, mirror on 2 of 5, zoom 1.0–1.08, brightness/contrast,
font, caption height, accent colour, music bpm/key, optional 1.5 s lift cold-open, and a different curiosity HOOK each.
CTA text must contain the keyword in quotes and "180kg deadlift blueprint" (or the relevant blueprint). The renderer
puts the CTA at 64% of the video (2/3 point) — do not move it to the end.

## 5. Render + fix cut points
`python3 tools/trial_reel/render.py reels/<name>/edl.json <work> <out> 1` then
`python3 tools/trial_reel/verify.py <out>/<name>_v1.mp4`.
Whisper word edges are often 0.2–0.5 s off where a filler runs into the next word, so leftovers show up as
fillers. For each one, test candidate start times by transcribing a 1.3 s window from each candidate and take the
first time whose first word is the wanted word; put it in `times` (`{"src": {"idx": [start, end]}}` = exact cut).
Iterate until verify shows no fillers/repeats (a leading "So" Whisper hears even inside the next word is its prior).
Then render all 5 and check a frame tile of each (titles, captions, CTA box, cards not overlapping).

## 5b. No raw footage? Remix the finished reel
For follow-up batches of an older reel that only exists as the finished edit in Metricool, download it from
`static.metricool.com` (media URL from `getScheduledPosts`) and write `reels/<name>/remix.json`
(see `reels/bulldog_grip/remix.json`): `cover_box` = where the old burned-in hook sits, `title_until` = when it
disappears. `python3 tools/trial_reel/remix.py reels/<name>/remix.json <work> <out>` trims the start, changes
speed/crop/colour, covers the old hook with a new banner and adds a CTA at 64%. Never mirror (burned-in text flips).

## Follow-up batches
When a series is running out, check `getScheduledPosts` for its last date and schedule the next batch
at the interval the user asks for (e.g. every 4 days), starting one interval after that last post, same time slot.
Existing slots: BRACE 10:07, DEADLIFT 11:07, SLACK PULL 18:07, BENCH 20:07.

## 6. Publish
- Copy outputs to `reels/<name>/out/`, commit, push to the session branch. Metricool fetches from
  `https://raw.githubusercontent.com/buffstuff26/probable-bassoon/<branch>/reels/<name>/out/<file>` (repo is public).
- Metricool (connector): `getBrandSettings` (brand 8315051, Asia/Kuala_Lumpur), `getScheduledPosts` to avoid
  clashing with existing trial reels, `getBestTimeToPostByNetwork`, then one `createScheduledPost` per video,
  first one tomorrow, 5 days apart, `instagramData.type = "TRIAL_REEL"`, autoPublish true.
  Create posts ONE AT A TIME and re-list after any interruption so nothing is double-posted.
- Caption format (matches the account's existing posts):
  `<short question or tag-a-friend line> 👇\n\nComment "<KEYWORD>" and I'll send you my free 180KG Deadlift Blueprint.`
  Use a different first line for each of the 5.
- ManyChat has no connector here: tell the user to add a comment-keyword automation for <KEYWORD> that DMs the
  blueprint link (or run this from a session on their laptop with the browser).

## 6b. Data loop (from study/trial-reels-maxing.md)
- Pull reels with `getAnalyticsDataByMetrics` (IGRE02 date, IGRE03 caption, IGRE23 views, IGRE07 comments,
  IGRE24 avg watch, IGRE30 skip rate) for the last 30 days.
- Rank keyword reels ≥24 h old by comments, then comments per 1K views, then skip rate (lower = better hook).
  Never rank by views alone: memes get views but no comments.
- Winner of each series → tell the user to "Share with everyone" in the IG app. <100 views after 24 h → re-post the
  same file with a new hook. Remix proven winners (≥50 comments) into 10–20 hook-only trials via `remix.py`
  (change only the first 3 s; small speed/tint changes).
- Cadence: aim for 2–3 trials/day across series, not one every 5 days.

## 7. Report
Table of the 5 videos (length, hook, CTA time) with Metricool dates/times, anything not verified.
