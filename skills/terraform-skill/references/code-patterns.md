# Code Patterns

- [Block order and naming](#block-order-and-naming)
- [count vs for_each](#count-vs-for_each)
- [Feature Guard Table](#feature-guard-table)
- [Feature notes](#feature-notes)
- [Version management](#version-management)
- [Refactoring](#refactoring)
- [LLM mistake checklist](#llm-mistake-checklist--code-patterns)

## Block order and naming

- **Resource:** `count`/`for_each` first (blank line after), other arguments, `tags`, `depends_on`, `lifecycle`.
- **Variable:** `description`, `type`, `default`, `sensitive`, `nullable`, `validation`.
- **Names:** use `_`, not `-`. Do not repeat the resource type (`aws_vpc.main_vpc`). Use a descriptive name, or `this` for a singleton. Comment with `#` only.
- Variable and output contracts are in [module-patterns.md](module-patterns.md#contracts).

## count vs for_each

Use `for_each` with stable keys when items have an identity. With `count`, removing an item from the middle shifts every later index and re-creates those resources. Use `count` for an optional singleton (`var.create ? 1 : 0`) or identical replicas.

### Migrate count to for_each

Add `for_each`, remove `count`, and map every old index to its key in the same change:

```hcl
resource "aws_subnet" "private" {
  for_each = toset(var.availability_zones)

  vpc_id            = aws_vpc.this.id
  availability_zone = each.key
  cidr_block        = cidrsubnet(var.vpc_cidr, 8, index(var.availability_zones, each.key))
}

moved {
  from = aws_subnet.private[0]
  to   = aws_subnet.private["us-east-1a"]
}
# ...one moved block per index
```

The plan must show moves only, with no destroy or create. In this example the CIDR still depends on list position: removing an AZ from the middle changes later CIDRs and replaces those subnets. For full stability, use a map of AZ to CIDR.

### `for_each` keys must be known at plan time

Do not build keys from computed attributes (IDs, ARNs). `depends_on` does **not** fix `Invalid for_each argument`: it orders applies, not plan-time values. Use variables or static locals as keys, or `count = var.create ? 1 : 0` for a singleton.

```hcl
# ❌ BAD - keys derived from computed IDs; plan fails
resource "aws_eip" "web" {
  for_each = toset([for i in aws_instance.web : i.id])
  instance = each.key
}

# ✅ GOOD - drive for_each from user-supplied keys
variable "instances" {
  type = map(object({ instance_type = string }))
}

resource "aws_instance" "web" {
  for_each      = var.instances
  ami           = "ami-0123"
  instance_type = each.value.instance_type
}

resource "aws_eip" "web" {
  for_each = var.instances
  instance = aws_instance.web[each.key].id
}

# ✅ GOOD - singleton when exact ID not known at plan
resource "aws_eip" "bastion" {
  count    = var.create_bastion ? 1 : 0
  instance = aws_instance.bastion[0].id
}
```

## Feature Guard Table

Check the version floor before emitting a feature. If the target runtime is below it, give the older fallback and say so. The last column is the usual model error.

| Feature | Min version | Common LLM error pattern |
|---------|-------------|--------------------------|
| `for_each` over `count` for stable identities | 0.12+ | defaults to `count` for every collection, causing index churn |
| `try()` function | 0.12.20+ | falls back to `element(concat())` legacy pattern |
| `nonsensitive()` function | 0.15+ | used to 'unwrap' sensitive outputs into plan artifacts, effectively laundering secrets into logs |
| `nullable = false` | 1.1+ | omits it, letting `null` silently override defaults |
| `moved` blocks | 1.1+ | omitted during refactor, causing destroy/create |
| `optional()` with defaults | 1.3+ | emits wrapper variables and loose `map(any)` contracts |
| declarative `import` blocks | 1.5+ | recommends ad-hoc CLI `terraform import` only |
| `check` blocks | 1.5+ | ignores runtime assertions entirely |
| native `terraform test` | 1.6+ | treats mocked-provider tests as full integration coverage |
| mock providers | 1.7+ | asserts computed values in `command = plan` mode |
| `removed` blocks | 1.7+ | deletes resources with no lifecycle transition |
| provider-defined functions | 1.8+ | overuses data sources for simple transformations |
| cross-variable validation | 1.9+ | pushes checks into postconditions only |
| S3 native lock-file | 1.10+ | recommends DynamoDB lock table even on 1.10+ |
| `ephemeral` values | 1.10+ | treats as interchangeable with `sensitive`; ephemeral values are scrubbed from state, `sensitive` only masks display |
| `write_only` arguments | 1.11+ | uses `sensitive = true` and assumes state is safe |

## Feature notes

**`nullable = false`:** passing `null` then uses the default instead of `null`.

**`optional()`:** `backup_retention = optional(number, 7)` inside `object({...})`; callers omit the attribute to get the default.

**`try()`:** `try(aws_security_group.this[0].id, "")` replaces `element(concat(...), 0)`.

**Provider-defined functions:** for example `provider::aws::arn_build("aws", "s3", "", "", "my-bucket")`. S3 ARNs have an empty region and account.

**Cross-variable validation (1.9+):**

```hcl
variable "backup_retention" {
  type = number
  validation {
    condition     = var.environment == "prod" ? var.backup_retention >= 7 : true
    error_message = "Production requires backup_retention >= 7 days."
  }
}
```

### Moved Blocks (Terraform 1.1+)

Emit `moved` in the same change as any rename; without it the rename becomes destroy/create. Verify that `terraform plan` shows a move.

```hcl
moved {
  from = aws_instance.web_server          # also module.old_name, or aws_subnet.private[0]
  to   = aws_instance.web                 # also module.new_name, or aws_subnet.private["us-east-1a"]
}
```

| Limit | Alternative |
|-------|-------------|
| Cannot cross a provider boundary | `removed` (1.7+) + `import` (1.5+) |
| Cannot cross state files or backend keys | [Move between states](state-management.md#moving-resources-in-state), after a backup |
| Stops working inside a module that is itself removed; its resources are destroyed | Put `moved` in the **parent** |

### ignore_changes

Ignore one attribute, with a comment naming the external system that changes it. `ignore_changes = all` hides real drift, and ignoring noisy attributes hides the cause.

```hcl
lifecycle {
  # External compliance scanner rewrites this tag hourly
  ignore_changes = [tags["LastScanned"]]
}
```

### Validation Mechanism Timing

Four mechanisms look similar and are routinely confused. Only three actually gate apply.

| Mechanism | When it runs | Can reference | Blocks apply? |
|-----------|--------------|---------------|---------------|
| `validation` (in `variable`) | var evaluation, before plan | the variable's own value; other vars on 1.9+ | yes |
| `precondition` (in `lifecycle`) | before resource create/update | other resources, data sources, vars | yes |
| `postcondition` (in `lifecycle`) | after apply | the resource's own computed attrs | yes |
| `check` block (1.5+) | every plan + apply | anything | **NO — advisory only, warnings not errors** |

### Secrets: write-only, ephemeral, sensitive

Remediation steps and database examples are in [security-compliance.md](security-compliance.md#secrets).

| Goal | Use | Tradeoff |
|------|-----|----------|
| Set a credential without storing it | write-only argument, `*_wo` (1.11+) | provider must support it; feed it from an `ephemeral` source |
| derived non-secret incorrectly inferred as sensitive | `nonsensitive()` (0.15+) | only safe when provably not secret; value enters plan |
| short-lived credential that must never persist | `ephemeral` (1.10+) | never in state or plan; provider/resource must support it |
| value must persist but not display | `sensitive = true` | still in state; masks terminal only |

```hcl
# ✅ GOOD - ephemeral keeps short-lived creds out of state (1.10+)
# requires random provider >= 3.7.0
ephemeral "random_password" "session" {
  length = 32
}

# ❌ BAD - unwrapping a real secret to silence a warning
output "db_endpoint" {
  value = nonsensitive(aws_db_instance.this.password)
}
```

### Dynamic Blocks — Iterator Shadowing + Set Ordering

| Gotcha | Cause | Fix |
|--------|-------|-----|
| outer `each.*` inside nested `dynamic` | block-name iterator shadows `each` | `iterator = rule` rename |
| non-deterministic block order | `for_each = toset([...])` on a map/object | use map keyed by stable field |

- ❌ bare `dynamic "ingress"` inside outer `for_each` — `ingress.value` shadows `each.value`
- ✅ rename inner iterator with `iterator = rule`; reference outer via `each.*`

```hcl
# ✅ GOOD - explicit iterator rename removes ambiguity
resource "aws_security_group" "this" {
  for_each = var.security_groups

  name = each.key

  dynamic "ingress" {
    for_each = each.value.rules
    iterator = rule
    content {
      from_port   = rule.value.from_port
      to_port     = rule.value.to_port
      protocol    = rule.value.protocol
      description = each.value.description  # outer iterator clear
    }
  }
}
```

### Force deletion order with a local

Subnets in a secondary CIDR must be destroyed before the CIDR association. Refer to the VPC through the association to create that dependency:

```hcl
locals {
  vpc_id = try(
    aws_vpc_ipv4_cidr_block_association.this[0].vpc_id,
    aws_vpc.this.id,
    ""
  )
}

resource "aws_subnet" "public" {
  vpc_id     = local.vpc_id   # not aws_vpc.this.id
  cidr_block = "10.1.0.0/24"
}
```

## Version Management

| Syntax | Meaning |
|--------|---------|
| `"~> 5.0"` | >= 5.0, < 6.0 (any 5.x) |
| `"~> 5.0.1"` | >= 5.0.1, < 5.1.0 (patches only) |
| `">= 5.0"` | No upper bound: risky |
| `"5.0.0"` | Exact |

| Component | Pin | Example |
|-----------|-----|---------|
| Terraform | minor, allow patches | `required_version = "~> 1.9.0"` |
| Providers | major | `version = "~> 5.0"` |
| Modules, production | exact | `version = "5.1.2"` |
| Modules, development | major (any 5.x from 5.1) | `version = "~> 5.1"` |

Commit `.terraform.lock.hcl`; it records the exact provider versions CI must use. If CI runs on another platform, add its hashes: `terraform providers lock -platform=linux_amd64 -platform=darwin_arm64`.

**Upgrading**

1. Read the provider's upgrade guide for each major version crossed. Go one major version at a time.
2. In a separate PR with no functional changes, raise the constraint and run `terraform init -upgrade`.
3. Plan in dev. Investigate every replace; add `moved`, `removed`, or `import` blocks where addresses or resource types changed.
4. Commit the lock file, then promote dev → stage → prod. State written by a newer provider or Terraform may not be readable by the old one, so back it up first; reverting the lock file alone may not roll back.

Apply security patches immediately, minor versions monthly or quarterly, and major versions as planned work.

## Refactoring

One change at a time: back up state, plan, confirm no destroy/create, apply, then confirm an empty plan.

**0.12/0.13 → 1.x:** replace `element(concat(...))` with `try()`; add `nullable = false`, `optional()`, and `validation`; use `moved` for renames; move secrets to write-only arguments; add cross-variable validation. Check each floor in the [Feature Guard Table](#feature-guard-table).

## LLM Mistake Checklist — Code Patterns

- defaults to `count`, or uses a list index as a long-lived identity
- renames without `moved`, or expects `moved` to cross providers or survive in a removed module
- builds `for_each` keys from computed IDs
- assumes `sensitive = true` keeps a value out of state, or conflates it with `ephemeral`
- feeds `password_wo` from `aws_secretsmanager_secret_version`; the data source still writes the secret to state
- uses `nonsensitive()` to silence a warning, leaking a secret into CI artifacts
- uses CLI `terraform state mv` or `terraform import` where `moved` or `import` blocks are reviewable
- emits features above the runtime floor without saying so
- uses `ignore_changes = all` instead of finding the cause of drift
- expects a `check` block to stop an apply; use `precondition` or `postcondition`
- uses `each.value` in a `dynamic` block to mean the outer iterator
- iterates `dynamic` over a set of objects, giving unstable plan diffs
- hardcodes cloud IDs or ARNs (`vpc-0abc...`) from training data instead of using data sources or variables
