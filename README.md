<p align="center">
  <img src="assets/mopper-logo.png" alt="mopper logo" width="200">
</p>
<h1 align="center">Mopper</h1>

<h3 align="center"><em>Finds the dead code. Proves it's dead. Then he mops.</em></h3

<p align="center">
  <a href="https://github.com/c0ldstart/mopper/stargazers"><img src="https://img.shields.io/github/stars/c0ldstart/mopper?style=for-the-badge&logo=github" alt="GitHub stars"></a>
  <a href="LICENSE"><img src="https://img.shields.io/badge/license-MIT-blue?style=for-the-badge" alt="License: MIT"></a>
  <a href="plugins/mopper/plugin.json"><img src="https://img.shields.io/badge/version-0.1.0-orange?style=for-the-badge" alt="Version 0.1.0"></a>
  <img src="https://img.shields.io/badge/status-testing-red?style=for-the-badge" alt="Status: testing">
  <img src="https://img.shields.io/badge/dependencies-none-brightgreen?style=for-the-badge" alt="No dependencies">
  <img src="https://img.shields.io/badge/PRs-welcome-brightgreen?style=for-the-badge" alt="PRs welcome">
  <img src="https://img.shields.io/badge/Claude-D97757?style=for-the-badge&logo=anthropic&logoColor=white" alt="Claude">
  <img src="https://img.shields.io/badge/Codex-10A37F?style=for-the-badge&logo=openai&logoColor=white" alt="Codex">
  <img src="https://img.shields.io/badge/Copilot-24292F?style=for-the-badge&logo=githubcopilot&logoColor=white" alt="GitHub Copilot">
  <img src="https://img.shields.io/badge/Cursor-000000?style=for-the-badge&logo=cursor&logoColor=white" alt="Cursor">
  <img src="https://img.shields.io/badge/Gemini_CLI-8E75B2?style=for-the-badge&logo=googlegemini&logoColor=white" alt="Gemini CLI">
  <img src="https://img.shields.io/badge/Windsurf-0B100F?style=for-the-badge&logo=codeium&logoColor=white" alt="Windsurf">
  <img src="https://img.shields.io/badge/Cline-000000?style=for-the-badge&logo=cline&logoColor=white" alt="Cline">
  <img src="https://img.shields.io/badge/Aider-14B014?style=for-the-badge&logoColor=white" alt="Aider">
</p>

## 

Mopper is an agent skill for cleaning up code that AI coding agents leave behind: helpers nothing calls, duplicate functions, stubs that were never finished, debug prints, commented-out attempts, and dependencies nothing imports. It works with Claude and with other coding agents, from one shared set of instructions.


> **Testing stage.** Read [DISCLAIMER](docs/DISCLAIMER.md) before you run it. The authors are not responsible for code it deletes or changes, whether or not that was intended.

## Contents

