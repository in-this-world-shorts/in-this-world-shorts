# "I Started a Restaurant From $0" — vote series (separate from the daily In This World episodes)

Format (owner's request): 2D cartoon, English, first-person girl chef narrator (Kokoro af_heart, speed 1.1),
90–120 s, captions synced from the voice model's word timings, money + day HUD, ends with TWO choices
(Option A / Option B) for viewers to vote on in the comments, then a subscribe/follow end card.
The next part continues from whichever option wins the vote.
Owner's rule for every part after Part 1: each part has a big PROBLEM/EVENT in the middle (a surprise that goes
wrong and gets fixed) to add drama and make the video longer: aim for 1:45–2:00 (max 2:00). Structure:
1) recap hook (0–3 s: "Last time you voted A/B…" + the winning choice happening), 2) things go great (money up),
3) THE PROBLEM (music turns tense, money drops, hero sad/shocked), 4) clever comeback + win (money up, cheering),
5) cliffhanger + new A/B vote, 6) subscribe/follow end card. Never repeat a problem; log it in the table.
Problem ideas (use, then mark used): kitchen fire alarm / stove breaks · power cut at the busiest hour (USED Part 2) ·
a food critic shows up secretly · rival spreads a fake rumour · rainstorm floods the street · wind blows the flour away / flour runs out (USED Part 3) ·
huge order of 100 pancakes in one hour · a famous influencer visits · rival copies the secret recipe ·
health inspector surprise visit · broken food-truck tyre on the way to a festival · a cat steals the sign.

Template: episodes/rs01_from_zero (bash setup.sh, then bash make.sh; cover.py). Voice via engine/voice.py, mix via audiomix.load_voice/master, mux via engine/mux.sh (see PLAYBOOK rule 1). Video: videos/rsNN_slug.mp4, cover: covers/rsNN_slug.jpg

| Part | Story | Vote options at the end | Video | Status |
|------|-------|-------------------------|-------|--------|
| 1 | $0 → cardboard-box pancake stand, pigeon steals pancake, hungry kid starts a huge line, $50 → upgrades, Day 2 $100, rival Mega Burger truck arrives, boss laughs | A: hire first helper (cook twice as fast) · B: buy a food truck | videos/rs01_from_zero.mp4 | Instagram posted 2026-12-10 (media 18134432962873394). YouTube posted 2026-12-10 (ALz16BuVsoE). TikTok: owner |
| 2 | Voted A: hired helper Leo (flips two pancakes at once), Day 3 x2 speed, Mega Burger customers switch, $200 by lunch, boss stops laughing. PROBLEM: power cut at busiest hour, stove cold, customers leave, refund $50 → $150. Comeback: Leo's grandpa's camping stove, street pancake show, giant crowd, $300 best day. Cliffhanger: golden letter, Big Food Festival this weekend | A: enter the festival cooking contest (golden trophy) · B: rent a real shop with tables | videos/rs02_helper.mp4 (cover covers/rs02_helper.jpg, 1:48) | Instagram posted 2026-12-10 (media 17970971007237864). YouTube: uploaded by owner herself (YouTube app). TikTok: owner |
| 3 | Vote TIE (A+B): did both. Day 4 Big Food Festival, 50 cooks, $500 prize, Mega Burger boss enters. PROBLEM: gust of wind blows the flour bag away ($300 → $250), 10 min left. Comeback: fruit stand bananas, Grandma's flour-free banana pancakes, judge 10/10, win trophy + $500 ($750), boss claps. Rent real shop with tables (-$400 → $350), line around the block. Cliffhanger: famous TV chef invites her on her cooking show | A: go on the TV cooking show (get famous) · B: buy a food truck (pancakes for the whole city) | videos/rs03_festival.mp4 (cover covers/rs03_festival.jpg, 1:48) | READY, not posted (made 2026-12-11) |
