# Error patterns

| Family | Typical signals | Check first | Prefer |
| --- | --- | --- | --- |
| Implicit `any`, missing annotations | Parameters implicitly have `any`; callbacks lose inference after a refactor | Did the defining function lose a generic or contextual type? Did a wrapper, overload or helper change the callback signature? | Restore the original type or constraint, or reuse a shared function type |
| Nullability, optional properties | `undefined` or `null` no longer assignable; exact optional property failures | Is the producer or the consumer truthful? Did a strict flag change the contract? Should a union be explicit? | Narrow before use, or update the shared contract; no scattered non-null assertions |
| Generic constraints, inference | `Type X does not satisfy constraint Y`; a return type widens | The defining generic, not just the usage. Are `keyof`, indexed access or conditional types missing? Should a helper preserve `T`? | Tighten the contract at the source with the smallest useful constraint |
| Module resolution, declarations | Cannot find module; duplicate identifier; import shape changed | The active `tsconfig` (`moduleResolution`, `paths`, `types`), ESM/CJS interop, stale generated declarations | Fix the config or export surface before rewriting imports |
| Literal widening, lost discriminants | Unions stop narrowing; literals widen to `string` | Were `as const`, `satisfies` or explicit return types removed? Do wrappers preserve literals? | Restore the literal-preserving pattern at the source |
