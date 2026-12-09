# In This World — daily Shorts playbook

Channel: **sheesh no** (YouTube) · **@sheeshno7** (Instagram) · TikTok posted by the owner by hand.
Two series: **In This World** (afternoon, 1 per day) and **What If** (night, 1 per day — see the What If section).
Every run follows this file exactly.

## Hard rules (owner's standing requirements)
1. **Voice over must be perfect, captions exactly synced to it.** Generate narration ONLY with `engine/voice.py`
   (`timed_line`, full-quality fp32 Kokoro patched for durations; aligns merged words) and drive captions from
   `vo/timing.json`. Never estimate word times. Load narration/laugh WAVs into the mix ONLY with
   `audiomix.load_voice()` (they are 24 kHz; the mix is 44.1 kHz — skipping the resample plays the voice 1.8x
   too fast; this bug shipped in Part 1 once). Master with `audiomix.master()` (voice untouched, bed ducked)
   and mux with `engine/mux.sh` (two-pass linear loudnorm). Never tanh/clip the voice.
   Before the full render check tts.py output: every line "ok", no CLIP?/CUT?.
2. **Roblox-like 3D blocky game look** (engine3d + kit): blocky avatars, checker floor, name tags, chat bubbles,
   power/HUD toasts. Original characters only: no Roblox logo, name, Robux, official UI or the official "Noob" design.
   Never write "Roblox" in titles, captions or tags.
3. **Length 61–70 s** (TikTok rewards need ≥ 60 s) including the end card. Vertical 1080×1920, 30 fps.
4. **Every episode ends with the subscribe/follow end card** (`engine/endcard.py` + `engine/concat_end.sh`),
   voice line "Subscribe and follow for part N!" and caption "PART N TOMORROW!" (N = next episode number).
5. **Kid-friendly, exciting**: bright colours, pops, shakes, sparkles, comedy beats, a twist, happy ending.
   No violence beyond cartoon slapstick, no scary or mean content beyond light teasing that gets resolved.
6. **One episode per day.** Not "Made for kids" on YouTube (owner's decision): `made_for_kids: false`.
7. **Never post without the owner's explicit "post" / "yes" in the chat for that episode.**
   Make the video, send it to her, wait. If she is not there, leave it ready and say so.
8. Each story must be NEW: check STORIES.md, then add the new one to it.

## Daily run, step by step
1. `bash setup.sh` (installs packages, downloads + patches the voice model to ~/models).
2. Pick a new premise ("In this world, everyone ___ … except him/her") from the idea bank in STORIES.md
   or invent one. Same series cast: Noob (grey, the underdog hero), Zoomy, SkyKid, Blaze, Titan.
3. Copy the template: `cp -r episodes/ep02_superpower episodes/epNN_slug` (delete its vo/ and out/).
   Write `lines.py` (about 16 short punchy lines, ~45 s of speech, hook in the first line,
   twist around 70 %, last line asks viewers a question + "Comment below!").
4. `python3 tts.py` — every line must print OK (word count matches). Rephrase any MISMATCH line
   (avoid digits, hyphenated words and symbols in narration; spell numbers out).
5. Edit `shots.py`: SPEC (shots, line gaps, tails) and the shot functions. Reuse kit helpers
   (person, world, sc_aura, tag, bubble_at, toast, fire, lightning, speed_lines, dust, flash, camkf…).
   Arm convention: arm=(pitch_forward, roll) where NEGATIVE roll lifts the arm outward, ~2.7 = straight up.
6. Check frames BEFORE the full render: `python3 preview.py out/check.jpg <shot> <fraction> ...` and look at it.
   Fix: faces hidden by effects, captions (y≈470) covering faces, characters cut off, trees blocking camera.
7. `python3 render2.py all` (≈3 min) + `python3 audio2.py`, then mux exactly as in the template
   (concat shots, loudnorm I=-14, aac 192k).
8. End card + concat: `python3 ../../engine/endcard.py out/end.mp4 "Subscribe and follow for part N!" "PART N TOMORROW!"`
   then `bash ../../engine/concat_end.sh out/episode.mp4 out/end.mp4 ../../videos/epNN_slug.mp4`.
9. Cover: adapt `cover.py` (big 2-line hook text at top, hero moment in the middle, 9:16) → `covers/epNN_slug.jpg`.
10. Commit + push videos/ and covers/ and the episode folder. Public file URL:
    `https://raw.githubusercontent.com/in-this-world-shorts/in-this-world-shorts/main/videos/epNN_slug.mp4`
11. Send the owner the video + cover, plus ready-to-paste text for YouTube / TikTok / Instagram (format below),
    and ask: "Reply **post** and I'll put it on YouTube and Instagram."
12. Only after she says post: Windsor.ai for Social Media
    - YouTube: `upload_video` on account 173314: video_url, title (≤100 chars, ends with #shorts),
      description, tags, `made_for_kids: false`, `privacy_status: public`, category_id "24" (Entertainment).
    - Instagram: `create_video_post` on account 17841412999237368: video_url, caption, cover_url (raw cover jpg),
      `is_ai_generated: true`, share_to_feed true.
    - TikTok: give her the file + caption to post in the app (Windsor cannot post publicly to TikTok).
    Then report the links. Update STORIES.md (posted date).

## YouTube upload limit
Windsor.ai free plan: **1 YouTube upload per day** (resets midnight Pacific = noon Dubai). If STORIES.md shows
any "YOUTUBE PENDING" episode, tell the owner the backlog and ask which ONE to upload to YouTube today; send the
others' files so she can upload them in the YouTube app herself if she wants. Instagram has no such limit.

## Text formats
- YouTube title: `In This World, Everyone ___… Except Him 😳 #shorts`
- YouTube description: 2-line story tease, "What would YOU do? Comment below! 👇", "🔔 Subscribe for a new In This World story every day!",
  then 3 hashtags: #inthisworld #animatedstory #<topic>
- YouTube tags: 8–10 search phrases (in this world, <premise>, noob story, animated story, …)
- TikTok caption: hook + "Wait for the ending 🤯" + question + "Follow for part N!" + 5 hashtags:
  #inthisworld #animatedstory #<topic> #fyp #viral
- Instagram caption: hook, 2-line tease, question, "Follow @sheeshno7 for part N! 🔔", then exactly 5 hashtags
  (Instagram caps at 5): #inthisworld #animatedstory #<topic> #reels #viral

## What If series (night)
Template: `episodes/wf01_egypt_3026` (voice bm_george, documentary tone; audio_wf.py = cinematic Egyptian-style bed —
make a fitting bed per topic). Structure the owner asked for, ~61–66 s:
1. **Hook 0–3 s**: the most impressive shot first + big title "WHAT IF …?" No slow intro.
2. **Build curiosity**: 3 creations as a countdown #4 → #2, each more impressive (toast label "#N" + name, bottom).
3. **Tension beat** (dark, heartbeat, riser) then **the most surprising creation #1** with the biggest effects.
4. **Choice**: split screen "1" vs "2", "WHICH ONE WOULD YOU CHOOSE?", last line
   "Comment one or two below, and follow for more what ifs!" (this is its subscribe/follow ending; no Noob end card).
Real cultures/history: respectful, no stereotypes, real facts correct, fiction clearly "what if".
Log What If episodes in STORIES.md (What If table). File names: `wfNN_slug`.
