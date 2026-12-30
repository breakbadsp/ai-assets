#!/usr/bin/env python3
"""Print the numbers that show how a repository takes change. Read only.

Usage: change-numbers.py REPO [--since YYYY-MM-DD] [--until YYYY-MM-DD]
                         [--rev REV] [--list] [--test GLOB] [--generated GLOB]

One change = one first-parent commit of REV (default: the default branch of
origin, else HEAD): a merged pull request, a squash, or a direct commit.
--since is included, --until is not. Dates are UTC commit dates.
--list prints one tab-separated row for each change, to choose a sample.
--test and --generated add path globs for a project with its own names.

Git history does not change, so run it again for an older window in place of
storing the numbers: then both windows use the same definitions.
"""
import argparse
import collections
import datetime as dt
import fnmatch
import io
import itertools
import math
import os
import re
import subprocess
import sys

EARLY_DAYS = 14  # a line that goes away sooner than this was "replaced early"
PAIR_MIN = 4  # changes that two files must share to be a pair
PAIR_SCORE = 0.25  # together² / (changes of a × changes of b): 1 = always together

SOURCE = set(
    "rs c cc cpp cxx h hh hpp hxx ts tsx js jsx mjs cjs vue svelte py go java kt swift cs rb php"
    " scala sh bash sql css scss html qml lua zig ex exs hs ml proto".split()
)
GENERATED_RE = re.compile(
    r"(^|/)(generated|gen|vendor|third_party|node_modules|dist)/|(^|/)[^/]*(\.lock|-lock\.(json|ya?ml)|\.min\.\w+|\.pb\.\w+)$"
)
TEST_RE = re.compile(
    r"(^|/)(tests?|testing|__tests__|spec|e2e|bench(es|marks?)?|fuzz|fixtures?|testdata|golden|snapshots?|verification)/"
    r"|(^|/)(test(s|ing)?|test[_-][^/]*|[^/]*[._-](tests?|spec|bench))\.\w+$|(^|/)[^/]*Tests?\.\w+$"
)
DOC_RE = re.compile(r"(^|/)docs?/|\.(md|rst|adoc)$")
KINDS = {
    "feat": "add", "feature": "add", "add": "add", "fix": "fix", "bugfix": "fix", "hotfix": "fix",
    "revert": "remove", "remove": "remove", "delete": "remove", "drop": "remove", "refactor": "change",
    "change": "change", "perf": "perf", "test": "test", "tests": "test", "docs": "docs", "doc": "docs",
    "chore": "chore", "ci": "chore", "build": "chore", "style": "chore",
}  # fmt: skip


class Change:
    def __init__(self, sha, time, subject, body):
        self.sha, self.time = sha, time
        merge = re.match(r"Merge pull request #(\d+) from [^/\s]+/(\S+)", subject)
        lines = [line for line in body.split("\n") if line.strip()]
        branch = merge.group(2) if merge else ""
        self.title = lines[0].strip() if merge and lines else subject
        number = merge or re.search(r"\(#(\d+)\)$", subject)
        self.pr = int(number.group(1)) if number else None
        self.kind = kind_of(self.title, branch)
        self.files = collections.defaultdict(set)  # class of file -> paths
        self.added = self.removed = self.lost_early = 0  # source lines
        self.review = None  # (rounds, findings)

    @property
    def name(self):
        return f"#{self.pr}" if self.pr else self.sha[:9]

    @property
    def day(self):
        return dt.datetime.fromtimestamp(self.time, dt.timezone.utc).strftime("%Y-%m-%d")

    @property
    def areas(self):
        return {area(path) for path in self.files["source"]}


def kind_of(title, branch):
    prefix = re.match(r"(\w+)(\([^)]*\))?!?:\s*", title)
    words = (prefix.group(1) if prefix else "", branch.split("/")[0] if "/" in branch else "")
    kind = next((KINDS[word.lower()] for word in words if word.lower() in KINDS), "unknown")
    subject = title[prefix.end() :] if prefix else title
    if kind not in ("fix", "docs", "test", "chore") and re.match(r"(remove|delete|drop|revert)\b", subject, re.I):
        return "remove"
    return kind


def area(path):
    """The first two folders: crates/core, web/src, src/engine."""
    return "/".join(path.split("/")[:-1][:2]) or "."


def language(path):
    extension = path.rsplit(".", 1)[-1]
    if extension in ("ts", "tsx", "js", "jsx", "mjs", "cjs"):
        return "ts"
    return "cpp" if extension in ("c", "cc", "cpp", "cxx", "h", "hh", "hpp", "hxx") else extension


