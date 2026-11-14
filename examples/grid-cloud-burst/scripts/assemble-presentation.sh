#!/usr/bin/env bash
set -euo pipefail
ROOT=$(cd "$(dirname "$0")/.." && pwd)
SOURCE="$ROOT/source/grid-burst-v2.1.mp4"
OUT="$ROOT/output/grid-cloud-burst-narrated.mp4"
WORK="$ROOT/output/assembly"
mkdir -p "$WORK"
test -s "$SOURCE" || { echo "Missing source recording: $SOURCE" >&2; exit 1; }
SCENES=(title reactive-burst independent-policies resilient-failover soft-token-limits demonstration-scope live-demo outro)
for scene in "${SCENES[@]}"; do test -s "$ROOT/output/audio/$scene.wav" || { echo "Missing audio for $scene; run generate-audio.sh" >&2; exit 1; }; done
for cue in {01..09}; do test -s "$ROOT/output/audio/live-${cue}.wav" || { echo "Missing audio for live cue $cue; run generate-audio.sh" >&2; exit 1; }; done
for scene in title reactive-burst independent-policies resilient-failover soft-token-limits demonstration-scope outro; do test -s "$ROOT/output/slides/$scene.png" || { echo "Missing rendered slide for $scene; run render-slides.sh" >&2; exit 1; }; done
duration=$(ffprobe -v error -show_entries format=duration -of csv=p=0 "$SOURCE")
ffmpeg -y -hide_banner -loglevel error -f lavfi -t 1 -i anullsrc=r=44100:cl=stereo -i "$ROOT/output/audio/title.wav" -filter_complex '[0:a][1:a]concat=n=2:v=0:a=1[a]' -map '[a]' -c:a pcm_s16le "$WORK/title-audio.wav"
cue_inputs=()
cue_filter=""
starts=(0 4 12 35 44 82 140 155 185)
for index in {0..8}; do
  cue=$(printf '%02d' $((index + 1)))
  cue_inputs+=( -i "$ROOT/output/audio/live-${cue}.wav" )
  delay=$(awk "BEGIN { printf \"%d\", ${starts[$index]} * 1000 }")
  cue_filter+="[${index}:a]adelay=${delay}|${delay}[cue${index}];"
done
cue_filter+="$(for index in {0..8}; do printf '[cue%s]' "$index"; done)amix=inputs=9:duration=longest:dropout_transition=0,apad,atrim=duration=$duration[a]"
ffmpeg -y -hide_banner -loglevel error "${cue_inputs[@]}" -filter_complex "$cue_filter" -map '[a]' -c:a pcm_s16le "$WORK/live-audio.wav"
ffmpeg -y -hide_banner -loglevel error -i "$ROOT/output/audio/outro.wav" -f lavfi -t 1 -i anullsrc=r=44100:cl=stereo -filter_complex '[0:a][1:a]concat=n=2:v=0:a=1[a]' -map '[a]' -c:a pcm_s16le "$WORK/outro-audio.wav"
make_card() { local image=$1 audio=$2 output=$3; local length; length=$(ffprobe -v error -show_entries format=duration -of csv=p=0 "$audio"); ffmpeg -y -hide_banner -loglevel error -loop 1 -i "$image" -i "$audio" -t "$length" -map 0:v:0 -map 1:a:0 -r 30 -c:v libx264 -preset medium -crf 18 -pix_fmt yuv420p -c:a aac -ar 44100 -ac 2 -b:a 192k "$output"; }
make_card "$ROOT/output/slides/title.png" "$WORK/title-audio.wav" "$WORK/01-title.mp4"
make_card "$ROOT/output/slides/reactive-burst.png" "$ROOT/output/audio/reactive-burst.wav" "$WORK/02-reactive-burst.mp4"
make_card "$ROOT/output/slides/independent-policies.png" "$ROOT/output/audio/independent-policies.wav" "$WORK/03-independent-policies.mp4"
make_card "$ROOT/output/slides/resilient-failover.png" "$ROOT/output/audio/resilient-failover.wav" "$WORK/04-resilient-failover.mp4"
make_card "$ROOT/output/slides/soft-token-limits.png" "$ROOT/output/audio/soft-token-limits.wav" "$WORK/05-soft-token-limits.mp4"
make_card "$ROOT/output/slides/demonstration-scope.png" "$ROOT/output/audio/demonstration-scope.wav" "$WORK/06-demonstration-scope.mp4"
ffmpeg -y -hide_banner -loglevel error -i "$SOURCE" -i "$WORK/live-audio.wav" -t "$duration" -map 0:v:0 -map 1:a:0 -r 30 -c:v libx264 -preset medium -crf 18 -pix_fmt yuv420p -c:a aac -ar 44100 -ac 2 -b:a 192k "$WORK/07-live-demo.mp4"
make_card "$ROOT/output/slides/outro.png" "$WORK/outro-audio.wav" "$WORK/08-outro.mp4"
printf "file '%s'\nfile '%s'\nfile '%s'\nfile '%s'\nfile '%s'\nfile '%s'\nfile '%s'\nfile '%s'\n" "$WORK/01-title.mp4" "$WORK/02-reactive-burst.mp4" "$WORK/03-independent-policies.mp4" "$WORK/04-resilient-failover.mp4" "$WORK/05-soft-token-limits.mp4" "$WORK/06-demonstration-scope.mp4" "$WORK/07-live-demo.mp4" "$WORK/08-outro.mp4" > "$WORK/concat.txt"
ffmpeg -y -hide_banner -loglevel error -f concat -safe 0 -i "$WORK/concat.txt" -c:v libx264 -preset medium -crf 18 -pix_fmt yuv420p -c:a aac -ar 44100 -ac 2 -b:a 192k "$OUT"
actual=$(ffprobe -v error -show_entries format=duration -of csv=p=0 "$OUT")
echo "Source duration: $duration seconds"
echo "Final duration:  $actual seconds"
echo "Wrote $OUT"
node "$ROOT/scripts/generate-captions.mjs"
mkdir -p "$ROOT/output/evidence"
node "$ROOT/scripts/write-evidence.mjs" > "$ROOT/output/evidence/manifest.json"
