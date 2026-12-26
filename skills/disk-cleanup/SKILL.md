---
name: disk-cleanup
description: "Analyse disk usage on this Omarchy (Arch, btrfs) machine and remove what the owner approves. Use when asked to free disk space, find what fills the disk, or run /disk-cleanup. Pass `report` for a read-only run."
---

# Disk cleanup

Measure, propose, get approval, delete, measure again. An unattended or `report` run stops after step 2.

## 1. Measure

Run `$HOME/ai/skills/disk-cleanup/scripts/disk-report.sh`. It is read-only and takes seconds.
Look further only into large entries that the report does not explain.

## 2. Propose

Show one table, largest first: item, size, last used, what it costs to get back. Put each item in a group:

- **Rebuildable**: gitignored build directories idle for 5 days or more, package manager caches, unused toolchains, dangling images.
- **Owner decides**: databases, recordings, VM and emulator images, container volumes, downloads, worktrees, anything you cannot identify.
- **Leave**: anything in use or changed in the last day.

Recommend a set and give its total. If a folder grows without limit, find the cause and report that too: deleting only resets the clock.

## 3. Delete

Delete only what the owner approved in this conversation. Just before each deletion, check again that nothing uses it: `fuser`/`lsof` for files, and running builds or agent sessions for worktrees. Other agents work on this machine at the same time.

| Item | Command |
| --- | --- |
| Rust `target` | `cargo clean --manifest-path <repo>/Cargo.toml` |
| Other build directory | confirm `git check-ignore`, then remove that exact path |
| npm, uv | `npm cache clean --force`, `uv cache prune` |
| mise tools | `mise prune` (review `--dry-run` first) |
| Rust toolchains | `rustup toolchain uninstall <name>`, after checking `rust-toolchain.toml` files |
| Podman | `podman image prune` (dangling only) |
| pacman | `sudo paccache -rk2`, `sudo paccache -ruk0` |
| Worktree | `git -C <path> status --porcelain --ignored`, then `git worktree remove <path>`, never with `--force` |

Write paths out in full in `rm` commands. Claude Code blocks `rm` on a variable, so check first, then delete by literal path or glob.
For SQLite files, remove the `-wal` and `-shm` files with the main file, and select by the date in the name: the side files have newer modification times.

Never:

- remove a worktree with uncommitted or unpushed work. Removing only its build directory is fine.
- remove a worktree with ignored files other than build output or caches (`.env`, databases, recordings) unless the owner approved those files by name. Git deletes ignored files without a warning.
- use `podman system prune --volumes`, or `-a` without approval for the named images.
- empty the pacman cache completely: the previous versions are the way back from a bad update.
- delete snapshots by hand. Snapper and Limine manage them.
- touch `~/.t3/userdata`, `~/.claude`, `~/.codex`, or browser profiles in `~/.config`.

## 4. Report

Give free space before and after from `df -h /`, what was removed, and what was skipped and why.
Root snapshots can keep deleted system files allocated until they expire. `/home` is a separate subvolume, so space there normally returns at once.
The disk may use btrfs compression, and `du` shows sizes before compression. Quote `du` totals as upper limits, and the `df` change as the result.
