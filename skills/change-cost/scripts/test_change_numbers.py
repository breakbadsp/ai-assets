#!/usr/bin/env python3
"""Run change-numbers.py on a small repository with a known history."""
import os
import subprocess
import sys
import tempfile
import unittest

SCRIPT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "change-numbers.py")
SAME = "".join(f"line {n}\n" for n in range(10))  # git sees a rename only when most lines stay


class ChangeNumbers(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.repo = os.path.join(folder.name, "repo")
        self.env = {
            **{k: v for k, v in os.environ.items() if not k.startswith("GIT_")},
            "XDG_STATE_HOME": folder.name, "GIT_CONFIG_GLOBAL": os.devnull, "GIT_CONFIG_SYSTEM": os.devnull,
            "GIT_AUTHOR_NAME": "a", "GIT_AUTHOR_EMAIL": "a@example.com",
            "GIT_COMMITTER_NAME": "a", "GIT_COMMITTER_EMAIL": "a@example.com",
        }  # fmt: skip
        subprocess.run(["git", "init", "-q", "-b", "main", self.repo], check=True, env=self.env)
        self.git("remote", "add", "origin", "https://example.com/Owner/Repo.git")

        # A lone \r and no newline at the end are both one line for git.
        self.write("core/a.rs", SAME + "one\ntwo\rstill two\nthree\nfour")
        self.write("web/b.ts", "b1\nb2\n")
        self.commit("2026-01-01", "feat: start (#1)")
        # Two of the lines go away after 4 days, and the file gets a new name.
        self.git("mv", "core/a.rs", "core/new name.rs")
        self.write("core/new name.rs", SAME + "one\nTWO\nthree\nFOUR\nmod tests {\n}\n")
        self.write("web/b.ts", "b1\nb2\n-- not a header\n")
        self.write("web/tests/b.ts", "t\n")
        self.write("web/generated/x.ts", "g\n")
        self.commit("2026-01-05", "fix(core): two and four (#2)")
        # This line is 30 days old, so it is not early.
        self.write("web/b.ts", "B1\nb2\n-- not a header\n")
        self.git("checkout", "-q", "-b", "feat/x")
        self.commit("2026-01-31", "wip")
        self.git("checkout", "-q", "main")
        self.git("merge", "-q", "--no-ff", "feat/x", "-m", "Merge pull request #3 from o/feat/x\n\nDrop b1",
                 date="2026-01-31")  # fmt: skip

        os.mkdir(os.path.join(folder.name, "kaizenflow"))
        with open(os.path.join(folder.name, "kaizenflow", "owner-repo.tsv"), "w") as log:
            log.write("2026-01-05\t#2 two\tdeep\tx\t2\t1\t3\tmerged\t-\nPR3\tmerged\n")

    def git(self, *args, date="2026-01-01"):
        env = {**self.env, "GIT_AUTHOR_DATE": f"{date}T12:00:00Z", "GIT_COMMITTER_DATE": f"{date}T12:00:00Z"}
        subprocess.run(["git", "-C", self.repo, *args], check=True, env=env)

    def write(self, path, text):
        path = os.path.join(self.repo, path)
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(path, "w", newline="") as file:
            file.write(text)

    def commit(self, date, message):
        self.git("add", "-A")
        self.git("commit", "-q", "-m", message, date=date)

    def run_script(self, *args):
        return subprocess.run(
            [sys.executable, SCRIPT, self.repo, *args], check=True, env=self.env, stdout=subprocess.PIPE, text=True
        ).stdout

    def rows(self, *args):
        header, *rows = [line.split("\t") for line in self.run_script("--list", *args).splitlines()]
        return {row[0]: dict(zip(header, row)) for row in rows}

    def test_list(self):
        rows = self.rows()
        self.assertEqual([(r["change"], r["day"], r["kind"]) for r in rows.values()],
                         [("#1", "2026-01-01", "add"), ("#2", "2026-01-05", "fix"), ("#3", "2026-01-31", "remove")])  # fmt: skip
        self.assertEqual(rows["#1"]["+source"], "16")
        self.assertEqual(rows["#1"]["lost_early"], "2")
        self.assertEqual({k: rows["#2"][k] for k in ("source", "areas", "test", "generated", "+source", "-source", "rounds", "findings")},
                         {"source": "2", "areas": "2", "test": "1", "generated": "1", "+source": "5", "-source": "2", "rounds": "2", "findings": "4"})  # fmt: skip
        self.assertEqual(rows["#2"]["lost_early"], "0")
        self.assertEqual(rows["#3"]["title"], "Drop b1")

    def test_window(self):
        self.assertEqual(list(self.rows("--since", "2026-01-02", "--until", "2026-01-31")), ["#2"])

    def test_window_counts_lines_that_it_replaced(self):
        text = self.run_script("--since", "2026-01-02", "--until", "2026-01-31")
        self.assertIn("Source lines: 5 added, 2 removed. Of the removed ones, 2 (100 %) were less than 14 days old.", text)
        text = self.run_script("--since", "2026-01-31")
        self.assertIn("Source lines: 1 added, 1 removed. Of the removed ones, 0 (0 %) were less than 14 days old.", text)

    def test_a_fix_that_removes_is_a_fix(self):
        for title in ("fix: drop a file", "feat: drop a feature", "Remove a feature"):
            self.write("core/x.rs", title)
            self.commit("2026-02-01", title)
        kinds = [row["kind"] for row in self.rows("--since", "2026-02-01").values()]
        self.assertEqual(kinds, ["fix", "remove", "remove"])

    def test_extra_class(self):
        self.assertEqual(self.rows("--generated", "web/*")["#1"]["+source"], "14")

    def test_pairs(self):
        for n in range(4):
            self.write("core/x.rs", f"{n}\n")
            self.write("web/x.ts", f"{n}\n")
            self.write("web/y.ts", f"{n}\n")
            self.commit("2026-02-01", f"feat: {n}")
        text = self.run_script("--since", "2026-02-01")
        self.assertIn("- Two languages: 2 pairs\n", text)  # x.ts and y.ts are in one area
        self.assertIn("  - 4 times: core/x.rs (of 4) and web/x.ts (of 4)\n", text)
        self.assertIn("- One language: 0 pairs\n", text)

    def test_report(self):
        text = self.run_script()
        self.assertIn("Source lines: 22 added, 3 removed. Of the removed ones, 2 (67 %) were less than 14 days old.", text)
        self.assertIn("#1 lost 2 lines to #2 after 4 days", text)
        self.assertIn("Reviews: 1 of 3 changes have a row in the log. Blockers and majors for each: 4.0.", text)
        self.assertIn("Source 17 lines, tests 3:", text)  # 2 of them are the inline tests of the Rust file


if __name__ == "__main__":
    unittest.main()
