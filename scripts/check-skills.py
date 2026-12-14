#!/usr/bin/env python3
"""Validate skill frontmatter, local markdown links, and skill references."""

from pathlib import Path
import re
import sys


ROOT = Path(__file__).resolve().parent.parent
SKILLS_DIR = ROOT / "skills"
LINK_RE = re.compile(r"\[[^\]]*\]\(([^)]+)\)")
URL_RE = re.compile(r"https?://\S+")
SKILL_PATH_RE = re.compile(r"(?:\$HOME/ai/)?skills/([A-Za-z0-9_-]+)/([A-Za-z0-9_./-]+)")


def parse_frontmatter(path: Path) -> tuple[dict[str, str], list[str]]:
    errors: list[str] = []
    text = path.read_text(encoding="utf-8")
    if not text.startswith("---\n"):
        return {}, [f"{path.relative_to(ROOT)}: missing YAML frontmatter (add --- header with name and description)"]
    parts = text.split("\n---\n", 1)
    if len(parts) != 2:
        return {}, [f"{path.relative_to(ROOT)}: unterminated YAML frontmatter"]
    fields: dict[str, str] = {}
    for line in parts[0].splitlines()[1:]:
        if not line.strip() or line.startswith((" ", "\t", "#")):
            continue
        if ":" in line:
            key, value = line.split(":", 1)
            fields[key.strip()] = value.strip().strip('"').strip("'")
    return fields, errors


def check_links(path: Path) -> list[str]:
    errors: list[str] = []
    text = path.read_text(encoding="utf-8")
    for raw_target in LINK_RE.findall(text):
        target = raw_target.split("#", 1)[0].strip()
        if not target or "://" in target or target.startswith("mailto:"):
            continue
        resolved = (path.parent / target).resolve()
        if not resolved.exists():
            errors.append(
                f"{path.relative_to(ROOT)}: broken relative link '{raw_target}' "
                f"(fix target path or remove dead link)"
            )
    for skill_name, rel_file in SKILL_PATH_RE.findall(URL_RE.sub("", text)):
        if "*" in skill_name or "<" in skill_name or "*" in rel_file or "<" in rel_file:
            continue
        resolved = SKILLS_DIR / skill_name / rel_file
        if not resolved.exists():
            errors.append(
                f"{path.relative_to(ROOT)}: missing skill file 'skills/{skill_name}/{rel_file}' "
                f"(add the skill or remove the reference)"
            )
    return errors


def check_skill_lists(path: Path, skill_names: set[str]) -> list[str]:
    errors: list[str] = []
    for line in path.read_text(encoding="utf-8").splitlines():
        match = re.match(r"^- `([A-Za-z0-9_-]+)`:", line)
        if match and match.group(1) not in skill_names:
            name = match.group(1)
            errors.append(
                f"{path.relative_to(ROOT)}: listed skill '{name}' does not exist in skills/{name}/SKILL.md"
            )
    return errors


def main() -> int:
    errors: list[str] = []
    skill_dirs = sorted(p for p in SKILLS_DIR.iterdir() if p.is_dir())
    skill_names: set[str] = set()

    for skill_dir in skill_dirs:
        skill_md = skill_dir / "SKILL.md"
        if not skill_md.is_file():
            errors.append(f"skills/{skill_dir.name}: missing SKILL.md")
            continue
        fields, fm_errors = parse_frontmatter(skill_md)
        errors.extend(fm_errors)
        name = fields.get("name", "")
        if name != skill_dir.name:
            errors.append(
                f"{skill_md.relative_to(ROOT)}: frontmatter name '{name}' does not match directory '{skill_dir.name}'"
            )
        if not fields.get("description"):
            errors.append(f"{skill_md.relative_to(ROOT)}: missing non-empty frontmatter description")
        skill_names.add(skill_dir.name)
        errors.extend(check_links(skill_md))

    doc_files = [
        ROOT / "AGENTS.md",
        ROOT / "workspace" / "AGENTS.md",
        ROOT / "conventions" / "cpp.md",
        ROOT / "README.md",
        *sorted((ROOT / "claude" / "commands").glob("*.md")),
        *sorted((ROOT / "claude" / "agents").glob("*.md")),
    ]
    for doc_file in doc_files:
        if doc_file.is_file():
            errors.extend(check_links(doc_file))

    for list_file in (
        ROOT / "AGENTS.md",
        SKILLS_DIR / "cpp-principles" / "SKILL.md",
        SKILLS_DIR / "perf-optimization" / "SKILL.md",
    ):
        if list_file.is_file():
            errors.extend(check_skill_lists(list_file, skill_names))

    if errors:
        for err in errors:
            print(err, file=sys.stderr)
        return 1
    print(f"Skill check passed: {len(skill_names)} skills validated.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
