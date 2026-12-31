# HTTP integration tests

## Run

Use the repo's existing HTTP harness and extend it. If there is no integration suite, identify the nearest test harness instead of inventing a parallel stack.

```bash
# Targeted first, with request/response output:
go test -v -run TestE2E ./path/to/server/pkg/
# Then the suite, when shared middleware or handlers changed and before merge:
make test-integration
```

## Assert for every touched endpoint

| Concern            | What to assert                                             |
| ------------------ | ---------------------------------------------------------- |
| Status codes       | Happy path and every documented error                      |
| Auth, if required  | Missing token → 401; invalid token → 401 or 403            |
| Request validation | Malformed or missing required fields → 400 with error body |
| Response schema    | Required fields present, correct types                     |
| Side effects       | DB state, events, or derived data match expectations       |

Add cases for the endpoint's own logic. When the contract changed too, update and validate it first, then align the assertions with it.

## State

- Use a real or in-memory DB. Never mock the DB layer in integration tests.
- Start each test or suite from clean, isolated state. Never share mutable state or rely on execution order.

## Debug failures

1. Compile errors in generated packages: run `make generate`, then retry.
2. Read the `-v` request/response output for the failing test. After a middleware change, check auth and middleware interactions first.
3. DB failures: verify the test DB is initialised and migrations are applied.
4. Fix the root cause of flakes instead of masking them.
