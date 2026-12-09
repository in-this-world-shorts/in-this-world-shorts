#!/usr/bin/env bash
# Build this What If episode: (voice already in vo/ via tts.py) -> shots -> audio -> mux -> out/episode.mp4
set -e
cd "$(dirname "$0")"
mkdir -p vo out
[ -f vo/timing.json ] || python3 tts.py 2>&1 | grep -v -i warn
python3 render2.py all
python3 audio_wf.py
ls out/shot*.mp4 | grep -v part | sort | sed "s#^out/#file '#;s/$/'/" > out/list.txt
(cd out && ffmpeg -y -loglevel error -f concat -safe 0 -i list.txt -c copy video.mp4)
bash ../../engine/mux.sh out/video.mp4 out/audio.wav out/episode.mp4
