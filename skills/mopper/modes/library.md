# Mode: library

Opened for: `mopper library`, or `library` combined with another edit mode such as `library ruthless`.

## What it does

Treats every exported symbol as public. Nothing exported is removed, merged, or renamed, in any intensity. Internal dead code is handled by the combined edit mode: careful by default, ruthless with `library ruthless`.

## Steps

1. Shared workflow step 1 (baseline).
2. Shared workflow step 2 (find candidates). Mark every exported symbol as **Alive** before the decision ladder runs, so none of them can reach a delete.
3. Shared workflow step 3 (decide and verify) for internal candidates only.
4. Shared workflow step 4 (remove in batches) for internal candidates only.
5. Shared workflow step 5 (closing contract).

## Bucket handling

- Exported symbols: Alive, always. List the count under Left alone, and name any that look unused within the repo.
- Internal candidates: handled by the combined edit mode.

## Report additions

- Under Left alone, list exported symbols that have no in-repo caller. These are the candidates a maintainer might want to deprecate. Do not deprecate them in this pass.
- Under Risk, note that any change to exports is a public API change and must be reviewed separately.