- [Why it exists](#why-it-exists)
- [What it removes](#what-it-removes)
- [Quick start](#quick-start)
- [Modes](#modes)
- [Intensity](#intensity)
- [How a pass works](#how-a-pass-works)
- [Unused is not the same as unwanted](#unused-is-not-the-same-as-unwanted)
- [Safety](#safety)
- [Reports](#reports)
- [Install](#install)
- [Repository layout](#repository-layout)
- [Development](#development)
- [Status and limitations](#status-and-limitations)
- [Documentation](#documentation)
- [License](#license)

## Why it exists

AI agents write code quickly and rarely clean up after themselves. Over time a repo collects:

- helpers and functions that nothing calls,
- duplicates of functions that already exist,
- stubs and placeholders that were never filled in,
- debug prints and logs that were never removed,
- commented-out blocks that were kept "just in case",
- dependencies that were added and never used.

Mopper finds this debris, decides whether each piece should exist, checks it against the rest of the codebase, and removes it in small batches. It does not refactor, restyle, or rewrite working code.

## What it removes

| Kind | Removed when |
| --- | --- |
| Unused functions, classes, constants, files | Nothing references them after a complete search |
| Unused imports, variables, parameters | Nothing reads them |
| Duplicate helpers | An equivalent exists and the duplicate is not the one in use |
| Stubs and placeholders | They have no callers and nothing depends on them |
| Debug prints and logs | Bare debug statements in non-test code; project logging is kept |
| Commented-out code | It is code, not explanation, and no document refers to it |
| Unused dependencies | No import, no build, test, or lint config, no script, and the clean install and build still pass |
| Unused config keys and flags | Nothing in code, tests, docs, or deployment config reads them |

Some things are reported but never removed: single-use abstractions and pass-through wrappers (removing them is refactoring), swallowed errors (changing error handling is not cleanup), and stubs that have callers (that is unfinished work, not debris).

## Quick start

In a repo, ask your agent:

```
mopper
```

Mopper runs in careful mode by default. It reads the repo, finds candidates, checks each one, removes only what passes every check, and reports what it did.

To see what it would do without changing anything:

```
mopper report
```

## Modes

Say the mode in your request. If you don't name one, mopper uses careful.

| Phrase | What happens |
| --- | --- |
| `mopper` | Careful (default). Deletes only code that passes every check. Ambiguous code is listed, not deleted. |
| `mopper ruthless` | Deletes all dead code and sweeps stubs, commented-out blocks, debug prints, and unused config keys, each under its own criteria. Probably-dead code is listed, not deleted. |
| `mopper report` | No edits. Produces the full findings list, sorted by confidence. |
| `mopper dry-run` | Runs the whole pass in a temporary git worktree, then removes it. Your tree is not changed. |
| `mopper library` | Never removes exported symbols. Internal dead code is handled as in careful mode. |

Modes combine:

- `mopper library ruthless` removes internal dead code aggressively and keeps exports.
- `mopper dry-run ruthless` runs the ruthless pass in the temporary worktree.
- `report` overrides any edit mode in the same request.

## Intensity

Intensity is separate from mode. It controls how much of the sweep runs.

- **full** (default): the whole decision ladder and sweep list for the active mode.
- **lite**: removes only unused imports, unused variables, and unreferenced code with zero hits after verification. Skips stub sweeps and duplicate merging.

Intensity never overrides a mode's safety rules.

## How a pass works

Every mode follows the same shared workflow, with different steps enabled.

1. **Baseline.** Confirm a git repo and a clean working tree. Record the current commit (START_SHA). Find the build, test, type-check, and lint commands and record their results. A red baseline is reported, not fixed.
2. **Find candidates.** Run the stack's own detectors (for example `vulture`, `ruff`, `knip`, `eslint`, `staticcheck`, or the compiler's dead-code warnings), then sweep for the patterns detectors miss.
3. **Decide and verify.** Each candidate goes through a decision ladder. The first question is whether the code needs to exist at all. Then mopper searches the whole working directory, checks for dynamic access, framework conventions, public exports, and git history, and sorts each candidate into Dead, Probably dead, or Alive.
4. **Remove in batches.** Removals are grouped by kind, ordered from lowest to highest risk. After each batch, mopper runs the build, tests, type check, and lint. A batch that breaks anything is reverted, and mopper moves on. Batches stay uncommitted unless you ask for commits.
5. **Report.** Every mode ends with the same closing block.

### The decision ladder

For each candidate, mopper asks these in order and stops at the first answer that decides it:

1. Does it need to exist? If nothing needs it, it is a removal candidate.
2. Does an equivalent already exist? If so, remove the duplicate and keep the one in use.
3. Does the standard library or platform already do it? Suggest it; do not apply it.
4. Does an installed dependency already do it? Suggest it; do not apply it.
5. Can it be one readable line? Suggest it; do not apply it.
6. Otherwise, keep the minimum that works, and leave it alone.

Only steps 1 and 2 lead to removal. Steps 3 to 5 are suggestions, because applying them would be refactoring.

## Unused is not the same as unwanted

Mopper treats two kinds of candidate differently.

- **Unused** means nothing references it. Removing it cannot change behavior, provided the search is complete.
- **Unwanted** means something may depend on it, even though it should not be there. Removing it can change behavior, so each kind has its own rule:
  - **Stubs** are removed only if nothing calls them. A stub with callers is reported as unfinished work.
  - **Debug prints** are removed when they are bare debugging statements. Project logging, metrics, and audit logs are kept.
  - **Commented-out code** is removed when it is code and no document refers to it. Explanatory comments, license headers, and issue-linked TODOs are kept.
  - **Unused dependencies** are removed only when no code, build config, test config, lint config, script, CI job, or hook uses them, and the clean install and build still pass.
  - **Unused config keys** are removed only when nothing reads them, including deployment config.

A candidate that fails its kind's rule is reported under "Left alone" with the reason.

## Safety

- **Scope.** Mopper works only inside the current working directory, and only when you invoke it.
- **Clean tree.** Edit modes refuse to start on a dirty working tree. Report and dry-run modes do not need a clean tree.
- **Batches and checks.** Every batch is checked after it is applied. A batch that breaks the build, tests, or type check is reverted.
- **No commits by default.** Mopper commits only when your request says so.
- **Tests are never edited to pass.** A failing test after a removal means the removal was wrong.
- **Dry run is isolated.** It uses a detached git worktree in a temporary directory. It creates no branch in your repo, and it checks that your tree is unchanged after cleanup.
- **Conservative where it matters.** Weakly tested code, and code touching data, auth, or money, are left in place in every mode, and the report says why.
- **Revert is always listed.** Every pass ends with the exact command to undo it, using the START_SHA recorded at baseline.

## Reports

Every mode ends with the same closing block:

- **Changed**: what was removed or reported, grouped by kind, with file paths.
- **Left alone**: what was kept on purpose, with the reason.
- **Not checked**: anything that could not be verified, such as a project with no tests.
- **Risk**: what to know before relying on the pass.
- **Revert**: the command that undoes the pass.

The report opens with a one- or two-sentence summary of whether the codebase is healthier. If the pass found the cause of the debris, the report names it and suggests one cheap guard against it. Mopper suggests the guard but does not implement it.

## Install

Mopper is not listed in any marketplace. Install it straight from GitHub.

Agents that support the `skills` CLI:

```
npx -y skills add c0ldstart/mopper --skill mopper -y
```

Any other agent: clone the repo and copy the instruction file that matches your agent.

```
git clone https://github.com/c0ldstart/mopper
cd mopper
python3 scripts/build_adapters.py
```

Then copy the matching file into the root of the repo you want cleaned:

| Agent | Copy from `dist/` | Into your repo |
| --- | --- | --- |
| Claude Code, Claude.ai | `skills/mopper/` (the folder) | `~/.claude/skills/`, or upload `SKILL.md` where you manage skills |
| OpenAI Codex, and any tool that reads `AGENTS.md` | `codex/AGENTS.md` | `AGENTS.md` |
| GitHub Copilot | `github-copilot/.github/copilot-instructions.md` | `.github/copilot-instructions.md` |
| Gemini CLI | `gemini-cli/GEMINI.md` | `GEMINI.md` |
| Cursor | `cursor/.cursor/rules/mopper.mdc` | `.cursor/rules/mopper.mdc` |
| Windsurf | `windsurf/.windsurf/rules/mopper.md` | `.windsurf/rules/mopper.md` |
| Cline | `cline/.clinerules/mopper.md` | `.clinerules/mopper.md` |
| Aider | `aider/CONVENTIONS.md` | `CONVENTIONS.md`, then add `read: CONVENTIONS.md` to `.aider.conf.yml` |

Agents without a skill system read the same instructions from their rules file, with every mode inline. Once installed, say `mopper` in chat.

## Repository layout

```
├── LICENSE                           MIT license
├── README.md                         This file
├── CONTRIBUTING.md                   How to change mopper safely
├── .gitignore
├── docs/
│   ├── USAGE.md                      How to run mopper and read its reports
│   ├── ARCHITECTURE.md               How the parts fit together
│   └── DISCLAIMER.md                 Testing-stage notice and limits of responsibility
├── scripts/
│   └── build_adapters.py             Generates dist/ and the plugin skill copy
├── skills/
│   └── mopper/                       Canonical source. Edit here.
│       ├── SKILL.md                  Router, intensity, decision ladder, criteria, workflow, closing contract
│       └── modes/
│           ├── careful.md
│           ├── ruthless.md
│           ├── report.md
│           ├── dry-run.md
│           └── library.md
├── dist/                             Generated per-agent files. Do not edit.
│   ├── codex/AGENTS.md
│   ├── github-copilot/.github/copilot-instructions.md
│   ├── gemini-cli/GEMINI.md
│   ├── aider/CONVENTIONS.md
│   ├── cline/.clinerules/mopper.md
│   ├── cursor/.cursor/rules/mopper.mdc
│   └── windsurf/.windsurf/rules/mopper.md
├── plugins/
│   └── mopper/
│       ├── plugin.json               Plugin manifest
│       └── skills/mopper/            Generated copy of skills/mopper/. Do not edit.
└── .agents/
    └── plugins/
        └── marketplace.json          Codex marketplace listing for the plugin
```

Where to make changes:

- Behavior, rules, and wording: `skills/mopper/`.
- Install instructions and project description: `README.md`.
- How per-agent files are generated: `scripts/build_adapters.py`.
- Plugin version and description: `plugins/mopper/plugin.json`.

## Development

Edit the canonical skill, then regenerate the derived files:

```
python3 scripts/build_adapters.py
```

This rewrites everything under `dist/` and refreshes `plugins/mopper/skills/mopper/`. Commit the source and the regenerated files together, so the repo stays consistent.

Keep these rules when editing:

- Never edit `dist/` or `plugins/mopper/skills/` by hand. The next regeneration overwrites those edits.
- Keep the closing contract the same in every mode file. The contract is what makes reports comparable.
- Any new removal kind needs its own criteria in `SKILL.md` under "Criteria by kind" before it can be swept.
- Keep mode files short. Shared rules belong in `SKILL.md`.

## Status and limitations

- Mopper has not yet been tested enough end to end in each supported agent. Check the install and a `mopper report` run in each one you use.
- The `npx skills add` command follows the format used by other skills. Confirm it works for this repo before relying on it.
- Mopper depends on the project's own tools. A repo with no tests, no linter, or no type checker gets fewer removals and a weaker report.
- Detectors have false positives and false negatives. Mopper checks each candidate, but a person should review anything listed under "Probably dead" or "Left alone".
- Mopper does not restructure code. It will not merge modules, collapse abstractions, or rename things.

## Documentation

- [DISCLAIMER](docs/DISCLAIMER.md): testing-stage notice, your responsibilities, and limits of liability.
- [USAGE](docs/USAGE.md): how to run mopper, read its reports, and revert a pass.
- [ARCHITECTURE](docs/ARCHITECTURE.md): how the source, build script, and generated files fit together.


## Contribute to Mopper 

- [CONTRIBUTING](CONTRIBUTING.md): how to change mopper safely.
## License

Mopper is released under the [MIT License](LICENSE.md). It is provided "AS IS", without warranty. See [docs/DISCLAIMER.md](docs/DISCLAIMER.md) for what that means in practice.
