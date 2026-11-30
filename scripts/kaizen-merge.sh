#!/usr/bin/env bash
# Usage: kaizen-merge.sh <PR> <head SHA> [--all]
# Runs the checks on this machine at exactly <head SHA>, records the result on
# the PR, then merges exactly <head SHA>. GitHub CI is not used: it costs money.
#
# Run it from a clean checkout of the PR repository with <head SHA> checked
# out, and with the tools the checks need (dependencies, SDKs) set up. The
# checks are the ones `kaizen-checks.sh` selects; `--all` runs every check.
set -euo pipefail

usage='usage: kaizen-merge.sh <PR> <head SHA> [--all]'
pr="${1:?$usage}"
sha="${2:?$usage}"
all="${3:-}"
if [[ -n "$all" && "$all" != --all ]] || (($# > 3)); then
  printf '%s\n' "$usage" >&2
  exit 2
fi
here="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
cd "$(git rev-parse --show-toplevel)"

stop() { printf 'Not merged: %s\n' "$1" >&2; exit 1; }

[[ -f .kaizen-checks ]] || stop 'no .kaizen-checks in this repository. Add one: the gate runs only the checks it names.'
sha="$(git rev-parse --verify "$sha^{commit}")" || stop "unknown commit $2."
[[ "$(git rev-parse HEAD)" == "$sha" ]] || stop "check out $sha first (HEAD is $(git rev-parse --short HEAD))."
[[ -z "$(git status --porcelain)" ]] || stop 'the working tree has changes or untracked files.'

read -r pr_head base state < <(gh pr view "$pr" --json headRefOid,baseRefName,state \
  -q '"\(.headRefOid) \(.baseRefName) \(.state)"')
[[ "$state" == OPEN ]] || stop "PR $pr is $state."
[[ "$pr_head" == "$sha" ]] || stop "PR $pr head is $pr_head, not $sha."

# The PR base as GitHub has it now.
url="$(gh repo view --json url -q .url).git"
fetch_base() {
  git -c credential.helper= -c 'credential.helper=!gh auth git-credential' \
    fetch -q "$url" "refs/heads/$base" || stop "cannot fetch $base."
  git rev-parse FETCH_HEAD
}
base_sha="$(fetch_base)"

# Check what the merge will contain. When the base moved past the branch point,
# that is a merge of the base into the head, made here in the same checkout so
# that the ignored set-up files (dependencies, SDK paths) stay in place.
orig="$(git symbolic-ref -q --short HEAD || echo "$sha")"
restore() { git merge --abort 2>/dev/null || true; git checkout -q "$orig"; }
tested="$sha" what="\`${sha:0:7}\`"
if ! git merge-base --is-ancestor "$base_sha" "$sha"; then
  trap restore EXIT
  git checkout -q --detach "$sha"
  git -c user.name=kaizen-merge -c user.email=kaizen-merge@localhost \
    merge -q --no-ff --no-edit "$base_sha" >/dev/null 2>&1 ||
    stop "PR $pr does not merge cleanly into $base. Update the branch."
  tested="$(git rev-parse HEAD)"
  what="\`${sha:0:7}\` merged with $base \`${base_sha:0:7}\`"
fi

mode=() scope='selected'
if [[ -n "$all" ]]; then mode=(--all) scope='all'; fi
checks="$("$here/kaizen-checks.sh" --base "$base_sha" --list | paste -sd ' ' -)"
[[ -n "$all" ]] && checks="$(grep -v '^[#@]' .kaizen-checks | cut -f1 | grep . | paste -sd ' ' -)"
log="$(mktemp -t kaizen-checks.XXXXXX)"
start=$SECONDS
if ! "$here/kaizen-checks.sh" --base "$base_sha" "${mode[@]}" >"$log" 2>&1; then
  tail -40 "$log" >&2
  stop "a check failed. Full log: $log"
fi
minutes=$(((SECONDS - start + 59) / 60))

# A check must not change the tree that it proved.
[[ "$(git rev-parse HEAD)" == "$tested" && -z "$(git status --porcelain)" ]] ||
  stop 'the checks changed the checkout.'
if [[ "$tested" != "$sha" ]]; then restore; trap - EXIT; fi
[[ "$(fetch_base)" == "$base_sha" ]] || stop "$base moved during the checks. Run the gate again."
[[ "$(gh pr view "$pr" --json headRefOid -q .headRefOid)" == "$sha" ]] ||
  stop "PR $pr head moved during the checks."

gh pr comment "$pr" --body "Local checks passed on $what ($scope: ${checks:-none needed}; $minutes min, \`kaizen-checks.sh\`)." >/dev/null

# Use a method the repository allows. Keep merge commits first where allowed.
method="$(gh repo view --json mergeCommitAllowed,rebaseMergeAllowed,squashMergeAllowed -q \
  'if .mergeCommitAllowed then "--merge" elif .rebaseMergeAllowed then "--rebase"
   elif .squashMergeAllowed then "--squash" else "" end')"
[[ -n "$method" ]] || stop 'the repository allows no merge method.'
gh pr merge "$pr" "$method" --match-head-commit "$sha"
rm -f "$log"
printf 'Merged PR %s at head %s.\n' "$pr" "$sha"
