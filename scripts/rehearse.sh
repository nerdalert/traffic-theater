#!/usr/bin/env bash
set -euo pipefail
example=${1:?usage: ./scripts/rehearse.sh examples/<name>}
test -f "$example/production.yaml" || { echo "missing production.yaml" >&2; exit 1; }
node src/validation/validate-production.js "$example/production.yaml"
if test -x "$example/playwright/rehearse.mjs"; then node "$example/playwright/rehearse.mjs"; else echo "No example rehearsal script is provided; run the documented live gates in $example/README.md."; fi
