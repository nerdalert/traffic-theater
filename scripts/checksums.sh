#!/usr/bin/env bash
set -euo pipefail
example=${1:?usage: ./scripts/checksums.sh examples/<name>}
mkdir -p "$example/output"
find "$example" -type f \( -name '*.mp4' -o -name '*.webm' -o -name '*.wav' -o -name '*.srt' -o -name '*.json' \) -print0 | sort -z | xargs -0 sha256sum > "$example/output/checksums.sha256"
cat "$example/output/checksums.sha256"
