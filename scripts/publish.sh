#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
repo=Amith71965/plansight
branch=$(git branch --show-current)
[[ "$branch" == phase/* || "$branch" == fix/* ]] || { echo "Use a phase/ or fix/ branch"; exit 1; }
case "$(git remote get-url --push origin)" in
    "https://github.com/$repo.git"|"git@github.com:$repo.git"|"https://github.com/$repo") ;;
    *) echo "Unexpected remote"; exit 1 ;;
esac
[[ "$(gh api user --jq '.login')" == Amith71965 ]] || { echo "Wrong gh account"; exit 1; }
[[ "$(gh repo view "$repo" --json visibility --jq .visibility)" == PUBLIC ]] || exit 1
bash scripts/identity.sh
make verify
[[ -z "$(git status --porcelain)" ]] || { echo "Commit or set aside pending edits"; exit 1; }
git fetch origin main
git diff --check origin/main...HEAD
git push -u origin "$branch"
[[ "$(git rev-parse HEAD)" == "$(git ls-remote origin "refs/heads/$branch" | cut -f1)" ]] || exit 1
echo "Remote head verified. Open or update the task PR with gh."
