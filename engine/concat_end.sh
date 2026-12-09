#!/usr/bin/env bash
# Append the end card to an episode: bash concat_end.sh episode.mp4 endcard.mp4 final.mp4
set -e
ffmpeg -y -loglevel error -i "$1" -i "$2" -filter_complex "[0:v][0:a][1:v][1:a]concat=n=2:v=1:a=1[v][a]" \
  -map "[v]" -map "[a]" -c:v libx264 -preset veryfast -crf 19 -pix_fmt yuv420p -r 30 -c:a aac -b:a 192k -ar 44100 \
  -movflags +faststart "$3"
ffprobe -v error -show_entries format=duration -of csv=p=0 "$3"
