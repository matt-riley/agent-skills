# CI/CD Workflows

Pipeline shape for Terraform/OpenTofu: validate → test → plan → policy/security → approval → apply the reviewed plan. For OpenTofu, swap `terraform` for `tofu`.

- [GitHub Actions](#github-actions)
- [GitLab CI](#gitlab-ci)
- [Locking and concurrency](#locking-and-concurrency)
- [OIDC trust](#oidc-trust-policy-correctness)
- [Drift detection](#drift-detection--alert-do-not-auto-apply)
- [Atlantis](#atlantis)
- [Test cost and cleanup](#test-cost-and-cleanup)
- [Troubleshooting](#troubleshooting)
- [LLM mistake checklist](#llm-mistake-checklist--cicd)

## GitHub Actions

The apply job must consume the plan artifact that was reviewed; it never re-plans.

```yaml
name: Terraform
on:
  push:
    branches: [main]
  pull_request:

jobs:
  validate:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - uses: hashicorp/setup-terraform@v3
      - run: terraform fmt -check -recursive
      - run: terraform init
      - run: terraform validate
      - uses: terraform-linters/setup-tflint@v4
      - run: tflint --init && tflint
      - run: terraform test                    # 1.6+

  plan:
    needs: validate
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - uses: hashicorp/setup-terraform@v3
      - run: terraform init
      - run: terraform plan -out=tfplan
      - uses: actions/upload-artifact@v4       # may hold secrets: restrict access and retention
        with:
          name: tfplan
          path: tfplan

  apply:
    needs: plan
    if: github.ref == 'refs/heads/main' && github.event_name == 'push'
    runs-on: ubuntu-latest
    environment: production                    # required reviewers: Settings -> Environments
    steps:
      - uses: actions/checkout@v4
      - uses: hashicorp/setup-terraform@v3
      - uses: actions/download-artifact@v4
        with:
          name: tfplan
      - run: terraform init
      - run: terraform apply -lock-timeout=10m tfplan
```

- Pin third-party actions to a full commit SHA, and pin the Terraform version in `setup-terraform`.
- Several environments: one workflow per environment, or a reusable `workflow_call` workflow with an `environment` input.
- **Security stage:** run `trivy config .` and `checkov -d . --framework terraform`; see [security-compliance.md](security-compliance.md#scanning-and-policy).
- **Cost estimate (Infracost):** after plan, use `infracost/actions/setup@v2`, then `infracost breakdown --path . --format json --out-file /tmp/infracost.json`, then `infracost/actions/comment@v1` with `behavior: update`.
- **Plugin cache:** set `TF_PLUGIN_CACHE_DIR` so `init` writes to the cached path, and `mkdir -p` it before `init`: Terraform does not create it.

  ```yaml
  env:
    TF_PLUGIN_CACHE_DIR: ${{ runner.temp }}/terraform-plugin-cache
  steps:
    - run: mkdir -p "$TF_PLUGIN_CACHE_DIR"
    - uses: actions/cache@v4
      with:
        path: ${{ runner.temp }}/terraform-plugin-cache
        key: ${{ runner.os }}-terraform-${{ hashFiles('**/.terraform.lock.hcl') }}
  ```

## GitLab CI

Same stages. The parts that matter:

```yaml
plan:
  stage: plan
  script:
    - terraform init
    - terraform plan -out=tfplan
  artifacts:
    paths: [tfplan]
    expire_in: 1 week

apply:
  stage: apply
  script:
    - terraform init
    - terraform apply tfplan
  dependencies: [plan]
  resource_group: terraform-prod     # one job at a time
  environment:
    name: production
  rules:
    - if: '$CI_COMMIT_BRANCH == "main"'
      when: manual
```

Pin the `hashicorp/terraform` image tag; `latest` causes local/CI drift.

## Locking and concurrency

Serialize jobs that share a state instead of force-unlocking in automation:

```yaml
concurrency:
  group: terraform-${{ matrix.environment }}   # one group per state
  cancel-in-progress: false                    # queue; cancelling an apply leaves a stale lock
```

Use `-lock-timeout=10m` for the remaining contention. For PR environments, give each its own state key with `-backend-config` (see [partial configuration](state-management.md#partial-configuration)).

## OIDC Trust Policy Correctness

Use OIDC, not long-lived cloud keys.

| Platform | Expected `aud` | Where to pin `sub` |
|----------|----------------|---------------------|
| GitHub Actions → AWS | `sts.amazonaws.com` | `repo:<org>/<repo>:ref:refs/heads/<branch>` |
| GitHub Actions → Azure AD | `api://AzureADTokenExchange` | `repo:<org>/<repo>:environment:<env>` |
| GitHub Actions → GCP | value passed via `audience` parameter | repo + ref or environment |
| GitLab CI → AWS | matches `$CI_SERVER_URL` | project path + ref |

- Pin `aud` to the exact value and `sub` to one repo plus branch or environment.
- `sub` wildcards such as `repo:*:*` or `repo:<org>/*:ref:*` let any repo assume the role.
- A wrong `aud` gives an opaque token rejection. Fix `aud`; do not relax `sub`.

```json
"Condition": {
  "StringEquals": {
    "token.actions.githubusercontent.com:aud": "sts.amazonaws.com"
  },
  "StringLike": {
    "token.actions.githubusercontent.com:sub": "repo:my-org/my-repo:ref:refs/heads/main"
  }
}
```

## Drift Detection — Alert, Do Not Auto-Apply

A scheduled `terraform apply -auto-approve` silently reverts out-of-band changes. Schedule a plan and alert instead. `plan -detailed-exitcode` returns `0` = no changes, `1` = plan failed, `2` = drift.

```yaml
on:
  schedule:
    - cron: '0 */6 * * *'
jobs:
  detect:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - uses: hashicorp/setup-terraform@v3
      - run: terraform init
      - id: plan
        run: terraform plan -detailed-exitcode -out=plan.bin
        continue-on-error: true
      - if: steps.plan.outcome == 'failure' && steps.plan.outputs.exitcode == '2'
        run: echo "Drift detected. Requires human review before apply."   # Slack, PagerDuty, issue
```

Also alert on exit code `1`, or a broken plan looks like "no drift". For handling drift, see [state-management.md](state-management.md#drift).

## Atlantis

[Atlantis](https://www.runatlantis.io/) plans and applies from pull request comments and locks the project between them.

```yaml
# atlantis.yaml
version: 3
projects:
  - name: production
    dir: environments/prod
    workspace: default
    terraform_version: 1.12.0
    workflow: custom
workflows:
  custom:
    plan:
      steps:
        - init
        - plan:
            extra_args: ["-lock=false"]
    apply:
      steps:
        - apply
```

## Test cost and cleanup

- PRs: mocked `terraform test`. Real-cloud integration tests: main branch or schedule only (`if: github.ref == 'refs/heads/main'`).
- Run integration tests in a separate account, with small instance types. Share VPCs and security groups between tests, never instances or databases.
- Tag every test resource with `Environment=test`, `CreatedAt` (RFC 3339, UTC), and the CI run ID, and schedule a cleanup job for what `destroy` missed.
- The AWS `resourcegroupstaggingapi` filters on tag equality only. Fetch by `Environment=test`, then compare `CreatedAt` with the cutoff client-side (`jq 'fromdateiso8601'`) before deleting anything.

## Troubleshooting

**Tests pass locally but fail in CI.** Compare `terraform version`, commit `.terraform.lock.hcl`, and pin versions ([version management](code-patterns.md#version-management)). Then compare environment variables and cloud permissions.

**Parallel tests conflict** (`ResourceAlreadyExistsException`). Make names unique: `fmt.Sprintf("test-bucket-%s-%s", os.Getenv("GITHUB_RUN_ID"), random.UniqueId())`.

## LLM Mistake Checklist — CI/CD

- no lockfile strategy (`.terraform.lock.hcl` uncommitted or unreviewed)
- re-runs `terraform plan` in the apply job instead of consuming the reviewed artifact
- omits environment protection or approval on production apply
- leaves provider or runtime versions unpinned
- skips the policy/security stage while claiming compliance
- uses static cloud credentials instead of OIDC, or wildcard `sub` claims
- implements drift detection as a scheduled apply
- leaves plan artifacts and `terraform show -json` output, which may hold secrets, widely readable
- merges provider/runtime upgrades with functional changes in one PR
