#!/usr/bin/env bash
set -euo pipefail
example=${1:?usage: ./scripts/generate-narration.sh examples/<name>}
test -n "${OPENAI_API_KEY:-}" || { echo 'OPENAI_API_KEY is required' >&2; exit 1; }
model=${VOICE_MODEL:-gpt-4o-mini-tts}; voice=${VOICE_NAME:-coral}
input=$(jq -Rs . "$example/narration/narration.txt")
curl --fail --silent --show-error https://api.openai.com/v1/audio/speech -H "Authorization: Bearer $OPENAI_API_KEY" -H 'Content-Type: application/json' -d "{\"model\":\"$model\",\"voice\":\"$voice\",\"input\":$input,\"response_format\":\"wav\"}" -o "$example/narration/narration.wav"
