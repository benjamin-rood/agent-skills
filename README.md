# agent-skills

A personal collection of [Agent Skills](https://docs.claude.com/en/docs/claude-code/skills) for Claude and Claude Code.

Each directory is one skill: a `SKILL.md` with YAML frontmatter declaring the
skill's `name` and `description`, plus any reference material it loads on
demand. Claude reads the descriptions to decide when a skill applies, so the
description is the whole of the trigger logic.

## Skills

| Skill | What it does |
|---|---|
| [`spec-driven-dev`](spec-driven-dev/) | Plan and decompose a project into per-module implementation specs that coding agents execute against. Standalone — no external dependencies. |
| [`targeted-sdd`](targeted-sdd/) | Plan a bounded change (a feature, bugfix or refactor) to an existing codebase for agent-driven implementation: a context document, a targeted spec, and success criteria named before their gates. The smaller sibling of `spec-driven-dev`, for work that is not a whole new system. |
| [`progress-table`](progress-table/) | Write a progress update as one outcome sentence and one table (unit of work, size, status, result) instead of prose, with a text graph when the reader needs a trend. Measures every cell from the real state. |
| [`pragmatapro-diagrams`](pragmatapro-diagrams/) | Draw boxes, sequence, class, entity-relationship, tree and metro-map diagrams in plain text with the PragmataPro font's line characters (diagonals, junctions in eight directions, dots, hops, crow's feet). A small script picks the characters and reports every broken line. PragmataPro is a commercial font and is not included. |
| [`diagnose-crash`](diagnose-crash/) | Diagnose a crash from the record the OS kept (systemd-coredump on Linux, `.ips` crash reports on macOS): the mechanism, where the fault lives, and how to fix it, whichever project owns it. Platform notes in `linux.md` and `macos.md`; `omarchy.md` applies on Omarchy systems only. Adapted from [Omarchy](https://github.com/basecamp/omarchy)'s skill (MIT; see its [LICENSE](diagnose-crash/LICENSE)). |

### spec-driven-dev

The substantial one. Write comprehensive specifications *before* touching
code, then let agents implement against them — front-loading decisions and
review into the spec phase instead of being interrupted dozens of times
during implementation.

The pipeline runs `design.md` → phase-scoped design reference → per-module
specs, where each spec carries both the implementation contract (signatures,
data formats, behaviour rules, error handling, success criteria) and the
tasks that implement it. The spec is the authoritative contract; the design
doc is background. When they conflict, the spec wins.

Reference material in [`spec-driven-dev/references/`](spec-driven-dev/references/)
covers spec anatomy, task anatomy, and phase scoping.

## Installation

Skills live in `~/.claude/skills/` (personal, all projects) or
`.claude/skills/` (project-scoped, checked in alongside the code).

```sh
git clone git@github.com:benjamin-rood/agent-skills.git
ln -s "$PWD/agent-skills/spec-driven-dev" ~/.claude/skills/spec-driven-dev
```

Symlinking rather than copying keeps an installed skill tracking this repo.
Invoke a skill by name (`/spec-driven-dev`), or let Claude match it from the
description.

## Licence

See [LICENSE](LICENSE) — MIT.
