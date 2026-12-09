# "I Started a Restaurant From $0" — vote series (separate from the daily In This World episodes)

Format (owner's request): 2D cartoon, English, first-person girl chef narrator (Kokoro af_heart, speed 1.1),
90–120 s, captions synced from the voice model's word timings, money + day HUD, ends with TWO choices
(Option A / Option B) for viewers to vote on in the comments, then a subscribe/follow end card.
The next part continues from whichever option wins the vote.
Template: episodes/rs01_from_zero (bash setup.sh, then bash make.sh; cover.py). Voice via engine/voice.py, mix via audiomix.load_voice/master, mux via engine/mux.sh (see PLAYBOOK rule 1). Video: videos/rsNN_slug.mp4, cover: covers/rsNN_slug.jpg

| Part | Story | Vote options at the end | Video | Status |
|------|-------|-------------------------|-------|--------|
| 1 | $0 → cardboard-box pancake stand, pigeon steals pancake, hungry kid starts a huge line, $50 → upgrades, Day 2 $100, rival Mega Burger truck arrives, boss laughs | A: hire first helper (cook twice as fast) · B: buy a food truck | videos/rs01_from_zero.mp4 | READY, waiting for owner (not part of the daily run) |
