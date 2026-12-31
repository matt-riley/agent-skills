# Security & Compliance

- [Scanning and policy](#scanning-and-policy)
- [Secrets](#secrets)
- [Network and encryption](#network-and-encryption)
- [Compliance checklists](#compliance-checklists)
- [LLM mistake checklist](#llm-mistake-checklist--security--compliance)

State bucket hardening, access policies, and audit logging are in [state-management.md](state-management.md#securing-state).

## Scanning and policy

```bash
trivy config .
checkov -d . --framework terraform      # --skip-check CKV_AWS_23 to suppress; -o json for a report

# Policy as code against the plan
terraform plan -out=tfplan
terraform show -json tfplan > tfplan.json
conftest test tfplan.json --policy policy/
```

- Trivy includes tfsec's rules; tfsec is in maintenance mode, so use Trivy for new work.
- `terraform-compliance` is archived; use Conftest/OPA.
- Plan JSON can contain secrets. Restrict access and retention.

Example Rego policy. Since AWS provider v4, S3 encryption is a separate resource, so checking `aws_s3_bucket` alone misses it:

```rego
# policy/s3_encryption.rego
package terraform.s3

valid_algorithms := {"aws:kms", "aws:kms:dsse", "AES256"}

encrypted_buckets[bucket] {
  sse := input.resource_changes[_]
  sse.type == "aws_s3_bucket_server_side_encryption_configuration"
  rule := sse.change.after.rule[_]
  algo := rule.apply_server_side_encryption_by_default[_].sse_algorithm
  valid_algorithms[algo]
  bucket := sse.change.after.bucket
}

deny[msg] {
  bucket := input.resource_changes[_]
  bucket.type == "aws_s3_bucket"
  bucket_name := bucket.change.after.bucket
  not encrypted_buckets[bucket_name]
  msg := sprintf("S3 bucket '%s' has no valid server-side encryption configuration", [bucket.address])
}
```

Conftest reads `package main` by default: pass `--namespace terraform.s3` or `--all-namespaces`, or this policy is silently skipped. In a plan that creates a bucket, `bucket = aws_s3_bucket.x.id` is still unknown, so a new bucket is flagged even when it is encrypted.

## Secrets

`sensitive = true` only masks display. These all still put the secret in state: a sensitive variable, `random_password.result`, and `data "aws_secretsmanager_secret_version"`, which stores `secret_string` on every refresh.

Keep a value out of state, in order of preference:

1. **Provider-managed:** `manage_master_user_password = true` (RDS).
2. **`ephemeral` resource (1.10+)** feeding a **write-only argument (1.11+)**.
3. Inject it outside Terraform, for example from CI directly to the consumer.

```hcl
resource "aws_db_instance" "this" {
  # Option 1 (recommended): RDS creates and stores the password in Secrets Manager
  manage_master_user_password   = true
  master_user_secret_kms_key_id = aws_kms_key.db.arn

  # Option 2 (Terraform 1.11+, AWS provider v5.88+): write-only
  # password_wo         = ephemeral.random_password.db.result
  # password_wo_version = 1    # increment to send a new value
}
```

`password_wo` fed by the Secrets Manager **data source** still leaks: the argument stays out of state, but the data source does not. Before 1.10, reading from a secret manager only avoids hardcoding; protect the state accordingly and rotate outside Terraform.

For a secret with a non-RDS consumer, create the `aws_secretsmanager_secret` container in Terraform and fill the value out of band or with a write-only argument.

### Remediate a secret already in state

1. Create the secret outside Terraform, or enable `manage_master_user_password`.
2. Replace the `random_password` or variable using an option above.
3. Apply, then inspect the attribute in `terraform state pull`. That prints secrets, so never do it in CI logs. `terraform show` masks sensitive values, so it is not proof.
4. **Rotate the secret.** Old state versions, backups, and plan artifacts still hold the previous value.

Do not commit `*.tfvars`, `.env`, or `secrets/`. `TF_VAR_*` variables keep values out of git, not out of state.

## Network and encryption

- Use a dedicated VPC with private subnets, never the default VPC.
- Never open ingress to `0.0.0.0/0` on all protocols; scope egress ports as well.
- Do not use `Action = "*"` or `Resource = "*"` in IAM policies.
- Configure encryption explicitly. `AES256` is SSE-S3: AWS-managed key, no per-request CloudTrail audit trail. For regulated workloads (HIPAA/PCI/FedRAMP), use `aws:kms` with a customer-managed, rotated key, and `bucket_key_enabled = true` to limit KMS request costs.
- Use one rule resource per security group rule (AWS provider v5+), not inline `ingress`/`egress` blocks. Mixing inline and separate rules makes them overwrite each other, and inline rules need `dynamic` blocks where separate ones take `for_each`. The older `aws_security_group_rule` still works.

```hcl
resource "aws_vpc_security_group_ingress_rule" "web_https" {
  security_group_id = aws_security_group.web.id
  description       = "HTTPS from internal VPC"
  cidr_ipv4         = "10.0.0.0/16"
  from_port         = 443
  to_port           = 443
  ip_protocol       = "tcp"
}
```

## Compliance checklists

**All frameworks:** encryption at rest and in transit, least-privilege IAM, logging on, security scanning in CI, retained evidence.

| Framework | Also needs |
|-----------|------------|
| SOC 2 | MFA for privileged access (enforced at org/IdP level, not per resource) |
| HIPAA | PHI access logs, dedicated VPC with private subnets, backup and retention policy, audit trail of infrastructure changes |
| PCI-DSS | Network segmentation (separate VPCs), no default passwords, strong algorithms, access monitoring |

## LLM Mistake Checklist — Security & Compliance

- assumes `sensitive = true` keeps a value out of state
- puts plaintext defaults in `variable` blocks or committed `.tfvars` "for demo convenience"
- echoes secrets through `provisioner` or `local-exec` output into CI logs
- emits outputs with connection strings or credentials, even marked `sensitive`
- names a compliance framework (SOC 2, PCI, HIPAA, GDPR, FedRAMP) without an enforceable gate: policy stage, approval model, evidence artifact
- confuses good practice with evidence; an encrypted bucket is not a retained audit artifact proving it
- omits retention and access control for plan JSON
- ignores data residency for GDPR/FedRAMP
