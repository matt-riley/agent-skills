# Edge cases

## Places a workflow-only read misses

- **Composite and reusable actions.** A cache write, install or remote fetch inside `uses:` does not appear in the calling workflow. If a called workflow cannot be read, mark the affected vectors as not checked.
- **Split environment writes.** When a `run:` step assigns attacker-controlled text to a shell variable, read the rest of that step for a later append to `$GITHUB_ENV` or `$GITHUB_PATH`.
- **Workflow-level `env:`.** GitHub merges a workflow-level `env:` block into every job, so a secret declared there is in scope for every install in the workflow.
- **Job-level `permissions:`.** A job-level block replaces the workflow-level block. Judge each job by its effective permissions.

## Platform changes

GitHub changed some defaults in 2026. None of them closes a vector everywhere, so report the finding and name the caveat rather than dropping it.

- **Fork checkouts.** Since June 2026, `actions/checkout` refuses fork head and merge checkouts on `pull_request_target` and `workflow_run` by default. Older pinned versions, the `allow-unsafe-pr-checkout` opt-out, other untrusted triggers, and manual fetches are not covered.
- **Cache tokens.** Since June 2026, GitHub issues read-only cache tokens for untrusted triggers on github.com. GitHub Enterprise Server and third-party cache backends may still allow the write.
- **Who can start workflows.** Settings that limit who can start workflows exist but are off by default. "Allow GitHub Actions to create and approve pull requests" should be off; it is a repository or organisation setting, so check it outside the YAML when vector 7 applies.
- **npm lifecycle scripts.** npm 12 no longer runs dependency lifecycle scripts by default. Older npm, an approval entry, pnpm before 10, and Yarn Classic still can.

## Judgement calls

- **Action lockfiles.** If the repository uses a workflow lockfile, the commit may be recorded there rather than in `uses:`. Check the locked commit instead, and say so.
- **Label or comment only.** A workflow on an untrusted trigger with `pull-requests: write` that only adds a label or posts a comment is lower risk than one that checks out PR code or calls the review or merge API. Still report it, and say which case it is.
- **Read-only secrets.** A job holding only a narrow secret is the same shape as one holding a publish token, with a smaller prize. Report it, and rank publish and release jobs first.
- **Fixes change behaviour.** Moving to `pull_request` drops secrets from fork runs, so steps that need them must move to a separate workflow. Disabling install scripts can break native builds. Pinning a remote fetch freezes its version. Mention these when proposing a fix.
