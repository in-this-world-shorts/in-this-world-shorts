#!/usr/bin/env bash
# Build: voice (exact word timings) -> shots -> audio -> mux -> out/episode.mp4 (end card is the last shot)
set -e
cd "$(dirname "$0")"
mkdir -p vo out
python3 tts.py 2>&1 | grep -v -i warn
python3 render2.py all
python3 audio2.py
ls out/shot*.mp4 | grep -v part | sort | sed "s#^out/#file '#;s/$/'/" > out/list.txt
(cd out && ffmpeg -y -loglevel error -f concat -safe 0 -i list.txt -c copy video.mp4)
bash ../../engine/mux.sh out/video.mp4 out/audio.wav out/episode.mp4
