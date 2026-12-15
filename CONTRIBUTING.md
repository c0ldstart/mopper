# Contributing

Thanks for helping improve mopper. Mopper deletes code, so changes to its rules need more care than most.

Before you start, read [ARCHITECTURE](docs/ARCHITECTURE.md) and [DISCLAIMER](docs/DISCLAIMER.md).

## Ground rules

- **Edit the source, not the output.** Change files in `skills/mopper/`, `scripts/`, `README.md`, `docs/`, and the plugin manifest. Never edit `dist/` or `plugins/mopper/skills/mopper/` by hand. Regenerate them instead.
- **Keep the rules safe.** Any change that makes mopper delete more needs a clear reason, criteria for when it applies, and a note in the report. Changes that make it delete less are welcome.
- **Keep the closing contract the same.** The five fields (Changed, Left alone, Not checked, Risk, Revert) appear in every mode, in the same order. Reports depend on that.
- **Keep unused and unwanted separate.** A new removal kind needs its own criteria in `SKILL.md` under "Criteria by kind" before it appears in any sweep list.
- **Mopper removes; it does not refactor.** Pull requests that merge modules, collapse abstractions, rename things, or restyle code will be declined.

## Making a change

1. Open an issue first for any change to deletion rules or safety checks.
2. Create a branch from `master`.
3. Edit the source files.
4. Regenerate the derived files:

   ```
   python3 scripts/build_adapters.py
   ```

5. Review the result with `git status` and `git diff`. Only the files you meant to change, plus the regenerated files, should appear.
6. Test the change in a throwaway repository. Run `mopper report` and `mopper dry-run` on a repository with known dead code, and check that the report matches what you expect.
7. Open a pull request.

## Testing expectations

Mopper is a skill, not a library, so most of its behavior is checked by running it against sample repositories. For a rule change, include:

- a sample repository that exercises the rule, with the expected result written down,
- the report mopper produced for it, before and after your change,
- a case where the rule should not fire, to show the safe side of the change.

Changes to the build script should be run on a clean checkout and the output compared with the committed files.

## Commit messages

Use a short imperative subject, and explain the reason in the body. For example:

```
Keep stubs that have callers

A stub with callers is unfinished work. Deleting it would break those callers,
so it is now reported instead of removed.
```

Commits that regenerate `dist/` should say so in the subject, for example `Regenerate adapters after stub rule change`.

## Pull request checklist

- [ ] The change is in the source, and the generated files were regenerated.
- [ ] No hand edits to `dist/` or `plugins/mopper/skills/mopper/`.
- [ ] The closing contract is unchanged in every mode.
- [ ] Any new deletion rule has criteria and a "keep" case.
- [ ] README or docs are updated if behavior changed.
- [ ] You tested on a sample repository and describe the result in the pull request.

## License

Mopper is released under the MIT License. By contributing, you agree that your contribution is licensed under the same terms. See [LICENSE](LICENSE.md).