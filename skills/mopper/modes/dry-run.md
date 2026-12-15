# Mode: dry-run

Opened for: `mopper dry-run`. Combines with an edit mode: `dry-run ruthless` runs the ruthless pass in the temporary worktree.

## What it does

Runs the requested edit mode completely, including every batch and every test run, in a temporary git worktree. The worktree is a detached checkout, so no branch is created and nothing is committed to your repository. Records what would have changed and whether each batch passed. Then removes the worktree. Your working tree and branches are never changed.

## Steps

1. Shared workflow step 1 (baseline) on your real tree. Record START_SHA and the results. Save the output of `git status --porcelain` so it can be compared at cleanup.
2. Create a temporary directory outside the repository, for example under the session scratchpad. Create the worktree with `git worktree add --detach <that-directory> HEAD`. Do not use `git checkout` or create a branch in your repository.
3. Inside the worktree only, run the shared workflow steps 2 to 4 for the requested edit mode. Batches stay uncommitted, as in a real run. Record for each batch what it removed and whether build, tests, type check, and lint passed.
4. Clean up, even if steps 2 or 3 failed. Run `git worktree remove --force <that-directory>`, then `git worktree prune`. Then confirm with `git worktree list` that the worktree is gone, and with `git status --porcelain` that your tree matches the output saved in step 1.
5. If any cleanup check fails, stop and report the exact path and the exact command the user needs to run. Do not try to repair it silently.
6. Shared workflow step 5 (closing contract), describing what the real run would change.

Uncommitted changes in your working tree are not in the worktree, because it is a fresh checkout of HEAD. Say so under Not checked.

## Closing contract in this mode

- **Changed**: "Nothing in your repository. Dry run only." Then the list of what a real run would change, by batch, with pass or fail per batch.
- **Left alone**: as the edit mode would report.
- **Not checked**: as usual, plus uncommitted changes, which the dry run did not include.
- **Risk**: as usual, plus any batch that failed in the dry run.
- **Revert**: "Not applicable. The temporary worktree was removed, and your tree was compared before and after."