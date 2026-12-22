#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
tools="$PWD/.cache/tools/node_modules"
mkdir -p media/renders
cp "$tools/gsap/dist/gsap.min.js" media/geometry/
printf 'window.example = %s;\n' "$(.venv/bin/python -m plansight)" > media/geometry/windows.js
export DO_NOT_TRACK=1 HYPERFRAMES_TELEMETRY_DISABLED=1
if [[ -x "$PWD/.cache/tmp/chromium" ]]; then export HYPERFRAMES_BROWSER_PATH="$PWD/.cache/tmp/chromium"; fi
"$tools/.bin/hyperframes" render media/geometry --fps 30 --workers 2 --output media/renders/geometry.mp4 --no-best-effort
