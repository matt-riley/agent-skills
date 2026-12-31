# State Management

- [Backends](#backends)
- [Locking](#locking)
- [Securing state](#securing-state)
- [Migrating backends](#migrating-backends)
- [Moving resources in state](#moving-resources-in-state)
- [Provider removal](#provider-removal)
- [Splitting and sharing state](#splitting-and-sharing-state)
- [Recovery](#recovery)
- [Drift](#drift)
- [Import](#import)
- [LLM mistake checklist](#llm-mistake-checklist--state-management)

**Before any state-changing command:** make sure nothing else is running, back up with `terraform state pull > backup-$(date +%Y%m%d-%H%M%S).tfstate`, and know how you will restore it. The backup may contain secrets; do not commit it. Afterwards, `terraform plan` should show no unexpected changes.

## Backends

Never use local state for teams or production: it has no locking, versioning, or shared access. Use one key per environment and component, with versioning, encryption, and locking on.

| Backend | Locking |
|---------|---------|
| S3, Terraform 1.10+ | Native lock file: `use_lockfile = true` |
| S3, before 1.10 | DynamoDB table |
| Azure Storage | Native (blob lease) |
| GCS | Native |
| HCP Terraform / Terraform Cloud | Built in |
| Consul, Postgres | Native |
| Local | Not shared |

### S3

```hcl
terraform {
  backend "s3" {
    bucket       = "my-terraform-state"
    key          = "prod/vpc/terraform.tfstate"
    region       = "us-east-1"
    encrypt      = true
    kms_key_id   = "arn:aws:kms:us-east-1:123456789012:key/KEY-ID"
    use_lockfile = true   # Terraform 1.10+. Before 1.10: dynamodb_table = "terraform-state-lock"
  }
}
```

- `encrypt = true` alone is SSE-S3. State often holds secrets, so set a customer-managed `kms_key_id`.
- A DynamoDB lock table needs a string hash key named exactly `LockID`; use `PAY_PER_REQUEST` and `prevent_destroy`.
- **DynamoDB → lock file:** set both `dynamodb_table` and `use_lockfile = true`, which takes both locks. When every workflow runs 1.10+, remove `dynamodb_table`.

### Bootstrap the state bucket

Create it once, from a separate configuration: `aws_s3_bucket` with `prevent_destroy`, plus versioning, `aws:kms` encryption with a rotated customer-managed key and `bucket_key_enabled = true`, and all four public access blocks. Terraform cannot enable MFA Delete; the root account must:

```bash
aws s3api put-bucket-versioning --bucket my-terraform-state \
  --versioning-configuration Status=Enabled,MFADelete=Enabled \
  --mfa "arn-of-mfa-device mfa-code"
```

### Azure

```hcl
terraform {
  backend "azurerm" {
    resource_group_name  = "terraform-state-rg"
    storage_account_name = "tfstatestorage"
    container_name       = "tfstate"
    key                  = "prod.terraform.tfstate"
    use_azuread_auth     = true
  }
}
```

On the storage account: `min_tls_version = "TLS1_2"`, `allow_nested_items_to_be_public = false`, geo-redundant replication, `blob_properties { versioning_enabled = true }`, and a private container.

### GCS

```hcl
terraform {
  backend "gcs" {
    bucket = "my-terraform-state"
    prefix = "prod/vpc"
  }
}
```

For customer-managed keys, set `default_kms_key_name` on the **bucket**. The backend's `encryption_key` is for CSEK (a base64 32-byte AES-256 key), not a Cloud KMS resource name. Also set versioning, `uniform_bucket_level_access = true`, and `force_destroy = false`.

### HCP Terraform / Terraform Enterprise

```hcl
terraform {
  cloud {
    organization = "my-org"
    # hostname   = "terraform.company.com"   # Terraform Enterprise
    workspaces {
      name = "prod-infrastructure"           # or tags = ["prod", "networking"]
    }
  }
}
```

### Partial configuration

Backend blocks accept no variables, interpolation, or environment references. Pass what varies at init, and never hardcode credentials:

```bash
terraform init -backend-config="key=pr-${PR_NUMBER}/terraform.tfstate"
terraform init -backend-config=backend-prod.hcl
```

## Locking

`-lock-timeout` defaults to `0s`, so contention fails at once. Use `-lock-timeout=5m` to retry. In CI, serialize jobs per state ([ci-cd-workflows.md](ci-cd-workflows.md#locking-and-concurrency)); never force-unlock automatically.

### Stuck lock

```
Error: Error acquiring the state lock
Lock Info:
  ID:        a1b2c3d4-e5f6-7890-abcd-ef1234567890
  Operation: OperationTypeApply
  Who:       user@host
  Created:   2026-01-20 12:00:00 +0000 UTC
```

1. Read `Who`, `Operation`, and `Created`. If the operation may still be running, wait.
2. Prove that it is not running: check the CI job, `ssh user@host "ps aux | grep terraform"`, or ask the owner. An unlock during a live apply corrupts state.
3. Only when you are certain the lock is stale (crashed or killed process, lost network, terminated job): `terraform force-unlock LOCK_ID`. It prompts; `-force` skips the prompt.
4. Record why you unlocked, then run `terraform plan`. An interrupted apply may have created resources that are missing from state: [import](#import) them.

Never delete lock files or lock items by hand. To inspect a DynamoDB lock:

```bash
aws dynamodb get-item --table-name terraform-state-lock \
  --key '{"LockID":{"S":"my-terraform-state/prod/terraform.tfstate"}}'
```

## Securing state

State holds every resource attribute, including secrets, in plaintext. To keep secrets out, see [security-compliance.md](security-compliance.md#secrets).

**Access.** Give each environment its own role, limited to its prefix. CLI workspaces are not an isolation boundary.

| Statement | Actions | Resource |
|-----------|---------|----------|
| List | `s3:ListBucket` | `arn:aws:s3:::my-terraform-state` (the bucket, not `/*`) |
| Read/write | `s3:GetObject`, `s3:PutObject`, `s3:DeleteObject`; `s3:GetObjectVersion` for recovery | `arn:aws:s3:::my-terraform-state/prod/*` |
| KMS | `kms:DescribeKey`, `kms:Decrypt`, `kms:Encrypt`, `kms:GenerateDataKey` | the state key |
| DynamoDB locking only | `dynamodb:DescribeTable`, `GetItem`, `PutItem`, `DeleteItem` | the lock table |

IAM accepts a mismatched pairing (`ListBucket` on `/*`, object actions on the bucket) but it grants nothing. `s3:DeleteObject` is also needed to release native lock files. Auditors need only `s3:ListBucket`, `s3:GetObject`, and `kms:Decrypt`.

**TLS only.** Add to the bucket policy:

```json
{
  "Sid": "DenyInsecureTransport",
  "Effect": "Deny",
  "Principal": "*",
  "Action": "s3:*",
  "Resource": ["arn:aws:s3:::my-terraform-state", "arn:aws:s3:::my-terraform-state/*"],
  "Condition": { "Bool": { "aws:SecureTransport": "false" } }
}
```

**Audit.** Enable CloudTrail data events for `AWS::S3::Object` on the state bucket, and S3 access logging to another bucket. On Azure, `azurerm_storage_account.blob_properties` has no `logging` block: use `azurerm_monitor_diagnostic_setting` on the account's `blobServices`.

## Migrating backends

1. Create the new backend, stop other runs, and back up the state.
2. Change the `backend` or `cloud` block.
3. Run `terraform init -migrate-state` and answer yes to copying the state.
4. Check `terraform state list`, and that `terraform plan` shows no changes.
5. Only then remove local `terraform.tfstate*` files. Keep an old remote state for 30-90 days.

**To HCP Terraform:** run `terraform login` first. The workspace is created on first `init` if the organization allows it. Do not use `terraform workspace new`; CLI workspaces are a different concept.

**If `-migrate-state` fails,** check credentials for both backends, then move the state by hand:

```bash
terraform state pull > old-state.json    # while still on the old backend
# edit the backend block
terraform init -reconfigure              # does NOT copy state
terraform state push old-state.json
```

`-reconfigure` on its own starts with an empty state: the next apply would try to create everything again.

## Moving resources in state

| Task | Use |
|------|-----|
| Rename or move within one state, 1.1+ | [`moved` block](code-patterns.md#moved-blocks-terraform-11): reviewable and repeatable |
| Same, when a `moved` block will not work | `terraform state mv aws_instance.old module.app.aws_instance.new` |
| Move to a different state | `removed` in the source, `import` in the destination |
| Stop managing, keep the real resource | `removed` block with `destroy = false` (1.7+), or `terraform state rm <addr>` |

`state mv` and `state rm` act at once, without a plan. Change the code to match in the same step, or the next apply destroys or re-creates the resource.

**Between states:** back up both. Note the resource's import ID. In the source, delete the resource block and add `removed { ... destroy = false }` (or run `terraform state rm`), and check that the plan shows no destroy. In the destination, add the resource and an `import` block. Avoid leaving both states managing it.

## Provider Removal

Terraform needs the provider plugin to destroy its resources. Keep the provider until no resource in state uses it; otherwise plan fails.

| Goal | Use | Tradeoff |
|------|-----|----------|
| Remove provider and destroy the resources | Two phases (default) | Safe; requires `apply` |
| Remove provider, keep the resources | `removed` block (Terraform 1.7+, OpenTofu 1.7+) | Declarative; resources become unmanaged |
| Remove from state manually | `terraform state rm <addr>` | Orphans the real resource; only when abandoning it intentionally |

1. **Destroy, keep the provider.** Delete the resource blocks but keep `provider` and `required_providers`. Confirm the plan shows `destroy` for exactly those resources, apply, then check with `terraform state list`.
2. **Remove the provider.** Delete the `provider` block and `required_providers` entry. Run `terraform init` (no `-upgrade`), then `terraform plan`: expect no changes.

```hcl
removed {
  from = vault_policy.ops
  lifecycle {
    destroy = false
  }
}
```

The same applies to provider aliases and multi-provider modules.

## Splitting and sharing state

| Factor | Split | Keep together |
|--------|-------|---------------|
| Ownership | Several teams | One team |
| Lifecycle and cadence | Different (VPC vs apps) | Created and destroyed together |
| Coupling | Loose | Tight (instance + volume, mutually referencing SGs) |
| Risk | Production | Dev/test |
| Size (rough; depends on refresh time) | Over ~500 resources | Under ~100 |

For most teams, use environment then component, numbered by dependency order:

```
prod/01-networking/terraform.tfstate
prod/02-platform/terraform.tfstate
prod/03-data/terraform.tfstate
staging/01-networking/terraform.tfstate
```

**Sharing values between states**

- `terraform_remote_state`: only across real ownership boundaries; see the [rules](module-patterns.md#terraform_remote_state-only-at-ownership-boundaries). Readers need access to the whole state, secrets included.
- **SSM Parameter Store** (or similar): the producer writes `aws_ssm_parameter`, the consumer reads it. No state access, per-value IAM, readable by other tools; but it is one more resource and can go out of date.
- A cloud data source (`aws_vpc` by tag).

## Recovery

### Corrupt or damaged state

If the error is `state snapshot was created by Terraform v1.8.0, which is newer than current v1.6.0`, the state is fine: use that Terraform version or newer. Do not restore a backup.

Otherwise stop all runs and restore a version from the bucket:

```bash
terraform state pull > damaged.tfstate      # keep the current copy, if readable
aws s3api list-object-versions --bucket my-terraform-state --prefix prod/terraform.tfstate
aws s3api get-object --bucket my-terraform-state --key prod/terraform.tfstate \
  --version-id PREVIOUS_VERSION_ID restored.tfstate
terraform state push restored.tfstate       # DANGEROUS: overwrites the remote state
terraform plan
```

`state push` refuses a file with an older serial or a different lineage. That check protects you: before bypassing it with `-force`, confirm that this is the right file, the right backend, and that `damaged.tfstate` is saved. Anything created after the restored version is missing from it and must be [imported](#import).

### Lost state, no backup

Rebuild it with [import](#import) blocks for every managed resource. Until `terraform plan` shows no creates for things that already exist, do not apply.

**Preparation:** versioning on, encryption keys recoverable, backend config and IAM documented, and a restore actually tested.

## Drift

```bash
terraform plan -refresh-only     # show differences between state and reality (0.15.4+)
terraform apply -refresh-only    # accept reality into state; changes no infrastructure
terraform apply                  # or put infrastructure back to match the config
```

Find who changed it before choosing. After accepting drift, update the config too, or the next plan reverts it. After rotating a secret outside Terraform, `apply -refresh-only` records the new value; it does not rotate anything. For scheduled checks, see [drift detection](ci-cd-workflows.md#drift-detection--alert-do-not-auto-apply).

## Import

Prefer `import` blocks (1.5+): they are reviewed in a plan, unlike `terraform import <addr> <id>`.

```hcl
import {
  to = aws_instance.web
  id = "i-1234567890abcdef0"
}
```

1. Write the matching resource block, or generate it with `terraform plan -generate-config-out=generated.tf`. The file must not exist yet. Review it; generated config is verbose.
2. Run `terraform plan`. Adjust the config until it shows only the import, with no replace or destroy.
3. Apply, then plan again: no changes. The `import` blocks can then be deleted.

For many resources, generate the blocks from a cloud CLI query rather than looping over `terraform import`.

## LLM Mistake Checklist — State Management

- recommends local state for teams or production, or commits `*.tfstate` to git
- proposes one monolithic root state for "convenience", or mixes prod and non-prod in one key
- suggests deleting the lock file or `force-unlock` without checking why the lock exists
- edits `terraform.tfstate` by hand instead of using `state mv`/`rm`/`import`
- recommends workspace-only isolation in place of backend-level IAM separation
- writes DynamoDB locking on 1.10+ instead of `use_lockfile = true`
- uses `terraform_remote_state` inside one team's stack instead of module outputs
- omits the rollback note for destructive state operations
