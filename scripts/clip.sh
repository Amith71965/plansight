#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
tools="$PWD/.cache/tools/node_modules"
mkdir -p media/renders
cp "$tools/gsap/dist/gsap.min.js" media/geometry/
example=$(.venv/bin/python -m plansight)
printf 'window.example = %s;\n' "$example" > media/geometry/windows.js
.venv/bin/python media/geometry/score.py
export HYPERFRAMES_NO_TELEMETRY=1 DO_NOT_TRACK=1 HYPERFRAMES_TELEMETRY_DISABLED=1
if [[ -z "${HYPERFRAMES_BROWSER_PATH:-}" && -x "$PWD/.cache/tmp/chromium" ]]; then export HYPERFRAMES_BROWSER_PATH="$PWD/.cache/tmp/chromium"; fi
"$tools/.bin/hyperframes" render media/geometry --fps 30 --quality delivery --crf 17 --workers 2 --output media/renders/geometry.mp4 --no-best-effort
