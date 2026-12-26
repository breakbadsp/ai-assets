#!/usr/bin/env bash
set -euo pipefail
root="$(cd "$(dirname "$0")/.." && pwd)"
tmp="$(mktemp -d)"
trap 'rm -rf -- "$tmp"' EXIT
# The installer needs the repository at $HOME/ai, so use a copy and a clean home.
mkdir -p "$tmp/ai"
tar -C "$root" --exclude=.git -cf - . | tar -C "$tmp/ai" -xf -
export HOME="$tmp"
"$tmp/ai/install.sh" >/dev/null
count=0
for source in "$tmp"/ai/claude/commands/*.md "$tmp"/ai/claude/agents/*.md; do
  target="$HOME/.claude/${source#"$tmp"/ai/claude/}"
  test -L "$target"
  test "$(readlink -- "$target")" = "$source"
  count=$((count + 1))
done
test "$count" -gt 0
# A second run must succeed and keep the same links.
"$tmp/ai/install.sh" >/dev/null
test "$(readlink -- "$HOME/.codex/AGENTS.md")" = "$tmp/ai/AGENTS.md"
test "$(readlink -- "$HOME/.claude/CLAUDE.md")" = "$tmp/ai/AGENTS.md"
test "$(readlink -- "$HOME/.agents/AGENTS.md")" = "$tmp/ai/AGENTS.md"
test "$(readlink -- "$HOME/AGENTS.md")" = "$tmp/ai/workspace/AGENTS.md"
test "$(readlink -- "$HOME/.claude/commands/kaizenflow.md")" = "$tmp/ai/claude/commands/kaizenflow.md"
test "$(readlink -- "$HOME/.claude/agents/kaizen-reviewer.md")" = "$tmp/ai/claude/agents/kaizen-reviewer.md"
test "$(readlink -- "$HOME/.claude/commands/samwise.md")" = "$tmp/ai/claude/commands/samwise.md"
test "$(readlink -- "$HOME/.claude/commands/prose-audit.md")" = "$tmp/ai/claude/commands/prose-audit.md"
test "$(readlink -- "$HOME/.claude/commands/settle.md")" = "$tmp/ai/claude/commands/settle.md"
test "$(readlink -- "$HOME/.claude/agents/samwise.md")" = "$tmp/ai/claude/agents/samwise.md"
skill_count=0
for skill_dir in "$tmp"/ai/skills/*; do
  [[ -f "$skill_dir/SKILL.md" ]] || continue
  skill_name="$(basename -- "$skill_dir")"
  for skills_home in "$HOME/.agents/skills" "$HOME/.claude/skills"; do
    test -L "$skills_home/$skill_name"
    test "$(readlink -- "$skills_home/$skill_name")" = "$skill_dir"
  done
  skill_count=$((skill_count + 1))
done
test "$skill_count" -gt 0

# Pre-existing Omarchy comment-only stub at ~/.agents/AGENTS.md is replaced.
rm -- "$HOME/.agents/AGENTS.md"
printf '<!-- Your instructions for every coding agent. Omarchy links this file into each agent harness. -->\n' >"$HOME/.agents/AGENTS.md"
"$tmp/ai/install.sh" >/dev/null
test -L "$HOME/.agents/AGENTS.md"
test "$(readlink -- "$HOME/.agents/AGENTS.md")" = "$tmp/ai/AGENTS.md"

# Pre-existing user-written ~/.agents/AGENTS.md must still be refused and kept intact.
rm -- "$HOME/.agents/AGENTS.md"
printf '<!-- Omarchy stub -->\nKeep my local rule.\n' >"$HOME/.agents/AGENTS.md"
if "$tmp/ai/install.sh" >/dev/null 2>&1; then
  printf 'Expected install.sh to refuse replacing user-written ~/.agents/AGENTS.md\n' >&2
  exit 1
fi
test ! -L "$HOME/.agents/AGENTS.md"
grep -Fq 'Keep my local rule.' "$HOME/.agents/AGENTS.md"

printf 'Installer check passed: %s Claude links, %s skills.\n' "$count" "$skill_count"
