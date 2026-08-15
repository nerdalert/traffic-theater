#!/usr/bin/env bash
set -euo pipefail
example=${1:?usage: ./scripts/generate-captions.sh examples/<name>}
test -n "${OPENAI_API_KEY:-}" || { echo 'OPENAI_API_KEY is required' >&2; exit 1; }
model=${WHISPER_MODEL:-whisper-1}
curl --fail --silent --show-error https://api.openai.com/v1/audio/transcriptions -H "Authorization: Bearer $OPENAI_API_KEY" -F "file=@$example/narration/narration.wav" -F "model=$model" -F 'response_format=verbose_json' -o "$example/narration/transcription.json"
node src/captions/transcription-to-srt.js "$example/narration/transcription.json" "$example/narration/narration.srt"
