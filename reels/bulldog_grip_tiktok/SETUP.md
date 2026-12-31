# TikTok "BENCH" automation: Chrome runbook

Goal: someone DMs "BENCH" on TikTok and ManyChat sends the free 100KG Bench Blueprint.
For a Claude session running on the user's computer with Claude in Chrome (ManyChat, TikTok and Metricool signed in).
Sign-ins, passwords, verification codes and permission grants are for the user to do.

## 1. Look before changing anything
- In ManyChat, open the live Instagram BENCH automation. Copy its messages, button labels and blueprint link.
  Do not edit it: it is live.
- Ask the user to connect TikTok in ManyChat (Settings > TikTok) if it is not connected. It needs a TikTok Business account.
- See whether TikTok offers a trigger for comments that can send a DM. Reports say it is limited to some countries,
  so do not assume it exists. If TikTok cannot be connected at all, stop and tell the user.

## 2. Build a new TikTok automation
- Name: `TikTok - BENCH`
- Trigger: a TikTok message contains `bench`. If the comment trigger exists, add it too, keyword `bench`.
- Message 1: "Hey! Here's your free 100KG Bench Blueprint 💪" plus the same link the Instagram automation sends.
- Message 2: "What's your current bench max? Reply with the number and I'll tell you where to start."
  Leave this out if the user will not be answering replies.
- Show the user the finished flow, then set it live once they agree.
- Test by messaging "bench" from a second TikTok account and opening the link.

## 3. Post the videos
- Connect TikTok to Metricool: https://app.metricool.com/brands/connections?blogId=8315051
- Videos: `reels/bulldog_grip_tiktok/out/bulldog_grip_tiktok_v1.mp4` to `v5.mp4`.
- Do not post until the automation has passed its test.

Captions, all ending with `DM me "BENCH" and I'll send you my free 100KG Bench Blueprint.`
1. Do your wrists bend back when you bench? 👇
2. Have you tried the bulldog grip? Yes or no 👇
3. Tag a friend whose wrists fold on bench 👀
4. Do you use wrist wraps when you bench? 👇
5. What's your current bench max? 👇

Reply to anyone who comments "bench": `DM me the word BENCH and I'll send it straight over 💪`

If the comment trigger does exist, the Instagram versions in `reels/bulldog_grip/out/` ("Comment BENCH") can be used instead.
