# Context Document Reference

## Purpose

The context document is the targeted SDD equivalent of a design document. It frames the problem and gives the implementing agent enough understanding of the existing system to work safely. It is NOT an implementation plan — that's the spec's job.

The context doc answers: *What's the situation, what needs to change, and what constraints exist?*

## Template

```markdown
# Context: [Short Name for the Change]

## Problem Statement

What's wrong, missing, or needed. Lead with the user-facing or system-facing symptom,
then the underlying cause.

One to three paragraphs. Be specific: "API responses take 4-8 seconds under load because
the pricing module makes sequential database calls" not "performance needs to improve."

## Goal

What "done" looks like, stated as observable outcomes. These should be verifiable.

- [Outcome 1: concrete and measurable]
- [Outcome 2: concrete and measurable]
- ...

## Relevant Architecture

### System Context

How the affected modules fit into the larger system. Include ONLY the parts of the
architecture that the change interacts with. For a large system, this might be a subgraph
of 3-5 components, not the full architecture.

[Diagram or prose description of the relevant portion of the system]

### Modules Being Changed

For each module that will be modified or created:

**`path/to/module`**
- Current responsibility: [what it does today]
- Key interfaces: [the functions/methods/endpoints other modules call]
- Dependencies: [what it calls into]
- Current known issues: [if relevant to the change]

### Adjacent Modules (Not Changing)

Modules that interact with the ones being changed but are NOT in scope.
The agent needs to know their interfaces to avoid breaking the contract.

**`path/to/adjacent_module`**
- Relevant interface: [the functions/endpoints the changed module calls or is called by]
- Contract that must be preserved: [what cannot change about this interface]

## Constraints

What restricts the solution space. Include only constraints that meaningfully affect
implementation decisions.

- **Backward compatibility**: [API contracts, data formats, CLI interfaces that can't break]
- **Performance**: [latency, throughput, memory requirements]
- **Migration**: [can this be deployed atomically, or does it need a migration path?]
- **Dependencies**: [library versions, language version, platform constraints]
- **Testing**: [existing test suite expectations, CI requirements]

## Prior Art / Context

[Optional] Relevant decisions, rejected approaches, or context that would prevent the
implementing agent from going down a wrong path. Keep it brief — a few sentences per item.
```

## Sizing Guidance

The context doc should be proportional to the blast radius of the change, not the size of the system:

| Change scope | Context doc length | Architecture detail |
|---|---|---|
| Single function bugfix | Half a page. Problem, current behavior, expected behavior. | Just the function and its callers. |
| Add a feature to one module | 1–2 pages. Problem, module's role, adjacent module interfaces. | The module and its immediate neighbors. |
| Cross-cutting change (2–3 modules) | 2–4 pages. Problem, all affected modules, data flow between them. | Subgraph of affected components with data flow. |
| New integration / new module in existing system | 3–5 pages. Problem, where the new module fits, all touchpoints. | The integration boundary and everything on both sides of it. |

If the context doc is exceeding 5 pages, the work may warrant full SDD with phase scoping.

## What to Include vs Exclude

### Include

- **Current behavior that the change must preserve.** The agent doesn't know what's intentional vs accidental in the existing code. Be explicit.
- **Why the change is needed**, not just what. Understanding motivation helps the agent make judgment calls on edge cases.
- **Interface contracts with adjacent modules.** Function signatures, expected input/output formats, error behavior.
- **Constraints that affect implementation.** If there's a reason the obvious approach won't work, say so here.

### Exclude

- **Full system architecture.** Only include the relevant subgraph.
- **Implementation details of how to make the change.** That's the spec's job.
- **History that doesn't affect the current change.** "We rewrote this module in 2023" is irrelevant unless the rewrite left artifacts the agent needs to know about.
- **Future plans.** "Eventually we want to also add X" invites drift. If you need to mention future work to explain a design constraint, keep it to one sentence and frame it as a constraint: "The interface must be extensible to support X later, so use [specific pattern]."

## Quality Checklist

- [ ] Problem statement is specific and verifiable (not "improve performance" but "reduce p95 latency from 4s to under 500ms")
- [ ] Goal states observable outcomes, not implementation steps
- [ ] Architecture section covers only the relevant subgraph
- [ ] Every module being changed has its current responsibility and key interfaces listed
- [ ] Adjacent modules list the interface contract that must be preserved
- [ ] Constraints are specific and implementation-relevant
- [ ] No implementation details leaked (that's the spec's job)
- [ ] No future plans described without framing as a constraint on the current change
- [ ] An agent reading this understands the *situation* but not yet the *solution*

## Example: Context Doc for Adding Retry Logic to an API Client

```markdown
# Context: Add Retry Logic to Payment Gateway Client

## Problem Statement

The payment gateway client (`src/payments/gateway_client.py`) makes HTTP calls to
Stripe's API with no retry logic. Transient failures (HTTP 429, 502, 503) cause
the entire checkout flow to fail, returning a 500 to the user. In production,
this happens ~40 times/day based on error logs, mostly during peak hours when
Stripe rate-limits our requests.

## Goal

- Transient Stripe API failures are retried with exponential backoff
- Non-transient failures (4xx other than 429) fail immediately without retry
- Checkout flow returns a clear error to the user only after retries are exhausted
- No changes to the gateway client's public interface (callers are unaffected)

## Relevant Architecture

### System Context

```
┌──────────────┐     ┌──────────────────┐     ┌───────────┐
│ checkout_api  │────▶│  gateway_client   │────▶│  Stripe   │
│              │     │  (CHANGING)       │     │  API      │
└──────────────┘     └──────────────────┘     └───────────┘
       │                      │
       │                      ▼
       │              ┌──────────────┐
       │              │   logger     │
       │              │  (NOT changing)│
       │              └──────────────┘
       ▼
┌──────────────┐
│ order_store   │
│ (NOT changing)│
└──────────────┘
```

### Modules Being Changed

**`src/payments/gateway_client.py`**
- Current responsibility: Wraps Stripe API calls (create charge, refund, get status)
- Key interfaces: `create_charge(amount, currency, token) -> ChargeResult`,
  `refund_charge(charge_id) -> RefundResult`, `get_charge(charge_id) -> ChargeResult`
- Dependencies: `requests` library, `src/common/logger.py`
- Current known issues: No retry logic, no distinction between transient
  and permanent errors, raw requests exceptions leak to callers

### Adjacent Modules (Not Changing)

**`src/api/checkout_api.py`**
- Relevant interface: Calls all three gateway_client functions
- Contract that must be preserved: Same function signatures, same return types,
  same exception types (currently raises `PaymentError`)

**`src/common/logger.py`**
- Relevant interface: `logger.warning()`, `logger.error()`
- Contract: Standard logging interface, no changes needed

## Constraints

- **Backward compatibility**: Public interface of gateway_client cannot change.
  Callers must not need modification.
- **Performance**: Total retry duration must be capped at 30 seconds
  (checkout has a 45-second timeout).
- **Idempotency**: Stripe's create_charge is NOT idempotent. Retries on
  create_charge must use an idempotency key. Refund and get_charge are safe to retry.
- **Dependencies**: Must use the existing `requests` library, not introduce `tenacity`
  or `urllib3.util.retry` (per team convention of minimizing dependencies).
- **Testing**: Existing tests in `tests/test_gateway_client.py` must continue to pass.
```
