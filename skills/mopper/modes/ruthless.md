# Mode: ruthless

Opened for: `mopper ruthless`, or `ruthless` in any combination.

## What it does

Runs the shared workflow with the full sweep list enabled, including stubs, commented-out blocks, debug prints, and unused config keys. Each of those kinds must pass its own criteria in SKILL.md under "Criteria by kind" before it is removed. Deletes **Dead** candidates. **Probably dead** candidates are reported in full and not deleted, because deleting ambiguous code is not safe to do without a person checking it first.

The engineering stance still applies. Weakly tested code, and code touching data, auth, or money, get conservative treatment even here: leave it in place, and name it under Left alone with the reason.

## Steps

1. Shared workflow step 1 (baseline). If the tree is dirty, stop and ask.
2. Shared workflow step 2 (find candidates), with the full sweep list.
3. Shared workflow step 3 (decide and verify).
4. Shared workflow step 4 (remove in batches), for **Dead** candidates only.
5. Shared workflow step 5 (closing contract).

## Bucket handling

- **Dead**: remove, in batches, following the shared workflow.
- **Probably dead**: do not remove. List each one under Left alone with the reason it is ambiguous, so the user can decide and run a follow-up pass on those items.
- **Alive**: drop.
- Weakly tested or data/auth/money code, in any bucket: leave in place, list under Left alone.

## Report additions

- Name the largest removals individually under Changed.
- Under Left alone, list the Probably dead items first, with the ambiguity for each.