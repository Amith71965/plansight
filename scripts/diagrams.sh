#!/usr/bin/env bash
set -eu
cd "$(dirname "$0")/.."
root="${ARCHIFY_ROOT:-$HOME/.codex/skills/archify}"
test -f "$root/bin/archify.mjs" || { echo "Set ARCHIFY_ROOT to the Archify 3.4 skill directory"; exit 1; }
for name in system training; do
    out=".archify/$name"
    mkdir -p "$out"
    node "$root/bin/archify.mjs" finalize architecture "docs/diagrams/$name.archify.json" "$out/$name.html" --out-dir "$(mktemp -d "$out/check.XXXXXX")" --quality showcase --json
    .venv/bin/python scripts/viewer.py "$out/$name.html" "docs/interactive/$name.html"
    node scripts/export.mjs "$root" "$name"
    inkscape ".archify/$name/raster.svg" --export-width=2160 --export-filename="docs/diagrams/$name.png"
done
