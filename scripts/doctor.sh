#!/usr/bin/env bash
set -eu
cd "$(dirname "$0")/.."
printf '%s\n' "Machine: $(uname -sm)" "Project: $(pwd -P)"
for tool in git gh python3 make node npm archify inkscape ffmpeg ffprobe openscreen youart uart brag hyperframes remotion; do
    if path=$(command -v "$tool"); then
        printf '%-16s %s\n' "$tool" "$path"
    elif test -x "node_modules/.bin/$tool"; then
        printf '%-16s %s\n' "$tool" "project node_modules"
    else
        printf '%-16s %s\n' "$tool" "not on PATH"
    fi
done
for root in /Applications "$HOME/Applications" "$HOME/.codex/skills" "$HOME/.agents/skills" "$HOME/.claude/skills"; do
    if test -d "$root"; then
        find "$root" -maxdepth 3 \( -iname '*archify*' -o -iname '*openscreen*' -o -iname '*youart*' -o -iname 'UART*' -o -iname '*hyperframes*' -o -iname '*motion*' -o -iname '*brag*' \) -print
    fi
done
if test -x .venv/bin/python; then .venv/bin/python --version; fi
if command -v gh >/dev/null; then gh auth status >/dev/null 2>&1 && echo 'GitHub CLI signed in' || echo 'Check gh auth login'; fi
