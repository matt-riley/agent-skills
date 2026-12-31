# Testing Frameworks

- [Choosing an approach](#choosing-an-approach)
- [Native tests](#native-terraform-tests)
- [Terratest](#terratest)
- [LLM mistake checklist](#llm-mistake-checklist--testing)

## Choosing an approach

| Need | Use |
|------|-----|
| Every commit | `terraform fmt -check -recursive`, `terraform validate`, `tflint --init && tflint` |
| Security | `trivy config .`, `checkov -d .` |
| Module logic, 1.6+ (Terraform or OpenTofu) | Native tests; add mock providers on 1.7+ |
| Real-cloud integration, multi-step or multi-provider | Terratest (needs Go) |
| Before 1.6 | Terratest, or plan review until you can upgrade |

Moving from Terratest to native tests: migrate simple unit and validation tests first and run both suites (`tests/unit/*.tftest.hcl`, `tests/integration/*_test.go`) until each Terratest case is replaced.

`terraform plan` does not catch IAM, network, or other runtime failures.

**Pre-commit** hooks come from `https://github.com/antonbabenko/pre-commit-terraform`: `terraform_fmt`, `terraform_validate`, `terraform_tflint`, `terraform_docs`, pinned to a `rev`.

**By module type:** resource modules → input validation and attribute assertions; infrastructure modules → composition and cross-module wiring; compositions → smoke plan with production-like values and remote-state connectivity.

## Native Terraform Tests

`terraform test` finds `*.tftest.hcl` in the module root and in `tests/`. Use `-filter=<path>` for one file, `-test-directory=tests/unit/` for another directory, and `-verbose` for detail.

### Check the schema first

Before writing assertions, check the resource schema (Terraform MCP `search_providers` then `get_provider_details`, or the provider docs):

- **set**: unordered, cannot be indexed with `[0]`
- **list**: ordered, indexable
- **computed**: known only after apply

| AWS resource | Block | Indexing |
|--------------|-------|----------|
| `aws_s3_bucket_server_side_encryption_configuration` | `rule` is a **set** | no `[0]` |
| `aws_s3_bucket_lifecycle_configuration` | `transition` is a **set** | no `[0]` |
| `aws_s3_bucket_lifecycle_configuration` | `noncurrent_version_expiration` is a list (MaxItems=1) | `[0]` works |

### `command = plan` or `command = apply`

| Asserting on | Mode | Why |
|------|------|-----|
| Input-derived attribute, variable default, validation | `plan` | known without creating anything |
| Computed attribute (ARN, generated name, cloud ID) | `apply` | known only after the provider round trip |
| Set-type nested block | `apply` | materializes the set so `for` expressions resolve |
| Real or mocked provider responses | `apply` | runs the create path |

A computed value in `plan` mode fails with `Condition expression could not be evaluated at this time`. Switch the `run` to `apply`, or assert something known at plan.

### Example

```hcl
# tests/unit/s3_bucket.tftest.hcl
mock_provider "aws" {}   # 1.7+; free and offline

run "name_matches_input" {
  command = plan
  variables { bucket = "my-test-bucket" }
  assert {
    condition     = aws_s3_bucket.this.bucket == "my-test-bucket"
    error_message = "Bucket name should match input"
  }
}

run "default_encryption" {
  command = apply   # `rule` is a set: iterate, or use one(...) for a singleton
  variables { bucket = "encrypted-bucket" }
  assert {
    condition = alltrue([
      for rule in aws_s3_bucket_server_side_encryption_configuration.this.rule :
      alltrue([
        for config in rule.apply_server_side_encryption_by_default :
        config.sse_algorithm == "AES256"
      ])
    ])
    error_message = "Default encryption should be AES256"
  }
}

run "rejects_bad_input" {
  command = plan
  variables { bucket = "INVALID_NAME" }
  expect_failures = [var.bucket]   # needs a validation block on var.bucket
}
```

`alltrue([])` is true, so also assert `length(...) > 0` when the block might be missing.

Set mock values when a test depends on them:

```hcl
mock_provider "aws" {
  mock_resource "aws_instance" {
    defaults = {
      id  = "i-mock123"
      arn = "arn:aws:ec2:us-east-1:123456789:instance/i-mock123"
    }
  }
}
```

## Terratest

```go
func TestS3Module(t *testing.T) {
    t.Parallel()

    opts := &terraform.Options{
        TerraformDir: "../examples/complete",
        Vars: map[string]interface{}{
            "bucket_name": "test-bucket-" + strings.ToLower(random.UniqueId()), // S3 names are lowercase
            "tags":        map[string]string{"Environment": "test", "TTL": "2h"},
        },
    }

    defer terraform.Destroy(t, opts) // before apply, so a failed apply is cleaned up
    terraform.InitAndApply(t, opts)
    assert.NotEmpty(t, terraform.Output(t, opts, "bucket_name"))
}
```

- Always use `t.Parallel()`, `defer terraform.Destroy()`, unique names, tags, and a separate test account.
- Run with `go test -v -timeout 30m -parallel 4`; Go's default timeout of 10m can kill a run before `Destroy`.
- Wrap phases in `test_structure.RunTestStage(t, "setup", func() {...})` and set `SKIP_setup=true` or `SKIP_teardown=true` to iterate without redeploying.
- Typical cost per run: S3/IAM $0-5, VPC/EC2 $5-20, RDS/ECS $20-100. For cost controls and cleanup, see [ci-cd-workflows.md](ci-cd-workflows.md#test-cost-and-cleanup).

## LLM Mistake Checklist — Testing

- asserts computed values (ARNs, generated names, cloud IDs) in `command = plan`
- indexes set-type blocks with `[0]`
- treats mocked tests as integration coverage; mocks validate logic only
- tests only the happy path, never `validation` blocks with invalid input
- skips idempotency (`terraform plan -detailed-exitcode` after apply), the most common regression detector
- asserts on syntax that `terraform validate` already covers
- runs real-cloud tests on every commit instead of on main or a schedule
- omits cleanup, leaving orphaned resources billed to the test account
