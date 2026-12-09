#!/usr/bin/env bash
# Mux a video with its mixed audio using TWO-PASS linear loudness normalisation (-14 LUFS, no pumping).
# Usage: bash mux.sh video.mp4 audio.wav out.mp4
set -e
J=$(ffmpeg -hide_banner -nostats -i "$2" -af loudnorm=I=-14:TP=-1.5:LRA=11:print_format=json -f null - 2>&1 | sed -n '/{/,/}/p')
get() { echo "$J" | python3 -c "import sys,json; print(json.load(sys.stdin)['$1'])"; }
MI=$(get input_i); MTP=$(get input_tp); MLRA=$(get input_lra); MT=$(get input_thresh); OFF=$(get target_offset)
ffmpeg -y -loglevel error -i "$1" -i "$2" -map 0:v -map 1:a -c:v copy \
  -af "loudnorm=I=-14:TP=-1.5:LRA=11:measured_I=$MI:measured_TP=$MTP:measured_LRA=$MLRA:measured_thresh=$MT:offset=$OFF:linear=true,aresample=44100" \
  -c:a aac -b:a 192k -ar 44100 -shortest -movflags +faststart "$3"
ffprobe -v error -show_entries format=duration -of csv=p=0 "$3"
