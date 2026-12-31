---
name: agent-governance
description: "Use this skill when building AI agents that call external tools, implementing policy-based access controls, adding semantic intent classification, creating trust scoring systems, building audit trails, or enforcing rate limits and content filters on agents."
license: GNU GPL v3
metadata:
  version: 1.2.0 # x-release-please-version
  category: workflow
  audience: general-coding-agent
  maturity: draft
  kind: task
---
# Agent Governance Patterns

## Use this skill when

An agent needs runtime controls on external tool calls, prompt intent, multi-agent privileges or audit events.

## Do not use this skill when

Skip static source reviews and fully trusted agents without external tools or compliance requirements. Route plugin integrity manifests to `agent-supply-chain`.

## Inputs to gather

Identify the framework, callable tools, sensitive operations, risk level, existing policies, review requirements and human-approval gates.

## First move

Classify risk as **open, standard, strict or locked** before writing code. Choose the smallest matching control set from [policy patterns](references/policy-patterns.md); distinguish audit-only, guardrail and full-governance modes.

## Workflow

1. Define `GovernancePolicy`: allowed tools, blocked patterns, rate limits and approval requirements. Layer organization → team → agent → task restrictions; the most restrictive policy wins.
2. Enforce at every tool boundary with `@govern` or [framework middleware](references/framework-integration.md), separate from business logic.
3. Classify user intent when prompt-level detection is required. In multi-agent workflows, check trust scores before privileged access.
4. Wire an append-only `AuditTrail` and export allowed, denied and error events for every call.

## Outputs

Deliver the scoped policy or enforcement change with tests or validation steps demonstrating runtime behavior.

## Guardrails

- Fail closed on governance errors. Never let a failed check execute the tool.
- Never store or log secrets; confirm only expected policy names and scopes. Never modify or delete audit entries.

## Validation

- Blocked tools raise `PermissionError` naming the policy. Filters stop blocked patterns before execution.
- Verify call counts and denial at the configured threshold. Test conflicting policies and check errors.
- Confirm audit coverage for every outcome and inspect exports for secrets.

## Examples

- **Internal development:** audit-only logging without restrictions.
- **Standard production:** set `allowed_tools`, `blocked_patterns` and `max_calls_per_request`. For a rate-limit-only change, leave working controls alone.
- **Compliance-critical:** add `require_human_approval` for sensitive operations like `send_email` or `write_report` alongside all other controls.

## Reference files

- [`references/policy-patterns.md`](references/policy-patterns.md) — governance policy, classifier, decorator, trust, audit, and governance-level implementation patterns
- [`references/framework-integration.md`](references/framework-integration.md) — framework-specific integration notes for PydanticAI, CrewAI, OpenAI Agents SDK, LangChain, and AutoGen
