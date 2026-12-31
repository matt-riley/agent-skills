---
name: sam-cloudformation
description: "Use when AWS SAM templates, CloudFormation stacks, or SAM deploys fail on YAML, transforms, resource wiring, or rollback state, or when the deploy caller gets AWS sts:AssumeRole or sts:AssumeRoleWithWebIdentity AccessDenied — not when the Lambda binary itself or Terraform-owned infrastructure is the primary blocker."
license: GNU GPL v3
metadata:
  version: 3.0.0 # x-release-please-version
  category: ci
  audience: general-coding-agent
  maturity: draft
  kind: task
---

# SAM CloudFormation

## Use this skill when

Author or troubleshoot SAM/CloudFormation YAML, transforms, resource wiring, deployment auth, drift, or rollback. Include GitHub Actions OIDC and deployment-role denials before CloudFormation runs.

## Do not use this skill when

Hand off as soon as another blocker is primary:

- Go Lambda binary, runtime, handler, `bootstrap`, or zip layout → [`aws-lambda-go-deployment`](../aws-lambda-go-deployment/SKILL.md).
- Terraform owns the infrastructure → [`terraform-skill`](../terraform-skill/SKILL.md).
- Generic workflow failure without SAM evidence → [`github-actions-failure-triage`](../github-actions-failure-triage/SKILL.md).

## Inputs to gather

Capture the exact failing command or deploy step and error. For auth, collect the denial, target role trust policy, OIDC provider, and caller repo/ref/event. For template or stack failures, gather the relevant template, IAM, event and resource blocks, lint output, stack status, recent events, and available drift evidence.

## First move

**Auth first:** On `AccessDenied` for `sts:AssumeRole` or `sts:AssumeRoleWithWebIdentity`, follow [`references/oidc-assumerole-triage.md`](references/oidc-assumerole-triage.md). Match the denied action to the trust path. Check provider, audience, subject, session tags, and CircleCI-only conditions left after migration. Verify the auth step succeeds before touching the template or diagnosing rollback, drift, or cross-account wiring.

## Workflow

1. **Template:** Confirm SAM resources have `AWSTemplateFormatVersion` and `Transform: AWS::Serverless-2016-10-31`. Run or inspect `sam validate --lint` before changing deployment flow. Fix YAML, schema, transform, and property errors before `sam deploy`.
2. **Resources:** Check IAM ARNs, dynamic references, and event wiring. For portable ARNs use `!Sub` with `AWS::AccountId` and `AWS::Region`, never hardcoded values. Set `FunctionResponseTypes` explicitly for SQS or DynamoDB partial batch failures.
3. **Stack:** Trace events to the first failing resource. Investigate nested stacks or stack policy overrides only if implicated. For `UPDATE_ROLLBACK_FAILED`, inspect drift before retrying. Use `aws cloudformation continue-update-rollback` only once the drifted resource is understood and stable.

## Guardrails

- Never broaden trust beyond the actual repo, ref, and audience. Use a known-good SAM/CloudFormation GitHub Actions reference, not a direct Terraform workflow port: role contracts and permission scopes differ.
- Diagnose the failing layer and choose the smallest justified fix or recovery action. Never retry deployments blindly or skip lint.

## Validation

Confirm `sam validate --lint` passes, verify partial batch settings where required, and recheck stack events for the original failure or rollback blocker. For auth failures, confirm the previously denied action now succeeds.

## Examples

- “After migrating from CircleCI, GitHub Actions can't assume the deploy role.” → trust policy first.
- “SAM deploy stuck in UPDATE_ROLLBACK_FAILED.” → events, drift, then recovery.
- “Go zip missing `bootstrap`.” → `aws-lambda-go-deployment`.

## Reference files

- [`references/deploy-checklist.md`](references/deploy-checklist.md) — transforms, lint, rollback recovery, event sources, and handoffs.
