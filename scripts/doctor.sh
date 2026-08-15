#!/usr/bin/env bash
set -euo pipefail
command -v node >/dev/null || { echo 'missing node' >&2; exit 1; }
command -v npm >/dev/null || { echo 'missing npm' >&2; exit 1; }
command -v ffmpeg >/dev/null || { echo 'missing ffmpeg' >&2; exit 1; }
command -v ffprobe >/dev/null || { echo 'missing ffprobe' >&2; exit 1; }
node --version
npm --version
ffmpeg -version | sed -n '1p'
ffprobe -version | sed -n '1p'
echo 'traffic-theater prerequisites: OK'
