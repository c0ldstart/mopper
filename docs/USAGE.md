# Usage

This document covers how to run mopper, what each mode does, and what to expect from a pass. Read [DISCLAIMER.md](DISCLAIMER.md) before your first run.

## Before you start

- Work in a git repository. Mopper needs git for its safety checks.
- Commit or stash your work. Edit modes refuse to start on a dirty working tree.
- Use a branch you can throw away for your first run.

## Invoking mopper

Say the word in your agent's chat, in a session opened inside the repo:

```
mopper
```

Mopper also responds to `/mopper` where the agent supports slash commands, and to the mode words below.

## Modes

| Request | Mode | What happens |
| --- | --- | --- |
| `mopper` | careful (default) | Deletes only code that passes every check. Ambiguous code is listed, not deleted. |
| `mopper ruthless` | ruthless | Deletes all dead code, and sweeps stubs, commented-out blocks, debug prints, and unused config keys, each under its own criteria. Probably-dead code is listed, not deleted. |
| `mopper report` | report | No edits. Produces the full findings list. |
| `mopper dry-run` | dry-run | Runs the whole pass in a temporary git worktree, then removes it. Your tree is not changed. |
| `mopper library` | library | Never removes exported symbols. |

Modes combine:

- `mopper library ruthless`: removes internal dead code aggressively and keeps exports.
- `mopper dry-run ruthless`: runs the ruthless pass in the temporary worktree.
- `report` overrides any edit mode in the same request.

## Intensity

Add a word to change how far the sweep goes:

- `lite`: removes only unused imports, unused variables, and unreferenced code with zero hits after verification.
- full (default): the whole decision ladder and sweep list for the active mode.

Intensity never overrides a mode's safety rules.

## Recommended first run

1. `mopper report`. Read what mopper would consider, and why.
2. `mopper dry-run`. See what a real pass would change, batch by batch, without touching your tree.
3. Commit or stash, then create a throwaway branch.
4. `mopper`. Let it run, then read the report.
5. Review the diff. Run your tests and your own checks.
6. Keep the changes only when you are satisfied. Mopper does not commit unless you ask it to.

## Asking for commits

Mopper leaves changes uncommitted by default. To have it commit, say so in the request, for example:

```
mopper commit each batch
```

Each batch is then committed separately, so any batch can be reverted on its own.

## Reading the report

Every pass ends with the same closing block:

- **Changed**: what was removed or reported, grouped by kind, with file paths.
- **Left alone**: what was kept on purpose, with the reason. Probably-dead code appears here.
- **Not checked**: anything mopper could not verify, such as a project with no tests.
- **Risk**: what to know before you rely on the pass.
- **Revert**: the command that undoes the pass.

Items under **Left alone** that look dead deserve a look. Mopper lists them because it could not be sure.

## Reverting a pass

Use the revert command in the report. It is based on the commit recorded at the start of the pass.

- If the pass made no commits: `git restore .`
- If the pass made commits: `git reset --hard <START_SHA>`, where `<START_SHA>` is the commit listed in the report.

Check the report's START_SHA before running a hard reset. Reverting does not recover work you lost in other ways.

## Limits

- Mopper depends on the project's tools. A project with no tests, no linter, or no type checker gets fewer removals and a weaker report.
- Mopper does not refactor. It will not merge modules, collapse abstractions, or rename things.
- Detectors make mistakes. Read the report before trusting any single removal.