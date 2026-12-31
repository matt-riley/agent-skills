# Module Patterns

- [Module types](#module-types)
- [Files and layout](#files-and-layout)
- [Contracts](#contracts)
- [`terraform_remote_state`](#terraform_remote_state-only-at-ownership-boundaries)
- [Provider aliases](#provider-requirements-and-alias-passing)
- [Terraform or OpenTofu](#terraform-or-opentofu)
- [Release checklist](#module-release-checklist)
- [LLM mistake checklist](#llm-mistake-checklist--modules)

## Module types

| Type | Scope | Example |
|------|-------|---------|
| **Resource module** | One group of resources that always work together; reusable | VPC + subnets, SG + rules, IAM role + policies |
| **Infrastructure module** | Several resource modules for one purpose, in one region/account | `modules/web-application/` |
| **Composition** (root module) | A complete environment; holds concrete values, not reusable | `environments/prod/` |

- Environment-specific config belongs in a composition. Modules take variables, never `Environment = "production"` or fixed AMI and subnet IDs.
- Split compositions by concern (`networking/`, `compute/`, `data/`), each with its own state: faster plans and a smaller blast radius. When to split: [state-management.md](state-management.md#splitting-and-sharing-state).
- Use a separate root module per environment. A `for_each` over `["dev", "staging", "prod"]` in one root puts them all in one state.
- Avoid "god modules" that create VPC, compute, database, and IAM together.

## Files and layout

```
my-module/
├── README.md        # Registry needs absolute links
├── LICENSE          # public modules: MIT, or Apache-2.0 for a patent grant
├── main.tf
├── variables.tf
├── outputs.tf
├── versions.tf
├── examples/        # minimal/ and complete/; double as test fixtures
└── tests/           # *.tftest.hcl or Go
```

Add `locals.tf` or `data.tf` when `main.tf` grows. `terraform.tfvars` and `backend.tf` belong only in compositions, never in modules.

**Names:** public `terraform-<PROVIDER>-<NAME>` (required by the Registry); private `<ORG>-terraform-<PROVIDER>-<NAME>`.

## Contracts

- Every variable and output has a `description`; every variable a `type`. Add `validation` where values are constrained.
- Use context-specific names: `vpc_cidr_block`, not `cidr`. Plural for lists and maps. No double negatives.
- Use typed objects with `optional()` defaults (1.3+), not `any` or `map(any)`.
- Outputs are named `{name}_{type}_{attribute}` without a `this_` prefix. Return a small stable set of values, not whole resource objects. Mark secrets `sensitive`.
- Merge common tags in a local: `merge(var.tags, { ManagedBy = "Terraform" })`.
- Pin module `version` in consumers ([version management](code-patterns.md#version-management)).

For `for_each` or `count`, see [code-patterns.md](code-patterns.md#count-vs-for_each).

## `terraform_remote_state` only at ownership boundaries

Use it when **all** of these hold:

- producer and consumer have different owners or release cadences
- the producer's state is already split for lifecycle reasons
- you cannot pass the values as module inputs

Do not use it when you control both stacks (use module outputs), when a cloud data source such as `aws_vpc` by tag gives the value, or to reach across more than two states in one composition: reshape the boundaries instead.

```hcl
data "terraform_remote_state" "networking" {
  backend = "s3"
  config = {
    bucket = "my-terraform-state"
    key    = "prod/networking/terraform.tfstate"
    region = "us-east-1"
  }
}

module "ec2" {
  source     = "../../modules/ec2"
  vpc_id     = data.terraform_remote_state.networking.outputs.vpc_id
  subnet_ids = data.terraform_remote_state.networking.outputs.private_subnet_ids
}
```

Treat consumed outputs as an API: document them, and add a `_v2` output rather than breaking or renaming one.

## Provider Requirements and Alias Passing

Only the single unaliased provider is inherited. Aliased providers must be declared by the child and passed by the caller, or plan fails with `No configuration for provider aws.primary`.

```hcl
# modules/replicated-s3/versions.tf
terraform {
  required_providers {
    aws = {
      source                = "hashicorp/aws"
      version               = "~> 5.0"
      configuration_aliases = [aws.primary, aws.replica]
    }
  }
}
# in each resource: provider = aws.primary

# caller
module "bucket" {
  source      = "./modules/replicated-s3"
  bucket_name = "app-data"
  providers = {
    aws.primary = aws.us_east_1
    aws.replica = aws.eu_west_1
  }
}
```

## Terraform or OpenTofu

| Factor | Terraform | OpenTofu |
|--------|-----------|----------|
| License | BUSL-1.1 | MPL 2.0 |
| Governance | HashiCorp | Linux Foundation |
| Native tests / mock providers | 1.6+ / 1.7+ | 1.6+ / 1.7+ |
| Managed offering | HCP Terraform | Multiple vendors |

OpenTofu is a drop-in replacement for Terraform ≤1.5.x: same HCL, providers, and state. After that it is a compatible fork that differs on encryption, mock providers, provider functions, and other post-1.6 features, so check each feature's floor for the runtime in use. To switch, verify post-1.6 features, replace `terraform` with `tofu` in CI, and update the README.

**Which one does this project use?** Look at `required_version` and its comments, the binary CI runs, and the history of `.terraform.lock.hcl`. `.terraform/` proves nothing; both use it. If unclear, ask, or show both commands. Record the choice in the README requirements table.

## Module Release Checklist

- [ ] Runtime and version floors set in `required_version` and `required_providers`
- [ ] Public or private decided (naming, license)
- [ ] `examples/` with `minimal` and `complete`
- [ ] Tests, including rejected input for every `validation` block ([testing-frameworks.md](testing-frameworks.md))
- [ ] README: description, usage, inputs, outputs, requirements
- [ ] `pre-commit-terraform` hooks, pinned to a `rev`
- [ ] `.gitignore` excludes `.terraform/`, `*.tfstate*`, `*.tfvars`, and override files, but not `.terraform.lock.hcl` in compositions
- [ ] CHANGELOG entry and version tag

## LLM Mistake Checklist — Modules

- bundles unrelated resources into one god module
- hardcodes environment-specific values or policy (prod-only allowlists, region pins) in a reusable module
- accepts `any` for core inputs instead of typed objects with `optional()`
- exposes entire resource objects as outputs
- omits `description` on inputs and outputs
- names several resources of one type `this`; reserve `this` for singletons
- uses `terraform_remote_state` inside one team's stack
- leaves module sources unpinned in consumer code
- omits `configuration_aliases` in a multi-provider child module
- drops the `providers` map in multi-region or multi-account calls, so resources land on the default provider
