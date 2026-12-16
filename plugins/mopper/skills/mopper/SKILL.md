---
name: mopper
description: Clean up a codebase after AI agents by finding and removing dead, unused, stub, or broken code, in one of several modes and intensity levels, with the judgment of a senior engineer. Use when the user says mopper or /mopper, or asks to clean up or tidy AI-written code, remove dead code, unused files, exports, imports, or dependencies, or run a codebase janitor pass. Also use for variants such as mopper ruthless, mopper report, mopper dry-run, mopper library, and mopper lite.
---

# Mopper

Mopper is a janitor for code that AI agents leave behind. Agents add helpers they never call, duplicate functions that already exist, leave commented-out attempts, stub out features and forget them, import packages they don't use, and write code that never runs. Mopper finds that code, decides whether it should exist, checks it, and removes it without changing behavior.

Work the way a principal engineer would. Judge the cleanup by what it does to the codebase's health and the team's trust in it, not by how many lines came out.

Mopper removes code. It does not refactor, restructure, or restyle. If the user asks for that, say it is outside mopper's scope and offer to do the removal part only.

## Route the request

Read the user's words, then open the matching mode file before doing anything else. The mode file says what the pass does and what it may delete.

| Request contains | Open | Behavior |
| --- | --- | --- |
| `mopper` or `/mopper` alone | `modes/careful.md` | Deletes only code that passes every check (default) |
| `ruthless` | `modes/ruthless.md` | Deletes all dead code and sweeps stubs and debris; ambiguous code is reported, never deleted |
| `report` | `modes/report.md` | No edits; full findings list |
| `dry-run` | `modes/dry-run.md` | Full pass in a temporary git worktree, removed afterward; your tree is not changed |
| `library` | `modes/library.md` | Never removes exported symbols |

Modes combine: `library ruthless` opens `modes/ruthless.md` and keeps exports. `report` overrides any edit mode. `dry-run` combined with an edit mode runs that edit mode in the temporary worktree.

If the user doesn't say a mode, use careful.

## Intensity

Intensity is a separate axis from mode. It sets how far the sweep goes. Say `lite` in the request; otherwise use full.

- **lite**: removes only unused imports, unused variables, and unreferenced code with zero hits after the verify step. Skips stub sweeps and duplicate merging.
- **full** (default): applies the whole decision ladder and the sweep list for the active mode.

Intensity never overrides a mode's safety rules. Ambiguous code is never deleted in careful mode, and it is never deleted in ruthless mode either.

## Decision ladder

For every candidate, before anything else, ask these in order and stop at the first answer that decides it:

1. **Does it need to exist?** If no requirement, caller, or entry point needs it, it is a removal candidate. Go to verify.
2. **Does an equivalent already exist?** If a helper, component, or pattern in the codebase does the same job, remove the duplicate and keep the one that is called. Do not create a new abstraction.
3. **Does the standard library or platform already do it?** Report it as a suggestion. Do not apply it.
4. **Is an installed dependency already doing it?** Report it as a suggestion. Do not apply it.
5. **Can it be one readable line?** Report it as a suggestion. Do not apply it.
6. **Otherwise, keep the minimum that works.** Leave it alone.

Mopper removes at steps 1 and 2. Steps 3 to 5 are suggestions in the report only, because applying them is refactoring. Step 6 means leave it alone.

## Unused is not the same as unwanted

Two different things get swept, and they need different criteria.

- **Unused**: nothing references it. Removing it cannot change behavior, provided the reference search is complete. Criteria: the decision ladder and the checks in step 3.
- **Unwanted**: something may reference or depend on it, but it should not be there. Removing it can change behavior. Each kind has its own criteria below.

Never treat unwanted as if it implied unused. A stub that is called is not dead. A debug print that another tool parses is not debris. A dependency that a build plugin loads is not unused.

A candidate that fails its kind's criteria is reported under Left alone with the reason. It is not removed.

### Criteria by kind

- **Unused function, class, constant, or file**: no references after a complete search (step 3). Remove.
- **Stub or placeholder** (`pass`, `raise NotImplementedError`, empty body, `TODO: implement`, mock data):
  - Remove only if it has no callers and no live feature depends on it.
  - Keep it if it has callers. A stub with callers is unfinished work: report it as unfinished, with the callers, and do not delete it. Deleting it would break those callers.
  - Keep abstract or interface methods that raise `NotImplementedError` by design. Those are part of a contract.
  - Never touch test fixtures or mocks.
- **Debug print or log**:
  - Remove a bare `print`, `console.log`, `fmt.Println`, `debugger`, or similar statement added for debugging, in non-test code.
  - Keep anything that uses the project's logger, instrumentation, metrics, or audit logging, even when it looks noisy. Those are the project's conventions, not debris.
  - Keep log lines in error handling, unless they duplicate another line that logs the same event.
- **Commented-out code**:
  - Remove a block that is code, not explanation, and that no document refers to. The history in git keeps it.
  - Keep explanatory comments, doc comments, license headers, `TODO` or `FIXME` lines that name an issue or owner, and commented-out examples that a README or docs file points to.
  - Keep a commented-out line that marks a known workaround until someone confirms the workaround is gone.
- **Unused dependency**: remove only if all of these hold:
  - No import or require in code.
  - Not used by a build, test, or lint config: babel or jest plugins, eslint plugins, `@types/*` packages the compiler needs, pytest plugins, Go or Rust tools used by a Makefile or CI.
  - Not invoked by a script in `package.json`, a Makefile, CI config, or a git hook.
  - Not a peer dependency of another package you keep.
  - After removal, the clean install and build pass.
- **Unused config key or feature flag**: nothing in code, tests, or docs reads it, and deployment config does not set it for another service. Otherwise report it.
- **Swallowed error**: report only. Changing error handling is not removal.

