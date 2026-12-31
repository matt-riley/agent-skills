# Session playbook

## Order questions

- Settle foundational terms before the decisions that depend on them. Define "order" and "invoice" before asking how they interact.
- Finish one branch before starting another.
- Look up how something works now. Ask the user how it should work. When unsure, check the code, present what you found, and ask whether it is intended.

## Use concrete scenarios

Test concept boundaries with specific cases in the user's own terms. For "a customer can cancel an order", ask: "An order has three line items and the customer cancels one. Is that a partial order cancellation or a line-item cancellation? Are those different?"

## Surface contradictions

Compare the user's claims with the code, and with the glossary and ADRs in documentation mode. Put the conflict to them: "The code does X, but you said Y. Which is intended?" Do not assume the code is right; it may be the bug.

## Resolve fuzzy terms

When a word is overloaded, such as "account" for customer, user, or billing account, propose one canonical term and ask. In documentation mode, record it in `CONTEXT.md` immediately, with rejected aliases under _Avoid_.

## Finish

Before ending in documentation mode, confirm that every resolved term is recorded and every qualifying decision has been offered as an ADR.
