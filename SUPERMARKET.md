# "I Built a Supermarket From $0" — long-form YouTube video (separate from the daily Shorts)

Owner's request (2026-12-12): new idea, supermarket from zero, NO viewer vote options, 10–12 minutes, English,
same look as the restaurant series (2D cartoon, first-person girl narrator, money + day HUD, captions synced from the
voice model's word timings), HORIZONTAL 16:9 for a normal YouTube video (not a Short).

Folder: episodes/sm01_supermarket (horizontal: scene.py sets ITW_W=1920 / ITW_H=1080 before importing the engine).
Build: python3 tts.py [ids...] -> NPROC=2 python3 render2.py all -> python3 audio2.py -> concat -> engine/mux.sh ->
two-pass x264 ~950k (-tune animation) so the file stays under GitHub's 100 MB limit.
Narrator Mia = af_heart speed 1.0. Other voices: Mr. Grumble bm_george, Mrs. Rose bf_emma, Mayor am_adam, Farmer Joe am_michael.

| Video | Story | Length | File | Status |
|-------|-------|--------|------|--------|
| 1 | $0 → Grandma's apples in a wagon → Farmer Joe veggies → tiny alley shop. Problems: 1 nobody came (arrow sign + free apple slices), 2 freezer broke on hottest day (milkshakes), 3 Mega Mart rival (kindness + bike delivery + farm-fresh), 4 storm leaks roof (neighbours fix it), 5 surprise health inspector + Sam's toy robot mouse (perfect score), 6 lost boy Max in aisle 3 (microphone), 7 festival food for 1,000 + dead van battery (Mr. Grumble drives it, friends not rivals). Finale: $20,000 → Mia's Supermarket | 10:19 | videos/sm01_supermarket.mp4 (thumbnail covers/sm01_supermarket.jpg) | READY, not posted (made 2026-12-12) |