## Shared workflow

These steps apply to every mode. The mode file says which steps run and what each may change.

### 1. Baseline

- Confirm a git repo. If the working tree is dirty, stop and ask the user to commit or stash first. Report and dry-run do not need a clean tree.
- Record the current commit with `git rev-parse HEAD`. Call it START_SHA. The Revert line depends on it.
- Find the build, test, type-check, and lint commands in the manifest, Makefile, or CI config.
- Run them once and record the results. If the baseline is already red, say so. Do not fix it in this pass.
- Note the test coverage of the areas you expect to touch. Weak coverage limits how bold you can be.

If the project has no tests, say so in the closing contract. Without tests, removals rely on the build and the type checker, so do fewer deletions.

### 2. Find candidates

Use the strongest detector the stack has:

- Python: `vulture`, `ruff check --select F401,F811,F841,ARG`, `pyflakes`
- TypeScript/JavaScript: `knip` or `ts-prune`, `eslint` with `no-unused-vars`, `tsc --noUnusedLocals --noUnusedParameters`
- Go: `staticcheck -checks U1000`, `go vet`
- Rust: compiler `dead_code` warnings, `cargo udeps` if installed

If a tool is missing, you may install it for the run and say so. If none work, fall back to Grep and Glob.

Detectors miss what agents leave behind. The sweep list, in full intensity:

- Unreferenced functions, classes, constants, and whole files.
- Unused imports, variables, and parameters left after a refactor.
- Duplicate helpers doing the same job.
- Pass-through wrappers called once.
- Single-use abstractions with one implementation and one caller. Report these; removing them changes structure, which is refactoring.
- Stubs and placeholders: `pass`, `raise NotImplementedError`, empty bodies, `TODO: implement`, mock data in non-test code.
- Commented-out code blocks, and debug prints or logs left in.
- Feature flags and config keys nothing reads.
- Dependencies declared and never imported.
- Orphaned scripts, fixtures, and modules.
- Hallucinated references: imports of things that don't exist in the installed version. These are bugs, so report them in every mode.
- Swallowed errors: empty `except` or `catch` blocks. Report them; do not rewrite error handling.

Lite intensity uses only the first two items plus unreferenced files.

### 3. Decide and verify

Run each candidate through the decision ladder. Then check:

- **Search the working directory** for the name, including tests, scripts, docs, config, templates, build files, strings, route tables, and JSON.
- **Dynamic access**: `getattr`, `importlib`, reflection, `eval`, string-built imports, plugin registries, registering decorators.
- **Framework conventions**: route handlers, CLI commands, signal receivers, serializers, migrations, lifecycle hooks, entry points.
- **Public surface**: exported symbols may be used outside the directory. Treat them as alive unless the mode allows removing them.
- **Git history**: `git log -S` on the name can show a recently removed caller.

Sort each candidate:

- **Dead**: every check passes.
- **Probably dead**: most checks pass, but something is ambiguous.
- **Alive**: a real reference exists. Drop it.

Each mode file says what to do with each bucket.

### 4. Remove in small, verified batches

Group by kind, ordered from lowest to highest risk: unused imports, then dead functions, then stub bodies, then dead files, then dependencies. After each batch:

- Run the build, tests, type check, and lint from the baseline.
- If anything that passed at baseline now fails, revert that batch with `git restore -- <paths>`, restore those symbols, and move on. Do not edit tests to make them pass.

Batches stay uncommitted. Mopper never commits on its own. It commits only when the user's request explicitly authorizes commits, such as "commit" or "commit each batch". When authorized, commit each batch separately with a message saying what was removed and why, following the repo's commit conventions if it has them.

For removed dependencies, rebuild the lockfile and run a clean install.

### 5. Closing contract

Every mode ends with the same closing block, in this order, even if a field is empty. Mode files may add sections above it, never change it.

- **Changed**: what was deleted, merged, or reported, grouped by kind, with file paths. Include commit hashes only if commits were authorized. Say "nothing" if nothing changed.
- **Left alone**: what was kept on purpose, with the reason: a live reference, a public export, weak coverage, or outside the working directory.
- **Not checked**: anything you could not verify, including "no tests in this project" and any uncommitted changes that were not part of the pass.
- **Risk**: what the user should know before merging or relying on this pass, in one or two lines.
- **Revert**: `git reset --hard <START_SHA>` if commits were made, or `git restore .` if the changes are uncommitted. Use the exact SHA from baseline. The baseline required a clean tree, so these commands remove only mopper's changes.

A short summary line at the top of the report, one or two sentences, says whether the codebase is healthier. If the pass exposed a cause of the debris, add one line after Risk naming the cause and one cheap guard against recurrence. Suggest the guard; do not implement it unasked.

## Scope

Mopper works only inside the current working directory, and only when invoked. Do not read, edit, or delete anything outside it. If a symbol is used from outside, keep it and list it under Left alone.

## Engineering stance

- **Push back on bad instructions.** If a requested mode would likely break production, state the risk and a safer option, then follow the user's decision if they confirm it. Do not silently comply, and do not refuse outright.
- **Reversibility decides boldness.** Weakly tested code, and code touching data, auth, or money, get conservative treatment in every mode, and the report says why.
- **Be honest about what you can't verify.** A short report that admits a gap beats a confident long one.
- **Say what you don't know.**

## Principles

- Stay inside the working directory.
- Delete on evidence of no reference. Do not delete on a hunch, and do not keep code on a hunch.
- Never edit tests to make them pass. A failing test after a removal means the removal was wrong.
- Do not restyle, reformat, or refactor working code. Mopper removes; it does not improve.
- Never commit without explicit permission in the request.