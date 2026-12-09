#!/usr/bin/env bash
# Usage: kaizen-merge.sh <PR> <head SHA> [--all] [--log "<fields>"] [--cleanup]
# Runs the checks on this machine at exactly <head SHA>, records the result on
# the PR, then merges exactly <head SHA>. GitHub CI is not used: it costs money.
#
# Run it from a clean checkout of the PR repository with <head SHA> checked
# out, and with the tools the checks need (dependencies, SDKs) set up. The
# checks are the ones `kaizen-checks.sh` selects; `--all` runs every check.
#
# --log "<depth>|<reviewers>|<rounds>|<blockers>|<majors>|<lesson>"
#   After the merge, append one row to
#   ${XDG_STATE_HOME:-$HOME/.local/state}/kaizenflow/<owner>-<repo>.tsv.
#   A bad value is refused before the merge.
# --cleanup
#   After the merge, remove this linked worktree and its build directory
#   /var/tmp/*-build/<worktree name>, only when the branch is the merged head
#   and the tree is clean. A failed condition skips the cleanup.
#
# Source this file to call the functions alone (the tests do this).
set -euo pipefail

usage='usage: kaizen-merge.sh <PR> <head SHA> [--all] [--log "<fields>"] [--cleanup]'

# Check the --log fields. Print the error and return 1 for a bad value.
validate_log() {
  local depth reviewers rounds blockers majors lesson extra
  IFS='|' read -r depth reviewers rounds blockers majors lesson extra <<<"$1"
  [[ -n "$extra" ]] && lesson="$lesson|$extra"
  case "$depth" in quick | standard | deep) ;; *)
    printf -- '--log: depth must be quick, standard, or deep, not "%s".\n' "$depth" >&2; return 1 ;;
  esac
  local name value
  for name in rounds blockers majors; do
    value="${!name}"
    [[ "$value" =~ ^[0-9]+$ ]] || {
      printf -- '--log: %s must be an integer, not "%s".\n' "$name" "$value" >&2; return 1; }
  done
  [[ -n "$reviewers" && -n "$lesson" ]] || {
    printf -- '--log: reviewers and lesson must not be empty (use - for none).\n' >&2; return 1; }
  [[ "$1" != *[$'\t\n\r']* ]] || {
    printf -- '--log: no tab or line break is allowed.\n' >&2; return 1; }
}

# Append one row to the log file. Args: file, date, task, fields. Writes the header first.
write_log_row() {
  local file="$1" date="$2" task="$3" depth reviewers rounds blockers majors lesson
  IFS='|' read -r depth reviewers rounds blockers majors lesson <<<"$4"
  mkdir -p "$(dirname "$file")"
  [[ -s "$file" ]] || printf 'date\ttask_or_pr\tdepth\treviewers\trounds\tblockers\tmajors\toutcome\tlesson\n' >"$file"
  printf '%s\t%s\t%s\t%s\t%s\t%s\t%s\tmerged\t%s\n' \
    "$date" "$task" "$depth" "$reviewers" "$rounds" "$blockers" "$majors" "$lesson" >>"$file"
}

# Remove the linked worktree of the merged branch and its build directory.
# Args: merged head SHA, merged branch name. Run it inside the worktree.
cleanup_worktree() {
  local sha="$1" branch="$2" top common main name dir
  top="$(git rev-parse --show-toplevel)"
  common="$(cd "$(git rev-parse --git-common-dir)" && pwd -P)"
  main="$(dirname "$common")"
  [[ "$common" == "$(cd "$(git rev-parse --git-dir)" && pwd -P)" ]] &&
    { printf 'Cleanup skipped: this is the main checkout.\n'; return 0; }
  [[ "$top" != "$main" && "$(basename "$common")" == .git ]] ||
    { printf 'Cleanup skipped: this is not a linked worktree of a normal repository.\n'; return 0; }
  [[ "$(git symbolic-ref -q --short HEAD || true)" == "$branch" && "$(git rev-parse HEAD)" == "$sha" ]] ||
    { printf 'Cleanup skipped: the checkout is not the merged branch head.\n'; return 0; }
  [[ -z "$(git status --porcelain)" ]] ||
    { printf 'Cleanup skipped: the worktree has changes or untracked files.\n'; return 0; }
  name="$(basename "$top")"
  cd "$main"
  if git worktree remove "$top"; then
    printf 'Removed %s\n' "$top"
  else
    printf 'Cleanup skipped: git did not remove %s.\n' "$top"; return 0
  fi
  for dir in /var/tmp/*-build/"$name"; do
    if [[ -d "$dir" && ! -L "$dir" ]]; then rm -rf -- "$dir" && printf 'Removed %s\n' "$dir"; fi
  done
}

# When sourced, stop here: only the functions are wanted.
[[ "${BASH_SOURCE[0]}" == "$0" ]] || return 0

pr="${1:?$usage}"
sha="${2:?$usage}"
shift 2
all='' log_spec='' cleanup=''
while (($#)); do
  case "$1" in
    --all) all=--all ;;
    --cleanup) cleanup=1 ;;
    --log) (($# > 1)) || { printf '%s\n' "$usage" >&2; exit 2; }; log_spec="$2"; shift ;;
    *) printf '%s\n' "$usage" >&2; exit 2 ;;
  esac
  shift
done
if [[ -n "$log_spec" ]]; then validate_log "$log_spec" || exit 2; fi
here="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
cd "$(git rev-parse --show-toplevel)"

stop() { printf 'Not merged: %s\n' "$1" >&2; exit 1; }

[[ -f .kaizen-checks ]] || stop 'no .kaizen-checks in this repository. Add one: the gate runs only the checks it names.'
sha="$(git rev-parse --verify "$sha^{commit}")" || stop "unknown commit $2."
[[ "$(git rev-parse HEAD)" == "$sha" ]] || stop "check out $sha first (HEAD is $(git rev-parse --short HEAD))."
[[ -z "$(git status --porcelain)" ]] || stop 'the working tree has changes or untracked files.'

read -r pr_head base state branch < <(gh pr view "$pr" --json headRefOid,baseRefName,state,headRefName \
  -q '"\(.headRefOid) \(.baseRefName) \(.state) \(.headRefName)"')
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

# The merge is done. A failure below only prints a warning.
if [[ -n "$log_spec" ]]; then
  repo="$(gh repo view --json nameWithOwner -q .nameWithOwner)" &&
    title="$(gh pr view "$pr" --json title -q .title)" &&
    write_log_row "${XDG_STATE_HOME:-$HOME/.local/state}/kaizenflow/${repo//\//-}.tsv" \
      "$(date +%F)" "#$pr $title" "$log_spec" ||
    printf 'Warning: the log row was not written.\n' >&2
fi
if [[ -n "$cleanup" ]]; then cleanup_worktree "$sha" "$branch" || printf 'Warning: cleanup failed.\n' >&2; fi
