#!/usr/bin/env bash
set -euo pipefail

asset_root="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd -P)"
if [[ "$asset_root" != "$HOME/ai" ]]; then
  printf 'Install this repository at %s/ai first.\n' "$HOME" >&2
  exit 1
fi

sources=("$asset_root/AGENTS.md" "$asset_root/AGENTS.md" "$asset_root/AGENTS.md" "$asset_root/workspace/AGENTS.md" "$asset_root/conventions/cpp.md")
targets=("$HOME/.codex/AGENTS.md" "$HOME/.claude/CLAUDE.md" "$HOME/.agents/AGENTS.md" "$HOME/AGENTS.md" "$HOME/.codex/conventions/cpp.md")

if [[ "${1:-}" == "--skills-only" ]]; then
  sources=()
  targets=()
fi

if [[ "${1:-}" != "--skills-only" ]]; then
  for claude_file in "$asset_root"/claude/commands/*.md "$asset_root"/claude/agents/*.md; do
    sources+=("$claude_file")
    targets+=("$HOME/.claude/${claude_file#"$asset_root"/claude/}")
  done
fi

for skill_dir in "$asset_root"/skills/*; do
  [[ -f "$skill_dir/SKILL.md" ]] || continue
  for skills_home in "$HOME/.agents/skills" "$HOME/.claude/skills"; do
    sources+=("$skill_dir")
    targets+=("$skills_home/$(basename -- "$skill_dir")")
  done
done

is_omarchy_agents_stub() {
  local path="$1"
  [[ "$path" == "$HOME/.agents/AGENTS.md" && -f "$path" && ! -L "$path" ]] || return 1
  grep -q 'Omarchy' "$path" || return 1
  local stripped
  stripped="$(sed -E 's/<!--[^>]*-->//g' "$path" | tr -d '[:space:]')"
  [[ -z "$stripped" ]]
}

# Check every target before changing any links.
for i in "${!targets[@]}"; do
  target="${targets[$i]}"
  if [[ -e "$target" || -L "$target" ]]; then
    if is_omarchy_agents_stub "$target"; then
      continue
    fi
    if [[ ! -L "$target" ]] || [[ "$(readlink -- "$target")" != "${sources[$i]}" ]]; then
      printf 'Refusing to replace existing path: %s\n' "$target" >&2
      exit 1
    fi
  fi
done

for i in "${!targets[@]}"; do
  target="${targets[$i]}"
  mkdir -p -- "$(dirname -- "$target")"
  if is_omarchy_agents_stub "$target"; then
    rm -- "$target"
  fi
  if [[ ! -L "$target" ]]; then
    ln -s -- "${sources[$i]}" "$target"
  fi
  printf '%s -> %s\n' "$target" "${sources[$i]}"
done
