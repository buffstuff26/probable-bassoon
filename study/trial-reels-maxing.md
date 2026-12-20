# Study: "The Art of Trial Reels Maxing" (@jon_yekar carousel)

Source: instagram.com/p/DgVj3oxiPPo, an 8-slide carousel (not a video). His results: 242 trials, 591K reel views in 60 days, 4,420 comments.

## The framework, slide by slide

| # | Pillar | What he does |
|---|--------|--------------|
| 2 | **Repost maxing** | Repost your best video ~20 times as trials. Each copy changes a little: speed it up 2–5% (1.05x), zoom in a bit, add a light colour tint, change the background, and keep your real voice. The same video got 110K views with one background and 3.6K with another. |
| 3 | **Hook maxing** | One video, many hooks. Swap the **text** hook, the **visual** hook (A/B first frame) and the **spoken** hook. **Change only the first 3 seconds and keep the rest the same.** Repost the trial with the most comments. |
| 4 | **Edit maxing** | Raw takes go to Claude, which cuts bad takes, adds captions, codes graphics and adds music/SFX. Fixes are a note like "cut the pause at 0:12". |
| 5 | **Volume maxing** | Claude posts with the trial toggle on and schedules **10 reels/day**. He posts nothing by hand. Each keyword has a ManyChat flow and a freebie page. |
| 6 | **Data maxing** | Check after 24 h. **0 views after 6 h → post it again.** Rank trials by **comments**, not views, and look at watch time too. The best trial is shared to the main page. Views per trial are heavy-tailed: 1 in roughly 50 trials gets 10–100K. |
| 7 | **Funnel maxing** | Keyword comment → automatic DM → **follow first, then send the freebie** (a follow-gate) → landing page. |
| 8 | Settings | Trial on, auto-share off, story off, Facebook off, highest-quality upload on. |

## How your pipeline compares

| Pillar | You today | Gap |
|---|---|---|
| Edit maxing | ✅ `/trialreels`: cut, caption, titles, CTA at 64% | None. You already do this. |
| Repost maxing | ✅ 5 variants (speed, mirror, zoom, eq, font, music) | Few copies per winner (5, not ~20). No background swap. |
| Hook maxing | ⚠️ Each variant changes *everything* | Hard to tell **which change won**. A hook test should change only the first 3 s. |
| Volume | ❌ 5 days between posts in a series, about 2–3 trials/day across all series | He posts about 4/day on average and up to 10/day. |
| Data | ❌ No feedback loop | Nothing ranks trials, re-posts the 0-view ones or promotes the winners. |
| Funnel | ⚠️ ManyChat set up by hand, no follow-gate | Add "follow first" to every keyword flow. |

## Your own numbers (Metricool, Oct 1 – Dec 9 2026)

**Keyword (CTA) reels, ranked by comments**, his north-star metric:

| Reel | Views | Comments | Comments / 1K views | Skip rate |
|---|---:|---:|---:|---:|
| Bench **leg drive** "most underrated tip" (Nov 4) | 53,872 | **112** | 2.1 | 34% |
| Bench **leg drive** Ep 1 "bench feel unstable?" (Nov 27) | 58,555 | **106** | 1.8 | 37% |
| Slack pull **giveaway** "10 free assessments" (Nov 18) | 38,197 | 74 | 1.9 | 34% |
| **Bulldog grip** (Dec 8) | 96,758 | 63 | 0.7 | 35% |
| Bench "underrated tip" (Nov 10, no CTA) | 45,396 | 56 | 1.2 | 37% |
| Bulldog **giveaway** "10 lifters" (Nov 19) | 99,130 | 54 | 0.5 | 35% |
| Bench **feet slide** trial (Dec 2) | 26,342 | 37 | 1.4 | 38% |
| "HIP" deadlift (Oct 15) | 7,894 | 30 | **3.8** | 37% |
| *Typical trial Nov 24 – Dec 9 (~17 reels)* | *~2–4K* | *0–3* | *<1* | *30–55%* |

Meme reels (cat 411K, "issue" 648K) get huge views but only 0.2–0.6 comments per 1K and no keyword, so they build no leads. **Don't judge by views.**

### What the data says
1. **Bench (leg drive, grip) is your winning topic.** It holds the top 2 by comments and 5 of the top 7 keyword reels. Deadlift trials (BRACE, SLACK PULL, DEADLIFT) mostly sit at 2–4K views and 0–1 comments.
2. **The giveaway frame works** ("selecting 10 people for a free assessment"): 74 and 54 comments. Test it as a *hook* on your bench winners.
3. Your winners already exist, so **repost them** (Jon's slide 2). Leg drive (Nov 4) and Bulldog (Dec 8) are the best candidates for 10–20 remixed trials with `remix.py`.
4. **Skip rate is your hook score.** It measures the first 3 s, so it is the number to compare across hook-only variants. Under 35% is good for you and over 45% is a weak hook.

## Action plan (apply)

1. **Re-trial the winners (this week).** Remix *Bench leg drive (Nov 4)* and *Bulldog grip (Dec 8)* into 10 trials each with `remix.py`. Swap only the hook banner and first-frame crop; keep speed/tint variation small (1.02–1.05x, light tint). Hooks to test:
   - "Why your bench is stuck at 80kg"
   - "591 lifters asked me this" style social proof
   - "Stop benching like this ❌"
   - Giveaway: "Picking 10 lifters for a free bench check"
   - Question: "Do your feet slide when you bench?" (already proven, 26K)
2. **Volume: 2–3 trials/day**, not one every 5 days. Use your existing slots plus new ones. Stagger series so each topic gets one new hook per day.
3. **Data loop (every morning, `/trialreels` step 7b):** pull Metricool reel rows and rank trials ≥24 h old by comments, then comments/1K views, then skip rate.
   - Top trial of each series → **share to main grid** (manual in IG app: "Share with everyone").
   - Trial with <100 views after 24 h → re-post the same file with a new hook.
   - Hook with the lowest skip rate → reuse it as the spoken hook in the next shoot.
4. **ManyChat:** add a follow-gate ("follow first, then I'll send it") to BENCH, BULLDOG, SLACK PULL, BRACE, DEADLIFT and SQUAT.
5. **Shoot more bench content.** Episode 2, 3… of "60 → 140kg bench" continues your best-performing series.

## Update: "New Rules of Trial Reels 2027" (@ashharrisprod carousel)
Some of the advice above (hook-only variants, re-posting the same file) is now risky. New rules:
- **Copies get killed**: ~30% of near-duplicates are capped/flagged; median views on copies fell 532 → 9.
- **<30% shared footage** between versions; change the body, not just the hook. Reuse <9 s of a 30 s reel.
- **Unique caption every time**: 93% pass vs 62% for copied captions.
- **Shorter wins**: <15 s passes 97%, <30 s 95%. All current reels are 30–89 s.
- **Spacing**: ≥3 h between versions, most different cut first, up to 30 trials/day.
- **Winners**: keep in trials while +25%/day; retest after 60 days with a fresh caption.
- **Stalls at 0**: pause 24 h.
- **Shoot for it**: 4–5 hooks plus spare takes and cutaways per topic.

Implemented: `render.py` variants accept `use:[block indices]` for different bodies; `tools/trial_reel/overlap.py`
measures shared footage between rendered variants (current brace v1–v3: 46–100% shared, so they break the rule).
Captions in the Metricool queue were de-duplicated on 20 Dec 2026.
