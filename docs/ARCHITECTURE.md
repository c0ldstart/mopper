# Architecture

This document describes how mopper is organized and how a pass flows through its parts. For how to run it, see [USAGE.md](USAGE.md).

## Principle: one source, many outputs

Mopper's instructions are written once, in `skills/mopper/`. Every other copy of them is generated from that source by `scripts/build_adapters.py`:

- `dist/` holds one instruction file per coding agent, in the location each agent reads.
- `plugins/mopper/skills/mopper/` holds a copy of the skill for the Codex plugin.

Generated files are never edited by hand. Editing the source and regenerating is the only supported way to change behavior.

## Repository layout

```
mopper/
├── LICENSE                       MIT license
├── README.md                     Project overview and install
├── docs/                         Documentation
│   ├── USAGE.md                  How to run mopper and read its reports
│   ├── ARCHITECTURE.md           This file
│   ├── CONTRIBUTING.md           How to change mopper safely
│   └── DISCLAIMER.md             Testing-stage notice and limits of responsibility
├── scripts/
│   └── build_adapters.py         Generates dist/ and the plugin skill copy
├── skills/mopper/                Canonical source
│   ├── SKILL.md                  Router, intensity, decision ladder, criteria, workflow, closing contract
│   └── modes/                    One file per mode
├── dist/                         Generated per-agent instruction files
├── plugins/mopper/               Codex plugin: manifest and generated skill copy
└── .agents/plugins/              Codex marketplace listing
```

## Components

### The skill source (`skills/mopper/`)

- **`SKILL.md`** holds everything shared by every mode:
  - the router, which maps request words to a mode file,
  - intensity (`lite` and full),
  - the decision ladder, which decides whether a candidate should exist,
  - the distinction between unused and unwanted code, and the removal criteria for each kind,
  - the shared five-step workflow,
  - the closing contract that every report uses.
- **`modes/*.md`** hold what is specific to one mode: which steps run, what each bucket means, and what the report adds. Each mode file refers back to the shared workflow rather than repeating it.

### The build script (`scripts/build_adapters.py`)

The script reads `SKILL.md` and the five mode files and does three things:

1. Strips the Claude frontmatter from `SKILL.md`.
2. For single-file agents, inlines every mode file after the shared text, turns file references into in-document references, and shifts heading levels so the combined document stays well-formed.
3. Writes one file per agent into `dist/`, adding the frontmatter some agents require (Cursor and Windsurf). It then mirrors the skill folder into `plugins/mopper/skills/mopper/`.

The script writes nothing outside `dist/` and that one plugin folder.

### Plugin and marketplace files

- `plugins/mopper/plugin.json` is the Codex plugin manifest. Its version and description are maintained by hand.
- `.agents/plugins/marketplace.json` describes the marketplace entry that points to the plugin folder.

Mopper is installed directly from GitHub, not through a marketplace. These files exist for Codex's plugin layout.

## How a pass flows

```
request
  │
  ▼
SKILL.md router ──► modes/<mode>.md
  │
  ▼
1. Baseline          clean tree? START_SHA recorded, build/test/lint run once
  │
  ▼
2. Find candidates   language detectors, then the sweep list
  │
  ▼
3. Decide & verify   decision ladder, then searches for references
  │                  bucket: Dead | Probably dead | Alive
  ▼
4. Remove in batches apply batch, run checks, revert batch if anything regresses
  │                  commit only if the request authorizes it
  ▼
5. Closing contract  Changed · Left alone · Not checked · Risk · Revert
```

Each mode decides which steps run and which buckets are deleted:

| Mode | Steps run | Deletes |
| --- | --- | --- |
| careful | 1–5 | Dead |
| ruthless | 1–5 | Dead (sweeps stubs, debris under their own criteria) |
| report | 1–3, 5 | Nothing |
| dry-run | 1–5 in a temporary worktree | Nothing in the user's repository |
| library | 1–5, exports always Alive | Dead internal code only |

## Key design decisions

- **Decision ladder before removal.** Every candidate first asks whether it should exist. Only the first two answers lead to removal. Suggestions that would be refactoring are reported, not applied.
- **Unused and unwanted are separate.** Unused code is removed once no reference is found. Unwanted code, such as stubs, debug prints, commented-out blocks, dependencies, and config keys, is removed only when its own criteria pass. See `SKILL.md`, "Criteria by kind".
- **Batches, not one large change.** Removals are grouped and checked. A failing batch is reverted alone.
- **Uncommitted by default.** Commits happen only on request, so a pass is reviewed before it enters history.
- **Dry run in a detached worktree.** It leaves no branch behind and does not disturb the user's tree.
- **Recorded start point.** The baseline commit is recorded so every report includes an exact revert command.
- **Scope is the working directory.** Mopper does not read or change code outside it.

## Extension points

- **A new mode:** add `modes/<name>.md`, add its word to the router table in `SKILL.md`, and add the name to `MODES` in `scripts/build_adapters.py`.
- **A new removal kind:** add its criteria to "Criteria by kind" in `SKILL.md` before adding it to any sweep list.
- **A new agent:** add a target to the `targets` dictionary in `scripts/build_adapters.py` and a row to the install table in `README.md`.

## Checking that generated files are current

Regenerate after any change to the source, then confirm `git status` shows no unexpected differences. A future `--check` mode in the build script could fail when the generated files are stale. That mode does not exist yet.