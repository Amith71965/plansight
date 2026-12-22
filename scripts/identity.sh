#!/usr/bin/env bash
set -euo pipefail
expected='Amith71965 <42263825+Amith71965@users.noreply.github.com>'
fail() { echo "$1" >&2; exit 1; }
revision=HEAD
if [[ "$#" == 2 && "$1" == --history ]]; then
    revision=$2
elif [[ "$#" == 0 ]]; then
    for field in GIT_AUTHOR_IDENT GIT_COMMITTER_IDENT; do
        identity=$(git var "$field")
        [[ "$identity" == "$expected "* ]] || fail "Unexpected $field. Check repository-local Git settings."
    done
else
    fail "Usage: identity.sh [--history revision]"
fi
commit=$(git rev-parse --verify --end-of-options "$revision^{commit}")
[[ "$(git rev-parse --is-shallow-repository)" == false ]] || fail "Full history required for identity audit."
identities=$(git log --format='%an <%ae>%n%cn <%ce>' "$commit" | sort -u)
[[ "$identities" == "$expected" ]] || fail "Author or committer mismatch in checked history."
trailers=$(git log -i --grep='^[[:space:]]*co-authored-by[[:space:]]*:' --format='%h' "$commit")
[[ -z "$trailers" ]] || fail "Co-author metadata in $trailers."
echo "All reachable commits use $expected"
