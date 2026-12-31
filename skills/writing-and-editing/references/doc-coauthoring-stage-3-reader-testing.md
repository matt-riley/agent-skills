# Stage 3: Reader testing

Authors miss gaps that their own context fills in. Test with readers who have only the document. A fresh-agent test finds problems cheaply, but it does not replace a real reader from outside the authoring team.

## Prepare questions

Predict 5–10 questions the audience would ask. Cover meaning, evidence, feasibility, scope, next steps, and edge cases, not just the headline. For a procedure, use a realistic task instead, such as "restore service from this alert".

## Run the tests

1. **Fresh agent:** give a new agent or conversation only the document and one question. Ask for the answer, anything ambiguous, and what prior knowledge the document assumes. Include no history or hints. If you cannot start one, give the user these instructions to run.
2. **Fresh-agent sweep:** ask for undefined terms, vague quantities ("soon", "most"), unsupported claims, unstated trade-offs, contradictions, and filler.
3. **Real reader:** ask one person who matches the audience to use the document for its purpose. Note where they stop, misread, or search. Do not explain while they read. If nobody is available, report the document as not yet validated by a reader.

Record results in one table:

| Question or task | Reader | Result | Issue | Location | Fix |
| --- | --- | --- | --- | --- | --- |
| Why this approach? | On-call engineer | Wrong answer | Evidence: alternative not justified | Rationale | Add comparison |

## Fix and retest

| Issue | Fix |
| --- | --- |
| Clarity | Define the term before first use; replace vague wording |
| Evidence | Add data, a source, or a justification, or soften the claim |
| Assumption | Add background or a prerequisite |
| Scope | State what is included and excluded |
| Contradiction | Reconcile the sections |
| Filler | Cut it |

Ask whether to fix everything or only critical issues. Clarity, evidence, and contradiction problems are critical by default. Return to [Stage 2](doc-coauthoring-stage-2-refinement-structure.md) for the edits, then retest the changed sections with a fresh reader.

## Finish

Stop when readers answer correctly and no new critical issue appears, or the user explicitly defers what remains. Copyedit only now. Ask the user to verify facts, links, and technical details, then deliver:

- the final document
- a summary of reader feedback, what changed, and what was deferred
- links added to and from related documents
