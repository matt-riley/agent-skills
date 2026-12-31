# Tracing techniques

Choose the technique that rules out the most possibilities per run.

## Intermittent failures

Run the failing command at least 20 times and record the failure rate, order, inputs, and timing. Vary one of these at a time:

- **Test order or isolation:** run the test alone, then after its neighbours. A changed result points to leaked state; look for missing setup or teardown.
- **Timing:** races, timeouts, clocks, and time zones.
- **Inputs:** random values or seeds, dates, and generated IDs.
- **Environment:** local, container, or CI; versions, configuration, and resource limits.

To claim an intermittent fix, use enough runs that the old failure rate would almost certainly have shown up again.

## Halve the search space

- **Data path:** check the value midway between input and error. If it is right, search downstream; if wrong, upstream. Repeat. The bug is often upstream of the function that reports it: `calculateTotal` returned 0 because the query passed it an empty list.
- **Commits:** when a known good revision exists, use `git bisect start <bad> <good>` and `git bisect run <repro command>`, then `git bisect reset`.
- **Dependencies and configuration:** switch one version or setting at a time between the working and failing setups. Log configuration as the process reads it, not as the file declares it.
- **Input:** remove parts until the smallest failing case remains.

## Instrument boundaries

Log at entry, exit, and branch points where data crosses UI, API, database, library, or configuration boundaries. Include the operation, identifiers, and expected and actual values, and redact secrets. For concurrent work, tag every line with one trace ID. Compare state snapshots before and after to find unexpected mutation. Remove temporary logging before finishing, but keep a boundary check or log that would have exposed this bug sooner.

## Prove the cause

State the hypothesis with its evidence and a result that would disprove it: "The query returns no rows for archived users; the query log shows zero, and the same total passes with a non-empty list."

Then show that the fix controls the outcome: the regression test fails without the fix and passes with it. To remove only your fix, save it with `git diff -- <files>`, reverse that patch, test, and reapply it. Avoid a bare `git stash`, which can catch unrelated work.
