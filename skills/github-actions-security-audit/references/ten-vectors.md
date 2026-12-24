# The ten critical vectors

Each vector is a complete path from someone with no access to the repository to a compromise: code execution with a write token, stolen secrets, or a poisoned release. Each has happened in public incidents, and each can be closed with a same-day workflow change. The selection comes from StarSling's MIT-licensed `ci-secure` skill; the wording here is this catalog's own.

Record every vector as **pass**, **finding**, or **not checked**. A check that could not be run is never a pass.

| # | Vector | Look for | Smallest fix |
| --- | --- | --- | --- |
| 1 | Template injection in `run:` | Attacker-controlled text pasted into a shell by `${{ }}`: PR, issue, comment, or discussion titles and bodies, branch names (`github.head_ref`, `github.event.pull_request.head.ref`), commit messages, `workflow_dispatch` or reusable-workflow inputs, and `repository_dispatch` payloads | Move the value into an `env:` variable and read it as a quoted shell variable |
| 2 | Fork code executed with privileges (pwn request) | A privileged trigger (`pull_request_target`, `workflow_run`, `issue_comment`, review events) plus a checkout of the PR head (`github.event.pull_request.head.sha`, `refs/pull/N/head`, `refs/pull/N/merge`, or a manual `git fetch` / `gh pr checkout`) plus a later step that runs from that tree | Run fork code under `pull_request`, which gets a read-only token and no secrets; keep privileged follow-up in a separate workflow that never checks out the head |
| 3 | Fork-writable shared cache | A `pull_request_target` job that writes the cache through `actions/cache`, a setup action with `cache:`, `pnpm/action-setup`, or `gradle/actions/setup-gradle`, where a later trusted job restores the same key | Switch to `pull_request`, or make the cache read-only in that job (`lookup-only: true`, `actions/cache/restore`, or `cache: false`) |
| 4 | Impostor or unreachable action SHA | A `uses: owner/repo@<40-hex>` pin whose commit is not in the action repository, for example a dangling commit or one that exists only in a stranger's fork | Re-pin to the commit a release tag of the action points at, and verify the new pin the same way |
| 5 | Whole-context secrets dump | `toJSON(secrets)`, `toJSON(github)`, or `toJSON(env)` in `env:`, a log line, or a script, and JSON literals that pack several secrets into one value | Pass only the named secret each step needs |
| 6 | Attacker-controlled `$GITHUB_ENV` or `$GITHUB_PATH` write | A `run:` step appending attacker-controlled text to `$GITHUB_ENV` or `$GITHUB_PATH`, which a later, otherwise clean step then inherits | Pass the value through `env:`, validate it against an allowlist, and export it only if it matches |
| 7 | `pull-requests: write` on an untrusted trigger | A workflow that outsiders can start (`pull_request_target`, `issue_comment`, `workflow_run`, `issues`, review or discussion events, `repository_dispatch`) whose effective permissions include `pull-requests: write` or `write-all` | Remove the unused permission, or move commenting, labelling, and approval into a trusted workflow or a GitHub App |
| 8 | Credential files in caches or artifacts | A cache or upload `path:` that includes `~/.npmrc`, `~/.docker/config.json`, `~/.aws/`, `~/.kube/`, `~/.ssh/`, `.env`, `*.pem`, `*.key`, or similar | Keep credentials out of cached and uploaded paths; prefer short-lived credentials minted at run time |
| 9 | Unverified remote code execution | A script piped into a shell (`curl ... \| bash`, `wget ... \| sh`, `bash <(curl ...)`), a remote URL executed directly, another repository fetched at a branch, tag, `HEAD`, or short commit and then run, or a `gh` extension installed without an immutable pin | Download, verify a known SHA-256 digest, then run the local file; pin a fetched tree to a full 40-character commit; or vendor the code |
| 10 | Dependency install scripts in a job holding secrets | `npm ci`, `npm install`, `pnpm install`, `yarn install`, or bare `yarn` without lifecycle scripts disabled, in the same job as a `secrets.*` reference other than `GITHUB_TOKEN`, `secrets: inherit`, or a write permission | Disable lifecycle scripts in that job, or install in a job with no secrets and no write scope and pass the result on |

## Notes on individual vectors

### 1. Template injection

The `${{ }}` substitution happens before the shell parses the line, so quoting in the YAML does not help. Values GitHub generates with a fixed shape, such as numbers, 40-character SHAs, booleans, and account logins, cannot carry shell syntax. Titles, bodies, branch names, labels, and comments can. Inputs and `client_payload` fields are chosen by the caller even when they are named `sha` or `number`.

Also check the job's `if:` gate. A gate that reads an event object none of the workflow's triggers provides never restricted anything.

### 2. Pwn requests

All three parts must be in one job: a privileged trigger an outsider can start, a checkout of attacker-controlled code, and execution from that tree. `refs/pull/N/merge` still contains the fork's files. Since June 2026, `actions/checkout` refuses fork head checkouts on `pull_request_target` and `workflow_run` by default, but a pin to an older commit does not get that change, and a manual `git fetch` bypasses it.

### 4. Impostor SHAs

A repository and its forks share one object store, so a commit can be fetchable through the action's name without ever being part of the action's own history. With `gh` authenticated:

```bash
gh api repos/OWNER/REPO/commits/PINNED_SHA --jq .sha
```

A 404 means the commit is not known to that repository. A clean answer shows the commit is not dangling; it does not prove the commit is on the maintainer's branches, because the API also sees fork commits. Say that limitation in the report.

### 9. Unverified remote code

Check release and setup jobs closely. A branch or tag can move without any change in the audited repository, so anyone who can push to the other repository decides what the next run executes. A full 40-character commit is immutable. A numeric tag such as `20261111` is a date-style tag, not a commit.

Safer shapes:

```yaml
- run: |
    curl -fsSL -o install.sh "https://example.com/install.sh"
    echo "<known-sha256>  install.sh" | sha256sum -c -
    bash install.sh

- run: |
    git clone https://github.com/example/tools tools
    git -C tools checkout <full-40-character-commit>
    python3 tools/setup.py
```

For a `gh` script extension, pin with `--pin <full-40-character-commit>`. A binary extension's `--pin` takes a release tag, so use a tag from an immutable release, or download the asset and verify its digest.

### 10. Install scripts in a privileged job

Both halves are needed: a dependency-tree install that can run lifecycle scripts, and something worth stealing in the same job. A global install (`npm install -g`) or a named single package the author typed is a different question and is not this vector. Installs hidden inside a composite action are invisible in the workflow YAML, so read the action.

Whether scripts actually run depends on the package manager:

- npm runs dependency lifecycle scripts by default through npm 11. npm 12 turns them off by default and re-enables them per package through an approval list.
- pnpm 10 and later block dependency lifecycle scripts unless the package is allowlisted. pnpm 9 and earlier run them.
- Yarn Classic runs them. Yarn Berry follows its `enableScripts` setting.

Disabling scripts in the privileged job:

```yaml
- run: npm ci --ignore-scripts
- run: pnpm install --frozen-lockfile --ignore-scripts
- run: yarn install --frozen-lockfile --ignore-scripts
- run: yarn install --immutable
  env:
    YARN_ENABLE_SCRIPTS: "false"
```

Some dependencies build at install time, such as native modules. If the job then fails, re-enable scripts only for those packages, or move the install into a job with no secrets and no write permission. An update cooldown in Dependabot (`cooldown`) or Renovate (`minimumReleaseAge`) narrows the window but does not replace the fix.
