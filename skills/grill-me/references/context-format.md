# CONTEXT.md Format

## Structure

```md
# {Context Name}

{One or two sentence description of what this context is and why it exists.}

## Language

**Order**:
A customer's request to buy one or more items.
_Avoid_: Purchase, transaction

**Invoice**:
A request for payment sent to a customer after delivery.
_Avoid_: Bill, payment request

**Customer**:
A person or organization that places orders.
_Avoid_: Client, buyer, account

## Relationships

- An **Order** produces one or more **Invoices**
- An **Invoice** belongs to exactly one **Customer**

## Example dialogue

> **Dev:** "When a **Customer** places an **Order**, do we create the **Invoice** immediately?"
> **Domain expert:** "No — an **Invoice** is only generated once a **Fulfillment** is confirmed."

## Flagged ambiguities

- "account" was used to mean both **Customer** and **User** — resolved: these are distinct concepts.
```

## Rules

- Pick one term per concept and list the others under _Avoid_.
- Define what a term is, not what it does, in one sentence.
- Include only concepts specific to this context, not general programming ones.
- Show relationships with bold terms and cardinality.
- Record ambiguous usage and its resolution under "Flagged ambiguities".
- Group terms under subheadings only when clear clusters emerge.
- Use the example dialogue to show how terms interact and where they differ.

## Location

- `CONTEXT-MAP.md` exists: use it to find the relevant context. Ask if the topic's context is unclear.
- Only a root `CONTEXT.md` exists: use it.
- Neither exists: create a root `CONTEXT.md` when the first term is resolved.

A root `CONTEXT-MAP.md` lists contexts, their locations, and their relationships:

```md
# Context Map

## Contexts

- [Ordering](./src/ordering/CONTEXT.md) — receives and tracks customer orders
- [Billing](./src/billing/CONTEXT.md) — generates invoices and processes payments
- [Fulfillment](./src/fulfillment/CONTEXT.md) — manages warehouse picking and shipping

## Relationships

- **Ordering → Fulfillment**: Ordering emits `OrderPlaced` events; Fulfillment consumes them to start picking
- **Fulfillment → Billing**: Fulfillment emits `ShipmentDispatched` events; Billing consumes them to generate invoices
- **Ordering ↔ Billing**: Shared types for `CustomerId` and `Money`
```
