#!/usr/bin/env bash
set -euo pipefail
example=${1:?usage: ./scripts/generate-captions.sh examples/<name>}
test -n "${OPENAI_API_KEY:-}" || { echo 'OPENAI_API_KEY is required' >&2; exit 1; }
model=${WHISPER_MODEL:-whisper-1}
umask 077
auth_config=$(mktemp "$example/narration/.openai-auth.XXXXXX")
trap 'rm -f "$auth_config"' EXIT
printf 'header = "Authorization: Bearer %s"\n' "$OPENAI_API_KEY" > "$auth_config"
unset OPENAI_API_KEY
curl --config "$auth_config" --fail --silent --show-error https://api.openai.com/v1/audio/transcriptions -F "file=@$example/narration/narration.wav" -F "model=$model" -F 'response_format=verbose_json' -o "$example/narration/transcription.json"
node src/captions/transcription-to-srt.js "$example/narration/transcription.json" "$example/narration/narration.srt"
