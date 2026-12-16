# Mode: report

Opened for: `mopper report`. Overrides any edit mode in the same request.

## What it does

Makes no edits to the working tree, index, or branches. Runs baseline, candidate search, and verification, then reports findings instead of removing anything.

## Steps

1. Shared workflow step 1 (baseline). A dirty tree is fine in this mode.
2. Shared workflow step 2 (find candidates), with the full sweep list.
3. Shared workflow step 3 (decide and verify). Record every candidate and its bucket.
4. Skip step 4. Nothing is removed.
5. Shared workflow step 5 (closing contract), with the findings below.

## Findings list

Sort the full list by confidence first, then by how much it matters. For each item give:

- File and line
- Category from the sweep list
- Bucket: Dead, Probably dead, or Alive (Alive items are shown only as a count)
- The decision-ladder answer that applied
- The one reason it is or isn't safe to remove

## Closing contract in this mode

- **Changed**: "Nothing. Report mode." Always.
- **Left alone**: every Dead and Probably dead item goes here, in the findings order above.
- **Not checked**: as usual.
- **Risk**: as usual.
- **Revert**: "Not applicable. No edits were made."