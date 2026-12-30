# Personal AI assets

Shared instructions and language conventions for AI coding tools.

- `AGENTS.md`: global agent guidance.
- `conventions/cpp.md`: a pointer to the C++ skills, kept for existing references.
- `workspace/AGENTS.md`: guidance for the home development workspace.
- `skills/`: shared PStack skills for simpler code, automation, and verification.
- [visualize-system](skills/visualize-system/SKILL.md) creates offline, interactive guides that trace requests through a project's modules, threads and queues. Try `$visualize-system trace "one client request"`.
- `skills/cpp-*`: the C++ coding standards, one skill per topic. `AGENTS.md`
  routes each C++ task to its skill.
- `skills/perf-*`: the performance improvement plan (`perf-optimization`) and
  one skill for each step: tests, profiling, removing work, memory, I/O, CPU,
  data layout, and false sharing.
- `docs/kaizenflow.md`, `claude/commands/kaizenflow.md`, and `claude/agents/kaizen-reviewer.md` contain the KaizenFlow workflow and reviewer prompts. `scripts/flow-cost.py` measures the cost of KaizenFlow runs.
- `skills/samwise-gardening`, `claude/agents/samwise.md`, and `claude/commands/samwise.md` are the codebase gardener. `templates/github/samwise.yml` is a copyable GitHub Actions workflow. It is not active in this repository.
- `claude/commands/prose-audit.md` is the `/prose-audit` command. It audits unstructured agent-facing text.
- `claude/commands/settle.md` is the `/settle` command. It runs the `Settle` workflow in `AGENTS.md`.
- `skills/disk-cleanup` is the `/disk-cleanup` skill. It reports disk usage and deletes only what the owner approves.
- `skills/change-cost` is the `/change-cost` skill. It analyses how hard a repository is to change and why, and compares with the last run. It changes nothing and keeps its reports in `~/.local/state/change-cost/`.
- `install.sh`: links these assets into the locations agents discover.

## Restore or install

Clone this repository into `~/ai`, then run:

```sh
git clone https://github.com/breakbadsp/ai-assets.git ~/ai
cd ~/ai
./install.sh
```

The installer creates these links:

- `~/.codex/AGENTS.md` → `~/ai/AGENTS.md`
- `~/.claude/CLAUDE.md` → `~/ai/AGENTS.md`
- `~/.agents/AGENTS.md` → `~/ai/AGENTS.md`
- `~/AGENTS.md` → `~/ai/workspace/AGENTS.md`
- `~/.codex/conventions/cpp.md` → `~/ai/conventions/cpp.md`
- `~/.claude/commands/<name>.md` → matching files in `~/ai/claude/commands/`
- `~/.claude/agents/<name>.md` → matching files in `~/ai/claude/agents/`
- `~/.agents/skills/<skill-name>` → matching directories in `~/ai/skills/`
- `~/.claude/skills/<skill-name>` → matching directories in `~/ai/skills/`

The `cpp.md` link preserves compatibility with older project references.
The installer refuses to overwrite existing files or unrelated links.
The repository must be installed at `~/ai` because the guidance uses that path.

## Shared skills

The original skills come from [Poteto's pstack](https://github.com/cursor/plugins/tree/a66a8931c2dd71f1ed6abf6a52b1898a9f389ae4/pstack),
at commit `a66a8931c2dd71f1ed6abf6a52b1898a9f389ae4`. The
[upstream MIT license](skills/LICENSE) applies to these skills.

`architect` and `visual-parity` are adapted from
PStack commit `99b609a72323b70204eab407c622f436e858e112`. Each skill records its
source and includes the upstream MIT license. The adaptations remove external
skill and fixed model requirements. Visual parity is a standalone skill.

`create-verification-skill`, `maintain-verification-skill`,
`create-formal-verification-skill`, `maintain-formal-verification-skill`,
and `statechart` come from
[open-pstack](https://github.com/ericlitman/open-pstack/tree/faf5121/plugins/pstack/skills)
commit `faf5121`, which tracks Poteto's pstack for Claude Code. The local
changes add `disable-model-invocation`, remove links to skills this repository
does not include, and add the technique decision tables in
`create-formal-verification-skill/references/techniques.md`. The `statechart` scripts download TLC 1.7.4
(pinned by checksum) and Java through `mise` on the first run.

`correct`, `no-comments`, `no-prose`, and `poteto-mode` come from
[Poteto's pstack](https://github.com/cursor/plugins/tree/aa9d1dfec8a1e0a24e6cd71fb4f85d8ce66e75cb/pstack),
at commit `aa9d1dfec8a1e0a24e6cd71fb4f85d8ce66e75cb`. Each skill records its
source and includes the upstream MIT license. These skills are opt-in.
The local versions adapt skill descriptions and remove dependencies on
unavailable tools and automatic comment and prose audits.
`poteto-mode` keeps the eval playbook that `no-prose` runs. `samwise-gardening`
is local and runs only on request.

To copy `architect` and `visual-parity` into a project, run:

```sh
python3 scripts/sync-pstack-skills.py /path/to/project
python3 scripts/sync-pstack-skills.py /path/to/project --check
```

The command writes `.agents/skills/`. It does not remove extra files.

The sixteen `cpp-*` skills started as the Triangulator C++ coding standards
(commit `790e580`) and the earlier `conventions/cpp.md`. They are now general
C++ rules. Project facts stay in each project. The notes on how the
standards differ from modern_exchng_cpp are in commit `40c70a2`.

The global links make the skills available to Codex and Claude Code in existing
and future projects. `AGENTS.md` selects the C++, performance and verification
skills for relevant tasks. Request other shared skills explicitly. Claude Code loads
`AGENTS.md` through the link `~/.claude/CLAUDE.md`. Codex users can
select one with `/skills`. Full instructions load when a skill is
used. Run `./install.sh` after adding another shared skill.
Use `./install.sh --skills-only` to install skills while preserving existing
guidance links.

## Maintain

Edit the files in this repository; the linked paths reflect changes immediately.
Add conventions for other languages under `conventions/`, then reference them
from `AGENTS.md`. Keep project-specific rules in their project repositories.
Commit and push updates to keep the GitHub backup current:

```sh
git add AGENTS.md conventions workspace skills README.md install.sh
git commit -m "Update AI guidance"
git push
```
