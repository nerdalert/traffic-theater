#!/usr/bin/env bash
set -euo pipefail
example=${1:?usage: ./scripts/generate-narration.sh examples/<name>}
test -n "${OPENAI_API_KEY:-}" || { echo 'OPENAI_API_KEY is required' >&2; exit 1; }
model=${VOICE_MODEL:-gpt-4o-mini-tts}; voice=${VOICE_NAME:-coral}
input=$(jq -Rs . "$example/narration/narration.txt")
umask 077
auth_config=$(mktemp "$example/narration/.openai-auth.XXXXXX")
trap 'rm -f "$auth_config"' EXIT
printf 'header = "Authorization: Bearer %s"\n' "$OPENAI_API_KEY" > "$auth_config"
unset OPENAI_API_KEY
curl --config "$auth_config" --fail --silent --show-error https://api.openai.com/v1/audio/speech -H 'Content-Type: application/json' -d "{\"model\":\"$model\",\"voice\":\"$voice\",\"input\":$input,\"response_format\":\"wav\"}" -o "$example/narration/narration.wav"
