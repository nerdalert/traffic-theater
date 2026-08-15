#!/usr/bin/env bash
set -euo pipefail
example=${1:?usage: ./scripts/assemble.sh examples/<name>}
raw=$(find "$example/output/raw" -maxdepth 1 -name '*.webm' -print -quit)
test -n "$raw" || { echo 'missing Playwright WebM' >&2; exit 1; }
mkdir -p "$example/output"
ffmpeg -y -i "$raw" -i "$example/narration/narration.wav" -map 0:v:0 -map 1:a:0 -c:v libx264 -pix_fmt yuv420p -c:a aac -b:a 160k -shortest "$example/output/final.mp4"
