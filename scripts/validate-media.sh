#!/usr/bin/env bash
set -euo pipefail
example=${1:?usage: ./scripts/validate-media.sh examples/<name>}
node src/validation/validate-media.js "${2:-$example/output/final.mp4}"
