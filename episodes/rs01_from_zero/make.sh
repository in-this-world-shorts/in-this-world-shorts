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
ffmpeg -y -loglevel error -i out/video.mp4 -i out/audio.wav -map 0:v -map 1:a -c:v copy -af loudnorm=I=-14:TP=-1:LRA=11 \
  -c:a aac -b:a 192k -ar 44100 -shortest -movflags +faststart out/episode.mp4
ffprobe -v error -show_entries format=duration -of csv=p=0 out/episode.mp4
