# Mode: careful (default)

Opened for: `mopper`, `/mopper`, or any request without another mode word.

## What it does

Runs the shared workflow with the full decision ladder. Deletes only candidates in the **Dead** bucket. Everything in **Probably dead** or **Alive** stays in place.

## Steps

1. Shared workflow step 1 (baseline). If the tree is dirty, stop and ask.
2. Shared workflow step 2 (find candidates).
3. Shared workflow step 3 (decide and verify). Only **Dead** moves on.
4. Shared workflow step 4 (remove in batches).
5. Shared workflow step 5 (closing contract).

## Bucket handling

- **Dead**: remove, subject to intensity.
- **Probably dead**: list under Left alone with the reason it is ambiguous. Do not delete.
- **Alive**: drop from the list.

## Report additions

Under Left alone, list the Probably dead items with the ambiguity for each, so the user can decide.