#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
repo=Amith71965/plansight
branch=$(git branch --show-current)
[[ "$branch" == phase/* || "$branch" == fix/* ]] || { echo "Use a phase/ or fix/ branch"; exit 1; }
sha=$(git rev-parse HEAD)
destination=$(git remote get-url --push --all origin)
# Multiple URLs produce multiple lines, which cannot match a single allowed URL.
case "$destination" in
    "https://github.com/$repo.git"|"git@github.com:$repo.git"|"https://github.com/$repo") ;;
    *) echo "Expected a single PlanSight push URL"; exit 1 ;;
esac
check_worktree() {
    local current head changes
    current=$(git branch --show-current)
    head=$(git rev-parse HEAD)
    changes=$(git status --porcelain)
    [[ "$current" == "$branch" && "$head" == "$sha" && -z "$changes" ]] || {
        echo "Branch, HEAD or working tree changed. Verify a clean checkout."
        exit 1
    }
}
check_worktree
[[ "$(gh api user --jq '.login')" == Amith71965 ]] || { echo "Wrong gh account"; exit 1; }
[[ "$(gh repo view "$repo" --json visibility --jq .visibility)" == PUBLIC ]] || exit 1
bash scripts/identity.sh
make verify
git fetch "$destination" refs/heads/main
git diff --check "FETCH_HEAD...$sha"
check_worktree
ref="refs/heads/$branch"
git push "$destination" "$sha:$ref"
remote=$(git ls-remote "$destination" "$ref" | cut -f1)
[[ "$remote" == "$sha" ]] || { echo "Remote head differs from verified commit"; exit 1; }
echo "Remote head $sha verified. Open or update the task PR with gh."
