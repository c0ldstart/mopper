# Disclaimer

**Mopper is experimental agentic skill in a testing stage. It deletes code. Read this before you run it.**

## What mopper can do wrong

Mopper removes code from your repository. Even with its checks, it can:

- delete code that is still needed but that its search did not find, such as code called through reflection, a string, a plugin system, a config file, or a framework convention,
- remove a dependency that a build step, script, or plugin still loads,
- remove a stub that something depends on,
- change behavior in a way that tests do not catch, especially when a project has weak or no tests,
- delete something you did not intend to delete, including after you asked for a narrower pass,
- misjudge which candidates are dead, probably dead, or alive.

Its checks are heuristics. They can be wrong.

## Your responsibility

By running mopper, you accept responsibility for reviewing what it does to your code. In particular:

- Read the report before you merge, publish, or deploy anything.
- Review every diff, including changes you did not expect.
- Keep your own backups, and commit or stash your work before a pass.
- Run your own tests, builds, and manual checks on the result.
- Do not run it on production repositories, shared branches, or code you cannot restore, without a review first.

## What the safety features do and do not do

Mopper has safety features: it refuses to run on a dirty working tree, it checks each batch and reverts batches that fail, it never commits without permission, its dry-run mode works in a temporary worktree, and every report lists a revert command.

These features reduce risk. They do not remove it. A revert command only undoes changes that mopper made as you expect. It will not restore work you lost in other ways, and it will not fix a problem that tests do not detect.

## Recommended first steps

1. Run `mopper report` first to see what it would consider.
2. Run `mopper dry-run` to see what a real pass would change, without touching your tree.
3. Commit or stash your work, then run `mopper` on a branch you can throw away.
4. Review the report and the diff, run your tests, and only then keep the changes.

## No warranty and no liability

Mopper is provided under the MIT License, "AS IS", without warranty of any kind. See [LICENSE](../LICENSE).

The authors and contributors are **not responsible** for any code, data, files, configuration, work, or other losses caused by mopper, whether the deletion was intended or not. This includes deletions that were not intended, deletions that were not reported, and damage caused by running mopper on code that was not reviewed.

Use mopper at your own risk.

This document is not legal advice. If you rely on it for a commercial product or a team, have a lawyer review the terms that apply to you.