def class_of(path, extra):
    if GENERATED_RE.search(path) or any(fnmatch.fnmatch(path, g) for g in extra.generated):
        return "generated"
    if TEST_RE.search(path) or any(fnmatch.fnmatch(path, g) for g in extra.test):
        return "test"
    if DOC_RE.search(path):
        return "docs"
    return "source" if path.rsplit(".", 1)[-1] in SOURCE else "other"


def git(repo, *args):
    # The path of the repository can be a linked worktree. Never run its hooks or pagers.
    return subprocess.run(
        ["git", "-C", repo, *args], check=True, stdout=subprocess.PIPE, text=True, errors="replace"
    ).stdout


def clean_path(raw):
    raw = raw.rstrip("\t")
    if raw.startswith('"') and raw.endswith('"'):
        raw = raw[1:-1]
    return None if raw == "/dev/null" else raw[2:]


def replay(repo, rev, until, extra):
    """Replay the history. Return the changes, the origin of each line at the end, and who replaced what early."""
    changes, tree, replaced = [], {}, collections.Counter()
    log = subprocess.Popen(
        ["git", "-C", repo, "-c", "core.quotePath=false", "log", "--first-parent", "--diff-merges=first-parent",
         "--reverse", "-p", "-U0", "-M", "--diff-algorithm=histogram", "--no-color", "--no-ext-diff",
         "--no-textconv", "--src-prefix=a/", "--dst-prefix=b/", "--format=%x00%H%x1f%ct%x1f%s%x1f%b%x1e",
         rev, "--"],
        stdout=subprocess.PIPE,
    )  # fmt: skip
    pending = {}  # path -> lines after the current change; None = the file is gone
    old = new = None
    source, position, output = [], 0, []

    def end_file():
        nonlocal old, new
        if old is None and new is None:
            return
        if old and old != new:
            pending.setdefault(old, None)
        if new:
            pending[new] = output + source[position:]
        changes[-1].files[class_of(new or old, extra)].add(new or old)
        old = new = None

    def end_change():
        end_file()
        for path, lines in pending.items():
            if lines is None:
                tree.pop(path, None)
        tree.update({path: lines for path, lines in pending.items() if lines is not None})
        pending.clear()

    # Only \n ends a line: a file can contain a lone \r.
    stream = io.TextIOWrapper(log.stdout, encoding="utf-8", errors="replace", newline="\n")
    for line in stream:
        line = line.rstrip("\n")
        if line.startswith("\0"):
            end_change()
            while not line.endswith("\x1e"):
                line += "\n" + next(stream).rstrip("\n")
            sha, time, subject, body = line[1:-1].split("\x1f", 3)
            if until and int(time) >= until:
                log.kill()
                break
            changes.append(Change(sha, int(time), subject, body))
        elif line.startswith("diff --git "):
            end_file()
            names = line[len("diff --git "):]
            # Only a rename has two names, and its own lines give them below.
            old = new = clean_path(names[: len(names) // 2])
            source, position, output = tree.get(old, []), 0, []
        elif line.startswith("rename from "):
            old = clean_path("a/" + line[len("rename from "):].strip('"'))
            source = tree.get(old, [])
        elif line.startswith("rename to "):
            new = clean_path("b/" + line[len("rename to "):].strip('"'))
        elif line.startswith("--- "):
            old = clean_path(line[4:])
            source = tree.get(old, [])
        elif line.startswith("+++ "):
            new = clean_path(line[4:])
        elif hunk := re.match(r"@@ -(\d+)(?:,(\d+))? \+\d+(?:,(\d+))? @@", line):
            start, gone, came = (int(g) if g is not None else 1 for g in hunk.groups())
            left = gone + came
            while left:
                left -= not next(stream).startswith("\\")  # "\ No newline at end of file"
            first = start if gone == 0 else start - 1
            output += source[position:first]
            now = len(changes) - 1
            if old and class_of(old, extra) == "source":
                changes[now].removed += gone
                for origin in source[first : first + gone]:
                    if changes[now].time - changes[origin].time < EARLY_DAYS * 86400:
                        changes[origin].lost_early += 1
                        replaced[origin, now] += 1
            if new and class_of(new, extra) == "source":
                changes[now].added += came
            output += [now] * came
            position = first + gone
    end_change()
    if log.wait() > 0:
        sys.exit("change-numbers.py: git log failed")
    return changes, tree, replaced


def add_reviews(repo, changes):
    """Join the KaizenFlow log. The name of the repository can differ in case from the name of the log."""
    try:
        url = git(repo, "remote", "get-url", "origin").strip()
    except subprocess.CalledProcessError:
        return 0
    slug = "-".join(re.split(r"[/:]", re.sub(r"\.git$", "", url.rstrip("/")))[-2:])
    folder = os.path.join(os.environ.get("XDG_STATE_HOME") or os.path.expanduser("~/.local/state"), "kaizenflow")
    by_pr = {change.pr: change for change in changes if change.pr}
    unread = 0
    for name in os.listdir(folder) if os.path.isdir(folder) else []:
        if name.lower() != f"{slug}.tsv".lower():
            continue
        with open(os.path.join(folder, name), errors="replace") as rows:
            for row in rows:
                cells = row.rstrip("\n").split("\t")
                pr = re.match(r"(?:PR\s*)?#?(\d+)\b", cells[1]) if len(cells) >= 8 else None
                if not pr or not all(c.isdigit() for c in cells[4:7]):
                    unread += cells[0] != "date"
                elif int(pr.group(1)) in by_pr:
                    # A later row of the same pull request replaces the one before.
                    rounds, blockers, majors = map(int, cells[4:7])
                    by_pr[int(pr.group(1))].review = (rounds, blockers + majors)
    return unread


def rank(values, share):
    values = sorted(values)
    return values[math.ceil(share * len(values)) - 1] if values else 0


def percent(part, whole):
    return f"{100 * part / whole:.0f} %" if whole else "-"


def inline_test_lines(repo, rev, tree):
    """Rust tests live at the end of a source file, in `mod tests {`. Path globs do not see them."""
    found = subprocess.run(
        ["git", "-C", repo, "grep", "-nE", r"^(pub(\([a-z]+\))? )?mod ([a-z_]*_)?tests? \{", rev, "--", "*.rs"],
        stdout=subprocess.PIPE, text=True, errors="replace",
    ).stdout  # fmt: skip
    lines = {}
    for row in found.splitlines():
        path, number = row[len(rev) + 1 :].split(":", 2)[:2]
        if path in tree:
            lines.setdefault(path, len(tree[path]) - int(number) + 1)
    return lines


def report(repo, changes, first, tree, replaced, extra):
    window = changes[first:]
    print(f"# Change numbers: {len(window)} changes, {window[0].day} to {window[-1].day}, at {window[-1].sha[:9]}\n")

    print("## Spread of one change (median / 90th percentile)\n")
    print("| Kind | Changes | Source files | Areas | Test files | Generated files |\n|---|---|---|---|---|---|")
    kinds = collections.defaultdict(list)
    for change in window:
        kinds[change.kind].append(change)
    for kind, group in sorted(kinds.items(), key=lambda item: -len(item[1])):
        cells = [
            f"{rank(sizes, 0.5)} / {rank(sizes, 0.9)}"
            for sizes in (
                [len(c.files["source"]) for c in group],
                [len(c.areas) for c in group],
                [len(c.files["test"]) for c in group],
                [len(c.files["generated"]) for c in group],
            )
        ]
        print(f"| {kind} | {len(group)} | {' | '.join(cells)} |")

    added, removed = sum(c.added for c in window), sum(c.removed for c in window)
    # Count a replaced line in the window that replaced it. Counted in the window that added it,
    # a line that goes away just after the end of a window would be in no run.
    early = {pair: n for pair, n in replaced.items() if pair[1] >= first}
    print(f"\n## Rework\n\n- Source lines: {added} added, {removed} removed. Of the removed ones, ", end="")
    print(f"{sum(early.values())} ({percent(sum(early.values()), removed)}) were less than {EARLY_DAYS} days old.")
    # Lines that a change replaces inside its own series of commits never reach the first-parent history.
    for (origin, now), n in sorted(early.items(), key=lambda item: -item[1])[:6]:
        days = (changes[now].time - changes[origin].time) // 86400
        print(f"  - {changes[origin].name} lost {n} lines to {changes[now].name} after {days} days")
    print(f"- Fixes: {len(kinds['fix'])} of {len(window)} changes, {percent(len(kinds['fix']), len(window))}.")
    reviews = [c.review for c in window if c.review]
    if reviews:
        print(f"- Reviews: {len(reviews)} of {len(window)} changes have a row in the log. ", end="")
        print(f"Blockers and majors for each: {sum(r[1] for r in reviews) / len(reviews):.1f}. ", end="")
        again = sum(r[0] > 1 for r in reviews)
        print(f"Second round: {again}, {percent(again, len(reviews))}.")
    else:
        print("- Reviews: no rows in the KaizenFlow log.")

    touched, together = collections.Counter(), collections.Counter()
    for change in window:
        paths = sorted(change.files["source"])
        touched.update(paths)
        together.update(p for p in itertools.combinations(paths, 2) if area(p[0]) != area(p[1]))
    pairs = [(n * n / (touched[a] * touched[b]), n, a, b) for (a, b), n in together.items() if n >= PAIR_MIN]
    pairs = sorted((p for p in pairs if p[0] >= PAIR_SCORE and p[2] in tree and p[3] in tree), reverse=True)
    print("\n## Files in different areas that change together\n")
    # No compiler sees a link between two languages, so these pairs come first.
    for title, same in (("Two languages", False), ("One language", True)):
        group = [p for p in pairs if (language(p[2]) == language(p[3])) == same]
        print(f"- {title}: {len(group)} pairs")
        for _, n, a, b in group[:5]:
            print(f"  - {n} times: {a} (of {touched[a]}) and {b} (of {touched[b]})")

    print("\n## Size at the end of the window\n")
    lines = collections.Counter()
    inline = inline_test_lines(repo, window[-1].sha, tree)
    for path, origins in tree.items():
        kind = class_of(path, extra)
        tests = inline.get(path, 0) if kind == "source" else 0
        lines[kind] += len(origins) - tests
        lines["test"] += tests
    print(f"Source {lines['source']} lines, tests {lines['test']}: ", end="")
    print(f"{lines['test'] / max(lines['source'], 1):.1f} test lines for each source line. Docs {lines['docs']}.")

    authors = collections.Counter()
    span = [f"{changes[first - 1].sha}..{window[-1].sha}"] if first else [window[-1].sha]
    trailer = "%(trailers:key=Co-Authored-By,valueonly,separator=%x1f)"
    for line in git(repo, "log", "--no-merges", f"--format={trailer}", *span).split("\n")[:-1]:
        authors[re.sub(r"\s*<.*", "", line.split("\x1f")[0]) or "no co-author"] += 1
    print("\n## Co-authors of the commits\n")
    print(", ".join(f"{name} {n}" for name, n in authors.most_common(5)) + ".")


def print_list(window):
    print("change\tday\tkind\tsource\tareas\ttest\tgenerated\tdocs\t+source\t-source\tlost_early\trounds\tfindings\ttitle")
    for c in window:
        counts = [len(c.files["source"]), len(c.areas), *(len(c.files[k]) for k in ("test", "generated", "docs"))]
        cells = [c.name, c.day, c.kind, *counts, c.added, c.removed, c.lost_early, *(c.review or ("-", "-")), c.title]
        print("\t".join(str(cell).replace("\t", " ") for cell in cells))


def day(text):
    return int(dt.datetime.strptime(text, "%Y-%m-%d").replace(tzinfo=dt.timezone.utc).timestamp())


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("repo")
    parser.add_argument("--since", type=day, default=0)
    parser.add_argument("--until", type=day)
    parser.add_argument("--rev")
    parser.add_argument("--list", action="store_true")
    parser.add_argument("--test", action="append", default=[], metavar="GLOB")
    parser.add_argument("--generated", action="append", default=[], metavar="GLOB")
    args = parser.parse_args()

    if not args.rev:
        head = subprocess.run(
            ["git", "-C", args.repo, "rev-parse", "--verify", "-q", "origin/HEAD"], stdout=subprocess.PIPE, text=True
        ).stdout.strip()
        args.rev = head or "HEAD"
    rev = git(args.repo, "rev-parse", "--verify", f"{args.rev}^{{commit}}").strip()
    if git(args.repo, "rev-parse", "--is-shallow-repository").strip() == "true":
        sys.exit("change-numbers.py: this is a shallow clone. Fetch the full history first.")
    changes, tree, replaced = replay(args.repo, rev, args.until, args)
    first = next((i for i, change in enumerate(changes) if change.time >= args.since), len(changes))
    if first == len(changes):
        sys.exit("change-numbers.py: no changes in this window")
    unread = add_reviews(args.repo, changes)
    if unread:
        print(f"{unread} rows of the review log have no pull request or no counts: read them by hand.", file=sys.stderr)
    if args.list:
        print_list(changes[first:])
    else:
        report(args.repo, changes, first, tree, replaced, args)


if __name__ == "__main__":
    main()
