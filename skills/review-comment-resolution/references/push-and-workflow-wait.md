# Push and workflow wait

1. **Validate before committing.** Run targeted tests, typecheck, lint or build for the touched surface. Do not rely on CI to explain local failures.
2. **Stage only the intended fixes.** Inspect the staged diff, exclude unrelated local changes and confirm it matches the comments you decided to fix.
3. **Commit** with a message that describes the batch, not every comment. Use the repository's configured signing flow.
4. **Push the correct branch.** Verify the current branch, the push target and that the new head is your commit. Avoid force-push unless the workflow explicitly requires it.
5. **Wait for checks on the new head SHA.** Use `gh pr checks --watch`, `gh run list --commit <sha>`, or poll every 10-30 seconds. Separate required from optional checks where the platform shows it. `success`, `failure`, `cancelled` and `skipped` are terminal only once all relevant runs have landed.
6. **Handle failures deliberately.** Read the failing job's logs before deciding what failed. Fix failures caused by your changes when in scope, and call out unrelated or pre-existing ones.

The task is complete only when the fixes are pushed and the checks have passed or been reported with a precise blocker.
