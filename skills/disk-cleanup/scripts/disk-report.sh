#!/usr/bin/env bash
# Read-only disk report. Deletes nothing. Slow scans run in parallel under a time limit.
set -uo pipefail
export LC_ALL=C
limit="${DISK_REPORT_TIMEOUT:-60}"
work="$(mktemp -d)"
trap 'rm -r -- "$work"' EXIT

section() { # name, function: run in the background, keep output in order
  local out="$work/$1"
  {
    printf '\n== %s\n' "${1#*-}"
    timeout "$limit" bash -c "$2"
    [[ $? -ne 124 ]] || echo "(incomplete: stopped after ${limit}s)"
  } >"$out" 2>/dev/null &
}

top() { du -xh -d1 -- "$1" | sort -rh | sed -n "2,$2p"; }

build_dirs() {
  find "$HOME" -xdev \( -path "$HOME/.cache" -o -path "$HOME/.cargo" -o -path "$HOME/.rustup" \
      -o -path "$HOME/.npm" -o -path "$HOME/.local" -o -path "$HOME/.config" -o -name .git \) -prune \
    -o -type d \( -name target -o -name node_modules -o -name 'build*' -o -name .venv \) -prune -print0 |
  while IFS= read -r -d '' dir; do
    case "${dir##*/}" in
      target) [[ -f "$dir/CACHEDIR.TAG" ]] || continue ;;
      build*) [[ -f "$dir/CMakeCache.txt" ]] || continue ;;
    esac
    printf '%s\0' "$dir"
  done | xargs -0 -r -P4 -n8 du -xsm | awk '$1 >= 200' | sort -rn |
  while IFS=$'\t' read -r mb dir; do
    newest="$(find "$dir" -xdev -maxdepth 3 -printf '%T@\n' | sort -rn | head -1)"
    idle=$(( ($(date +%s) - ${newest%.*}) / 86400 ))
    git -C "${dir%/*}" check-ignore -q "$dir" && ignored=yes || ignored=NO
    printf '%6d MB  idle %3dd  gitignored=%s  %s\n' "$mb" "$idle" "$ignored" "$dir"
  done
}

big_files() {
  find "$HOME" /var/tmp -xdev -type f -size +1G -printf '%k %TY-%Tm-%Td %p\n' | sort -rn | head -15 |
    awk '{kb = $1; $1 = ""; printf "%6.1f GB %s\n", kb / 1048576, $0}'
}

caches() {
  du -xsh "$HOME"/.cache/* "$HOME"/.npm/_cacache "$HOME"/.npm/_npx "$HOME"/.gradle/caches \
    "$HOME"/.cargo/registry "$HOME"/.debug "$HOME"/.rustup/toolchains/* \
    "$HOME"/.local/share/Trash | sort -rh | head -22
}

system_info() {
  echo "pacman cache: $(du -xsh /var/cache/pacman/pkg | cut -f1)"
  command -v paccache >/dev/null && {
    echo "  keep 2 versions: $(paccache -dk2 | tail -1)"
    echo "  uninstalled only: $(paccache -duk0 | tail -1)"
  }
  echo "orphan packages: $(pacman -Qdtq | wc -l)"
  journalctl --disk-usage
  echo "/var/tmp:"; du -xsh /var/tmp/* | sort -rh | head -5
  echo "/tmp ($(findmnt -no FSTYPE /tmp || echo disk)):"; du -xsh /tmp/* | sort -rh | head -5
}

tools() {
  command -v podman >/dev/null && { echo "podman:"; podman system df; }
  command -v docker >/dev/null && docker info >/dev/null && { echo "docker:"; docker system df; }
  command -v mise >/dev/null && { echo "mise prunable:"; mise prune --dry-run 2>&1 | grep 'is prunable' | cut -c1-110; }
  true
}

export -f top build_dirs big_files caches system_info tools

echo "== Filesystems"
df -h -x tmpfs -x devtmpfs -x efivarfs
section 1-Home 'top "$HOME" 20'
section 2-Build_directories build_dirs
section 3-Files_over_1_GB big_files
section 4-Caches_and_toolchains caches
section 5-System system_info
section 6-Containers_and_mise tools
wait
cat "$work"/*
