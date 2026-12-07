#!/usr/bin/env bash
set -euo pipefail
root=$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")/.." && pwd)
cd "$root/generated"
mkdir -p intro
cd intro
: > clips.ffconcat
for scene in 01 02 03 04 05 06 07; do
  ffmpeg -nostdin -hide_banner -loglevel error -y \
    -loop 1 -framerate 30 -i "../slides/slide-$scene.png" \
    -i "../offline-narration/$scene.wav" -shortest \
    -c:v libx264 -threads 2 -preset fast -tune stillimage -pix_fmt yuv420p \
    -c:a aac -b:a 128k "slide-$scene.mp4"
  printf "file 'slide-%s.mp4'\n" "$scene" >> clips.ffconcat
done
ffmpeg -nostdin -hide_banner -loglevel error -y -f concat -i clips.ffconcat \
  -i ../offline-narration/intro.srt -map 0:v -map 0:a -map 1:s \
  -c:v copy -c:a copy -c:s mov_text -metadata:s:s:0 language=eng \
  -movflags +faststart praxis-semantic-routing-intro.mp4
