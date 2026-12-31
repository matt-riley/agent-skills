# op-ssh-sign diagnostics

Run [`diagnose_signing.py`](../scripts/diagnose_signing.py) first, then match its result and the Git error to a row.

| Symptom | Likely state | Fix |
|---------|--------------|-----|
| `op-ssh-sign` fails with `failed to fill whole buffer` | 1Password is locked or its agent is not responding | Unlock the 1Password app and confirm the agent setting |
| Signer not found | 1Password moved, or the path was edited | Restore the trusted path; do not substitute another binary |
| `SSH_AUTH_SOCK` empty or missing | Agent not enabled, or the shell was not configured for it | 1Password → Settings → Developer → SSH Agent. This affects `ssh-keygen` signing and SSH pushes, not `op-ssh-sign` |
| Agent does not hold the signing key | Key item not offered by the agent | Ask the user to add the key item to the 1Password SSH agent |
| Different values in global and local config | A repo-local override | Surface the conflict; do not choose for the user |

Retry the user's own signed command as the test. Do not create an empty commit to test signing.

## `op whoami` false negatives

`op whoami` can report `account is not signed in` while signing works, because the CLI and the desktop app use separate auth contexts and the CLI session expires on its own. If the signed Git command succeeds, signing works.

## When to stop

Surface the blocker when the signer exists, the app is unlocked and the same signed command still fails with the same error, when config scopes conflict, or when `op-ssh-sign` is missing from its expected path.
