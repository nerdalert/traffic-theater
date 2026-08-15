#!/usr/bin/env bash
set -euo pipefail
example=${1:?usage: ./scripts/record.sh examples/<name>}
node src/validation/validate-production.js "$example/production.yaml"
test -f "$example/playwright/record.mjs" || { echo "missing record.mjs" >&2; exit 1; }
node "$example/playwright/record.mjs"
