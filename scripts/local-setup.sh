#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
[[ "$(gh api user --jq '[.login, .id] | @tsv')" == $'Amith71965\t42263825' ]] || { echo 'Check gh auth status and select Amith71965'; exit 1; }
git config --local user.name Amith71965
git config --local user.email 42263825+Amith71965@users.noreply.github.com
git config --local user.useConfigOnly true
bash scripts/identity.sh
make setup
make verify
make doctor
echo 'Activate in your current shell with source .venv/bin/activate'
