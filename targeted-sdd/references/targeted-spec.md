# Targeted Spec Reference

## Purpose

A targeted spec is the implementation contract for a bounded change to an existing module. It tells the implementing agent: where this module sits in the system, what it does today, what's changing, what's not changing, and exactly how to make the change.

The execution checklist — "and in what order" — is the **last section of this same document**: a
`## Tasks` heading with a checkbox index and one heading per unit of work. See `SKILL.md`'s "Default:
tasks live INSIDE the spec". ⚠ Do **not** create a `tasks/` directory of per-task files (the first
reversal) and do **not** create a separate sibling `tasks.md` either (the second reversal,
after a baseline test showed the split was still happening under the old wording) — one spec, one
file, tasks included.

⚠ **Every spec opens with a `## Summary`** (template below). It is the artifact the user endorses
before anything else is written, and its *Approach* line is where a false premise becomes visible.

⚠ **Immediately after the endorsed Summary comes `## Test Gates`** — real, runnable test code (or a
concrete manual procedure) for every Success Criterion, executed against the code **as it stands
today**, with the real result reported honestly (most fail; a legitimate regression gate may already
pass). Written and run *before* the `## Spec` (Implementation Contract) section exists, and checked
for coincidence in both directions — a gate a degenerate/no-op implementation could also satisfy
proves nothing yet. This is the artifact that keeps the contract honest: every contract clause exists
to make one of these gates pass for the right reason.

⚠ **A gate is written *for* a criterion, so the criteria are named before the gates — this is the one
place authoring order runs against document order.** Write every Success Criterion's `test_name`
first, names only, then one gate per name, then the Implementation Contract, then go back and fill in
the criteria's setup→outcome descriptions. `## Success Criteria` still *sits* near the end of the
spec, where a reader wants it — after the contract it summarises — but it is *written* near the
beginning, because that is what makes "one gate per criterion" a countable claim instead of a hope.
Do not reorder the sections to match; the order is stated once, here.

## Template

```markdown
# Spec: [Name of the Change] (`path/to/module(s)`)

## Summary

**What this does:** [one sentence a non-author understands]
**Why now:** [the cost of NOT doing it]
**Approach:** [the SHAPE of the solution — agent judgment per site, or deterministic automation?
  tooling built, or source edited directly? Name it explicitly. This is the line the user checks.]
**What it does NOT do:** [the nearby things a reader will assume are included]
**Cost:** [the scope of one coherent change, plus anything this blocks]

<!-- STOP: get explicit user endorsement of Approach before writing anything below this line. -->

## Test Gates

Real, runnable tests (or, for non-code work, a concrete manual procedure) for every Success
Criterion below, run against the CURRENT code, with the current failure shown. The criteria were
NAMED first and these gates written one per name; the gates then came BEFORE the Spec
(Implementation Contract) section — see `SKILL.md`'s "REQUIRED: Test Gates".

[State the count: "N gates, one per Success Criterion below." The count is the check.]

```language
// Actual test code in the project's real test framework — not pseudocode.
// Include the command used to run it and the actual failure output/error,
// not just an assertion that it fails.
test_name():
    ...
    # Currently fails: <exact error, wrong value, or exception seen when run now>
```

[Repeat for each Success Criterion. If a criterion cannot be automated, write the
manual verification procedure explicitly and label it "Manual — no automated gate".]

## Role in the System

One sentence: what this module does in the larger system.

**Who calls it**: Which module(s) call into this one, and when.
**Who consumes the output**: Which module(s) use this module's output.

**Why blast radius matters here**: [Optional — one sentence on what downstream
effects a bad change could have. Useful for modules with many consumers.]

## Current State

What this module does today, focused on the parts relevant to the change.

### Current Interface

```language
// The existing public functions/methods with their current signatures
function_name(params) -> ReturnType
```

### Current Behavior

Prose or numbered steps describing what the code does now. Focus on behavior
the change interacts with or must preserve. Skip internals that aren't affected.

### Current Gaps / Issues

What's wrong or missing that motivates this change. Link back to the context doc's
problem statement.

## Change Boundary

### What's Changing

- `function_name()` — [what's being added/modified and why]
- `new_function()` — [new function being added]
- `ClassName` — [what's being added/modified]

### What's NOT Changing

- `other_function()` — must continue to work as-is
- Public interface signatures — callers must not need modification
- [Existing behavior X] — must be preserved

### Existing Tests That Must Continue to Pass

- `tests/test_module.py::test_name` — [what it verifies]
- `tests/test_module.py::test_other` — [what it verifies]

## Spec

The implementation contract for the change. Exact signatures, typed, with behavior
described unambiguously. Written by walking the failing Test Gates above and specifying
exactly what makes each one pass.

### [Section: logical grouping of changes]

#### `function_or_method_name(params: Types) -> ReturnType`

Behavior description. What it does, step by step for non-trivial logic.

- **Edge case**: [boundary condition] → [specified behavior]
- **Error case**: [failure mode] → [specified behavior: retry, raise, return default]

[Repeat for each function/method being added or modified]

### Error Handling

For every new failure mode introduced by this change:
- What the fallback behavior is
- Whether to retry, skip, or raise
- What gets logged

## Success Criteria

Concrete test cases. Each criterion is one testable assertion, and indexes back to its
Test Gate above. **The `test_name`s here were written before `## Test Gates`; the setup→outcome
descriptions were filled in last.** Keep each name identical in both places — that string is the
only thing linking the index to its proof.

- **test_name**: Setup → expected outcome. (Gate: see Test Gates.)
- **test_other**: Setup → expected outcome. (Gate: see Test Gates.)

## Tasks

The execution checklist. Checkbox index, then one heading per atomic unit of work — this
is the LAST section of the spec, not a separate document. See "Tasks Template" below.
```

### Tasks Section Template

The final `## Tasks` section of the spec — not a separate file:

```markdown
## Tasks

- [ ] P1.01 — [one line]
- [ ] P1.02 — [one line]
- [ ] P1.03 — Run full test suite

[Any setup or context shared by several tasks goes here as prose, once.]

### P1.01 — [Short imperative title]

> **Depends on**: None

[Exactly what to implement or modify — self-contained, no need to re-read the
spec body. Include the relevant signature, behavior, and constraints inline.]

- Key detail or constraint
- Another detail

### P1.02 — [Short imperative title]

> **Depends on**: P1.01

...

### P1.03 — Run full test suite

> **Depends on**: all preceding tasks

Run `[test command] tests/test_module` — all Test Gates pass, and all existing tests still pass.
```

IDs stay stable when tasks are inserted — add `P1.02a`, never renumber, because commit messages and
review notes cite them.

## Section-by-Section Guidance

### Test Gates

This section exists to stop Success Criteria from being a paraphrase of the Implementation Contract written after the fact. A prose description like "retries succeed on transient errors" can be written by looking at the contract and restating it — it proves nothing. A test written and run *before* the contract exists can only be checked against real, current behavior.

**Concretely:**
0. First name every Success Criterion — the `test_name`s alone, nothing else. The gates are written against that list, so the list has to exist before them, even though the section it lives in comes later in the document.
1. For each name, write the actual test — real syntax, the project's real test framework/runner.
2. Run it against the code as it exists right now (before any change).
3. Record what actually happens: the exact error, the wrong return value, the exception raised, or "doesn't exist" if the target isn't there yet.
4. Count. N criteria must produce N gates; state the number at the top of the section so a reviewer can check it by eye.

**Bad** (description, not proof): "Verify create_charge retries on 429 and succeeds."

**Good** (actual test, run, failure shown):
```python
def test_retry_on_429(mock_stripe):
    mock_stripe.responses = [429, 429, 200]
    result = create_charge(Decimal("10.00"), "usd", "tok_test")
    assert result.status == "succeeded"
    assert mock_stripe.call_count == 3
# Run: pytest tests/test_gateway_client.py::test_retry_on_429
# Currently fails: PaymentError raised on first 429 — create_charge has no retry logic yet.
```

**Manual gates are allowed but must be named as manual.** If a criterion genuinely can't be automated (e.g. "the on-call dashboard shows the new alert"), write the exact steps a human runs to check it, and label the block `Manual — no automated gate`. Don't dress up an untestable criterion as a passing prose description; say plainly that no automated proof exists.

**Not every gate fails today — some are regression gates, and that's fine.** A criterion like "refund_charge still gets no Idempotency-Key header" may already hold against current code, just for the wrong reason (no header logic exists at all yet, not because the right logic chose not to add one). Write the test, run it, and say so plainly: `# Currently passes today (no logic exists to interfere) — kept as a gate to prove the NEW code preserves this on purpose.` The requirement is "run and reported honestly," not "must currently fail" — a gate that already passes for an accidental reason is still real information, and pretending it's a red-step failure when it isn't would be a fabricated result.

**⚠ A gate that fails today isn't automatically a real gate — check it can't fail (or pass) for the
wrong reason.** This runs in both directions and the wrong-reason-fail case is the more dangerous of
the two, because it looks exactly like a correct red step. Concretely: for a caching feature, a gate
shaped "assert N distinct keys → N DB calls" is satisfied trivially by an always-miss (uncached)
implementation — it will fail today for an unrelated reason if written slightly differently, or
worse, it can *pass* today by coincidence and be mistaken for a regression gate when it never actually
exercised the new behavior at all. The test for whether a gate is real: **does making it pass strictly
require the feature to exist**, or would a naive/degenerate implementation (no-op, always-miss,
first-thing-that-compiles) also satisfy it? If a degenerate implementation could pass the gate, the
gate proves nothing yet — tighten the assertion (e.g., assert that a *repeated* key does NOT re-hit
the dependency, which an uncached implementation structurally cannot satisfy) until only the real
feature can pass it. Found in practice on an in-memory LRU-cache spec: three of five gates initially
passed against the current no-cache code, not because caching preservation was correct, but because
the assertions never distinguished cached from uncached behavior in the first place.

**This section is written before the Implementation Contract, not after.** If writing a gate turns out to require knowledge of exactly how the fix will work internally, that's a sign the criterion is really an implementation detail, not a success criterion — narrow it to the observable behavior instead.

### Role in the System

This section tells the agent where the module sits in the architecture, so it understands the blast radius of its changes. An agent that doesn't know who calls a function might change its signature and break a caller three modules away.

The preamble pattern should vary by module type:

**Utility module** (pure functions, no state) — list callers and what they use each function for:

```markdown
## Role in the System

Pure validation and formatting functions used by multiple modules.

**Callers and what they do with the output**:
- `api_handler.py` — calls `validate_email()` and `validate_phone()` during request validation
- `export.py` — calls `format_currency()` and `format_date()` for report output
```

**Data model module** (type definitions) — table mapping types to creators and consumers:

```markdown
## Role in the System

Type contracts for structured data flowing between components.

| Type | Created by | Consumed by |
|------|-----------|-------------|
| `Order` | `api_handler.py` (from request) | `processor.py`, `store.py` |
| `Receipt` | `processor.py` (after pricing) | `store.py`, `notifier.py` |
```

**I/O module** (storage, API clients) — temporal flow:

```markdown
## Role in the System

All database access for order records. Only module that reads or writes the `orders` table.

**Who calls it and when**:
- `api_handler.py` (on request): calls `get_order()` to fetch existing orders
- `processor.py` (after pricing): calls `save_order()` to persist completed orders
- `export.py` (on demand): calls `list_orders()` for report generation
```

**Builder/transformer module** — input sources and output destination:

```markdown
## Role in the System

Builds the final invoice document from order data, pricing results, and customer details.

**Who calls it**: `processor.py` calls `build_invoice(order, pricing, customer)` once per completed order.
**Who consumes the output**: `notifier.py` attaches it to the confirmation email. `store.py` persists it.
```

**Config/foundation module** — who reads from it:

```markdown
## Role in the System

Foundational module — loaded once at startup, read by every other component.

**Key consumers**:
- `api_handler.py` reads `config.server.port` and `config.server.cors_origins`
- `processor.py` reads `config.pricing.tax_rate`
```

### Current State

This is the section that distinguishes targeted specs from greenfield specs. The agent needs to know what exists before it can modify it.

Include:
- **Current function signatures** for anything being modified — exact, copy-pasted from the code
- **Current behavior** for the specific flows being changed — not the entire module, just the parts the change touches
- **Current gaps or issues** that motivate the change — connects back to the context doc's problem statement

Don't include: full module internals, implementation details of functions not being changed, git history, commentary on code quality.

### Change Boundary

This is the drift-prevention mechanism. It draws a hard line around what the agent is allowed to touch.

Three parts:

**What's Changing** — every file, function, class, or type being added or modified, with a brief note on what the change is. This is the positive boundary.

**What's NOT Changing** — at minimum, every adjacent module and every public interface that must be preserved. This is the negative boundary. Be specific about *what* must be preserved: signatures, return types, exception types, side effects.

**Existing Tests That Must Pass** — by name. The agent runs these at the end to verify it hasn't broken anything.

Specificity matters:

**Too vague**: "Don't change the public API"
**Specific**: "`create_charge()`, `refund_charge()`, and `get_charge()` signatures must not change. Callers catch `PaymentError` — this exception type and its fields must be preserved."

**Too vague**: "Only modify gateway_client.py"
**Specific**: "Modify `gateway_client.py`. Do not modify `checkout_api.py`, `order_store.py`, or `logger.py`. Add new file `src/payments/retry.py` for retry logic if separating concerns."

### Spec (Implementation Contract)

The heart of the document. Standards:

**Function signatures have type annotations.** Exact signatures, not prose descriptions. `_request_with_retry(method: str, url: str, idempotency_key: str | None = None, **kwargs) -> requests.Response` not "a retry wrapper function."

**Behavior is described as steps, not intent.** For non-trivial logic, numbered steps or pseudocode. "Retry with exponential backoff" is too vague. "Attempt the request. If transient error, sleep for backoff[attempt_number] seconds and retry. Backoff schedule: [0.5, 1.0, 2.0]. After 4 total attempts, raise PaymentError" is specific.

**Edge cases are explicit.** Empty inputs, None/null values, boundary values, exactly-equal comparisons. For each: what the specified behavior is.

**Error handling specifies behavior, not intent.** "Handle errors gracefully" tells the agent nothing. "On connection error: treat as transient, retry. On HTTP 400: raise PaymentError immediately, do not retry. On HTTP 429: retry with backoff" is implementable.

**Modified functions distinguish new from preserved behavior.** "Replace direct `requests.post()` call with `_request_with_retry()`. All other behavior preserved: same parsing, same return type, same exception type." The agent needs to know what to leave alone.

**New parameters specify backward-compatible defaults.** If adding a parameter to an existing function, specify the default value that makes existing callers work without changes.

**Data formats include examples.** For any non-trivial input/output format — JSON shapes, log line formats, serialization — show a concrete example.

**Shared or persistent state gets an explicit concurrency decision.** If the change introduces or
touches state that outlives a single call — an in-memory counter, a cache, a cross-request
data structure, anything that isn't purely local to one function invocation — the contract states
outright whether concurrent access is in scope, and if not, says so as a decision, not a silent
omission. "Not addressed" and "explicitly out of scope, single-threaded assumption documented" read
identically to a reader unless the spec says which one it is.

**Too vague**: (concurrency not mentioned at all, despite a new `_RateLimiter` holding per-user state
across requests)
**Specific**: "Concurrency: this service is single-process, single-threaded per the existing
deployment model (see context doc). The rate-limiter's internal dict is not thread-safe and
that is acceptable under this constraint. If this changes, `_RateLimiter` needs a lock around
its read-modify-write section — out of scope for this change."

This was a real gap found by testing: a rate-limiting spec (in-memory per-user request counts,
no prior art in this reference's worked example) required a concurrency call that the retry-logic
worked example never surfaces, because retry logic has no state that outlives one call. Don't rely
on the worked example to remind you — check for persistent/shared state on every spec, independent
of whether the example below happens to have any.

### Success Criteria

Each criterion is one testable assertion. Format: **test_name**: setup → expected outcome. Each criterion must have a corresponding entry in Test Gates above — Success Criteria is the readable index, Test Gates is the proof. **Written in two passes**: the `test_name`s before the gates (they are what the gates are written against), the descriptions after the contract.

Good criteria are:
- **Concrete**: "Mock Stripe returning 429 twice then 200 → create_charge succeeds" not "retries work correctly"
- **Independent**: Each criterion can be verified without the others passing
- **Complete**: Cover happy path, error paths, edge cases, and preserved existing behavior

When a criterion naturally bundles multiple assertions, split it. "Round-trip save/load and missing record returns None" is two criteria — and two gates.

### Tasks

Generated as the **final `## Tasks` section of the spec document itself**, one heading per atomic
unit of work — **not** a `tasks/` directory of per-task files, and **not** a separate sibling
`tasks.md`. See `SKILL.md`'s "Default: tasks live INSIDE the spec". Principles:

**One unit of work per task.** One function, one type definition, one test. If the description uses
"and," split it into two.

**Too coarse**: "Add retry logic and update all three API methods"
**Right size**: "Implement `_request_with_retry()` with backoff schedule [0.5, 1.0, 2.0]"
**Also right**: "Modify `create_charge()` to use `_request_with_retry()` with UUID4 idempotency key"

**Dependency order.** Each task can be implemented without the tasks below it:
1. Constants and type definitions first
2. Internal helpers before the functions that call them
3. Public API modifications after their dependencies
4. Tests after all implementation
5. Verification last

**Self-contained descriptions.** The agent should not need to re-read the spec body to understand a task. Inline the key details:

**Bad**: "Implement `_is_transient` per spec"
**Good**: "Implement `_is_transient(status_code: int) -> bool` — return True for 429, 502, 503; False for everything else"

**Modification-framed.** Acknowledge existing code:

**Greenfield framing**: "Implement `create_charge(amount, currency, token) -> ChargeResult`"
**Targeted framing**: "Modify `create_charge()` to use `_request_with_retry()`. Generate UUID4 idempotency key before the request. Keep all existing response parsing and return logic unchanged."

**Verification is always last.** The final task runs the full test suite — new AND existing tests.
This is the gate: if it passes, the module is done.

**IDs.** Stable, sequential within the spec (`P1.01`, `P1.02`, …). Insert with a letter suffix
(`P1.02a`); **never renumber**, because commit messages and review notes cite these IDs. For
multi-spec changes, prefix with the spec's letter (`A-01`, `B-01`).

### Sizing

⚠ **Do not size a spec by task count, file count, or a guess at context/session capacity.** The unit
is **one coherent change** — see `SKILL.md`'s "Spec sizing: one coherent change, not a
session-capacity guess". A task count is a proxy that stops correlating with anything real as soon as
tasks differ in size, and a capacity guess is something an agent cannot reliably make about its own
future context usage.

The counts below are **descriptive** — what a spec of that complexity has tended to contain — not a
target or a limit, and not a splitting trigger by themselves.

| Change complexity | Typical implementation tasks | Typical test tasks |
|---|---|---|
| Bugfix (1–2 functions) | 2–4 | 2–3 |
| Feature in one module (3–5 functions) | 5–8 | 4–6 |
| Refactor (reshaping internals) | 8–12 | 6–8 |
| New integration (new module + touchpoints) | 10–16 | 8–12 |

**The real test**: could a fresh session, given nothing but this spec document, correctly pick up any
one task in it without needing something an earlier task already established (a file already read, a
design decision already made, a fixture already built)? If a sub-part passes that test independently,
it's a separate coherent change — split it into its own spec. If it fails — the classic tell is
catching yourself writing a resume/handoff procedure into the spec — it belongs in this one.

⚠ **Do not use "what must share context" to justify a spec per task.** Every single task trivially
passes a "does this need to share context with anything else" test in isolation; splitting on that
alone recreates the per-task-file treadmill this methodology already reversed once (see the
methodology lock in `SKILL.md`). The floor is **one coherent change** — the thing the context doc
already describes — and splitting only happens *within* that floor, never below the level of "the
smallest change a human would recognize as one unit of work."

## Quality Checklist

### Test Gates (REQUIRED)

- [ ] Spec has a `## Test Gates` section immediately after `## Summary`, before `## Spec`
- [ ] Every Success Criterion has a corresponding gate here — real test code, not prose description
- [ ] Each gate was actually run against the CURRENT code and the real result is shown (error/wrong value/exception, or an honestly-labeled already-passing regression gate), not just asserted
- [ ] Each gate's assertion strictly requires the new feature to exist to pass — a degenerate/no-op/always-miss implementation could not also satisfy it (checked both for gates that fail today AND ones that already pass)
- [ ] Manual (non-automatable) gates are explicitly labeled "Manual — no automated gate," not disguised as passing prose
- [ ] Test Gates were written and run BEFORE the Implementation Contract was drafted
- [ ] The Success Criteria **names** were written before the gates, and the counts match — N criteria, N gates. This is the one place authoring order runs against document order

### Preamble

- [ ] Role in the System names specific callers and consumers (not "various modules")
- [ ] Current State includes actual function signatures from the existing code
- [ ] Current behavior describes the specific flows being changed
- [ ] Current gaps link to the context doc's problem statement

### Change Boundary

- [ ] Every file being modified is listed by name
- [ ] Adjacent files NOT being modified are listed
- [ ] Preserved behavior is specific (signatures, return types, exceptions)
- [ ] Existing tests that must pass are listed by name
- [ ] An agent reading only this section knows exactly what it can and cannot touch

### Implementation Contract

- [ ] Function signatures have type annotations
- [ ] Non-trivial behavior described as numbered steps or pseudocode
- [ ] Edge cases are explicit with specified behavior
- [ ] Error handling specifies behavior (retry/raise/skip), not intent
- [ ] Modified functions distinguish new behavior from preserved behavior
- [ ] New parameters have backward-compatible defaults
- [ ] Data formats have concrete examples where non-trivial
- [ ] If the change introduces or touches state that outlives one call, concurrency is an explicit stated decision (addressed or deliberately out of scope) — not silently unaddressed

### Success Criteria

- [ ] Each criterion is one testable assertion
- [ ] Criteria cover happy path, error paths, and edge cases
- [ ] Criteria cover preserved existing behavior (not just new behavior)
- [ ] Each criterion has a corresponding Test Gate and maps to one or more tasks

### Summary (REQUIRED)

- [ ] Spec opens with `## Summary` before any technical content
- [ ] The **Approach** line names the solution *shape* (agent judgment vs deterministic automation; tooling built vs source edited)
- [ ] Premise independently verified against SOURCE, not against another document
- [ ] User has **explicitly endorsed the Approach** — not inferred from silence — before Test Gates or Tasks were written

### Tasks

- [ ] Tasks live in the spec's own final `## Tasks` section — not a `tasks/` directory, not a separate sibling `tasks.md`
- [ ] Checkbox index at the top of the Tasks section; one heading per task with a stable ID
- [ ] One unit of work per task
- [ ] Dependency order (types → helpers → public API → tests wired from Test Gates → verification)
- [ ] Spec scope is one coherent change; no sub-part fragmented below "the smallest unit a human would recognize as one change"
- [ ] No per-task progress-log/state fields (that state belongs in git)
- [ ] Self-contained descriptions (no "per spec" references)
- [ ] Modification-framed where modifying existing code
- [ ] Verification task runs both the Test Gates and existing tests
- [ ] Total task count is proportional to change size (see sizing table)

## Example: Complete Targeted Spec

```markdown
# Spec: Payment Gateway Client Retry Logic (`src/payments/gateway_client.py`)

## Summary

**What this does:** Makes checkout retry Stripe API calls that fail for temporary reasons,
instead of failing the whole checkout immediately.
**Why now:** ~40 checkout failures/day are transient Stripe errors that would succeed on retry.
**Approach:** Source edited directly — deterministic retry/backoff logic added inside
`gateway_client.py`. No new service, no external retry library, no agent judgment per call site.
**What it does NOT do:** Does not change `checkout_api.py`'s error handling, does not add
circuit-breaking, does not change the public signatures of any of the three functions.
**Cost:** One coherent change, entirely within `gateway_client.py` and its test file.

<!-- User endorsed Approach here before Test Gates were written. -->

## Test Gates

Nine gates, one per Success Criterion below. All run against `gateway_client.py` as it exists
today (no retry logic) via `pytest tests/test_gateway_client.py -v`.

```python
def test_retry_on_429(mock_stripe):
    mock_stripe.responses = [429, 429, 200]
    result = create_charge(Decimal("10.00"), "usd", "tok_test")
    assert result.status == "succeeded"
    assert mock_stripe.call_count == 3
# Currently fails: PaymentError raised on first 429 — no retry logic exists yet.

def test_retry_on_502(mock_stripe):
    mock_stripe.responses = [502, 200]
    result = refund_charge("ch_test123")
    assert result.status == "succeeded"
    assert mock_stripe.call_count == 2
# Currently fails: PaymentError raised on first 502.

def test_no_retry_on_400(mock_stripe):
    mock_stripe.responses = [400]
    with pytest.raises(PaymentError):
        create_charge(Decimal("10.00"), "usd", "tok_bad")
    assert mock_stripe.call_count == 1
# Currently passes today (no retry logic means everything is already "no retry") —
# kept as a gate to prove the NEW retry logic doesn't retry non-transient errors either.

def test_retry_exhausted(mock_stripe):
    mock_stripe.responses = [503, 503, 503, 503]
    with pytest.raises(PaymentError) as exc:
        create_charge(Decimal("10.00"), "usd", "tok_test")
    assert exc.value.status_code == 503
    assert mock_stripe.call_count == 4
# Currently fails: only 1 call made, PaymentError raised immediately on first 503.

def test_idempotency_key_sent(mock_stripe):
    mock_stripe.responses = [200]
    create_charge(Decimal("10.00"), "usd", "tok_test")
    assert "Idempotency-Key" in mock_stripe.last_request.headers
# Currently fails: no Idempotency-Key header attribute exists on the request at all.

def test_idempotency_key_stable(mock_stripe):
    mock_stripe.responses = [429, 200]
    create_charge(Decimal("10.00"), "usd", "tok_test")
    keys = [r.headers.get("Idempotency-Key") for r in mock_stripe.all_requests]
    assert keys[0] == keys[1]
# Currently fails: no retry means only one request is ever made; concept doesn't apply yet.

def test_no_idempotency_on_refund(mock_stripe):
    mock_stripe.responses = [200]
    refund_charge("ch_test123")
    assert "Idempotency-Key" not in mock_stripe.last_request.headers
# Currently passes today (no headers of any kind are added) — kept as a gate to prove the
# NEW code doesn't add one where it shouldn't.

def test_connection_error_retried(mock_stripe):
    mock_stripe.side_effects = [ConnectionError(), MockResponse(200)]
    result = get_charge("ch_test123")
    assert result.status == "succeeded"
# Currently fails: ConnectionError propagates uncaught — ends in an unhandled exception, not PaymentError.

def test_backoff_timing(mock_stripe, mock_sleep):
    mock_stripe.responses = [429, 429, 429, 200]
    create_charge(Decimal("10.00"), "usd", "tok_test")
    assert mock_sleep.call_args_list == [call(0.5), call(1.0), call(2.0)]
# Currently fails: time.sleep is never called — no backoff exists.
```

## Role in the System

Wraps all Stripe API calls. Only module in the system that makes HTTP requests to Stripe.

**Who calls it**: `checkout_api.py` calls `create_charge()`, `refund_charge()`,
and `get_charge()` during checkout and post-checkout flows.
**Who consumes the output**: `checkout_api.py` uses `ChargeResult`/`RefundResult`
to determine checkout success/failure and update order state via `order_store`.

**Why blast radius matters**: Every payment in the system flows through this module.
A regression here means failed checkouts or double charges.

## Current State

### Current Interface

```python
def create_charge(amount: Decimal, currency: str, token: str) -> ChargeResult: ...
def refund_charge(charge_id: str) -> RefundResult: ...
def get_charge(charge_id: str) -> ChargeResult: ...
```

All three raise `PaymentError` on any failure. No retry logic. No distinction
between transient and permanent errors. Raw `requests.RequestException` is caught
and wrapped in `PaymentError`.

### Current Behavior

Each function builds a request, calls `requests.post()`/`requests.get()` to
Stripe's API, parses the JSON response into a result dataclass, and returns it.
On any HTTP error or connection failure, raises `PaymentError(message, status_code)`.

### Current Gaps

Transient failures (429, 502, 503) are treated the same as permanent failures.
~40 checkout failures per day in production are caused by transient Stripe errors
that would succeed on retry.

## Change Boundary

### What's Changing

- `gateway_client.py` — adding internal retry logic to all three public functions
- `gateway_client.py` — adding `_is_transient()` helper to classify HTTP errors
- `gateway_client.py` — adding `_request_with_retry()` internal method
- `create_charge()` — adding idempotency key generation for safe retries

### What's NOT Changing

- Public signatures of `create_charge()`, `refund_charge()`, `get_charge()`
- `PaymentError` exception class and its fields (`message`, `status_code`)
- `checkout_api.py` — no modifications
- `order_store.py` — no modifications
- `logger.py` — no modifications (using existing `logger.warning()` for retry logging)

### Existing Tests That Must Continue to Pass

- `test_create_charge_success` — successful charge returns ChargeResult
- `test_create_charge_invalid_token` — invalid token raises PaymentError
- `test_refund_success` — successful refund returns RefundResult
- `test_get_charge_not_found` — missing charge raises PaymentError with 404

## Spec

### Transient Error Classification

#### `_is_transient(status_code: int) -> bool`

Returns True for status codes that are safe to retry: 429, 502, 503.
All other status codes return False. Connection errors (no status code)
are considered transient — handled by the caller catching `ConnectionError`.

### Retry Logic

#### `_request_with_retry(method: str, url: str, idempotency_key: str | None = None, **kwargs) -> requests.Response`

Wraps `requests.request()` with retry logic:
1. Attempt the request
2. If successful (2xx), return the response
3. If transient error, wait and retry
4. Backoff schedule: 0.5s, 1s, 2s (3 retries max, 4 attempts total)
5. If `idempotency_key` is provided, include as `Idempotency-Key` header
6. Log each retry: `logger.warning(f"Retry {attempt}/{max} for {method} {url}: {status_code}")`
7. After all retries exhausted, raise `PaymentError` with the last error's status code

- **Edge case**: Connection error (no response) → treat as transient, retry
- **Edge case**: Timeout → treat as transient, retry
- **Cap**: Total retry duration must not exceed 30 seconds (enforced by summing backoff: 0.5 + 1.0 + 2.0 = 3.5s worst case)

### Modified Public Functions

#### `create_charge(amount, currency, token)` — modified

Replace direct `requests.post()` call with `_request_with_retry()`.
Generate a UUID4 idempotency key and pass it to `_request_with_retry()`.
All other behavior preserved: same parsing, same return type, same exception type.

#### `refund_charge(charge_id)` — modified

Replace direct `requests.post()` call with `_request_with_retry()`.
No idempotency key needed (Stripe refunds are idempotent).

#### `get_charge(charge_id)` — modified

Replace direct `requests.get()` call with `_request_with_retry()`.
No idempotency key needed (GET is inherently idempotent).

### Error Handling

- Non-transient errors (400, 401, 404, etc.) raise `PaymentError` immediately, no retry
- Transient errors raise `PaymentError` only after all retries exhausted
- The `PaymentError` from an exhausted retry carries the last attempt's status code
- Every retry attempt logged at WARNING level

## Success Criteria

- **test_retry_on_429**: Mock Stripe returning 429 twice then 200 → create_charge succeeds (Gate: see Test Gates)
- **test_retry_on_502**: Mock Stripe returning 502 then 200 → refund_charge succeeds (Gate: see Test Gates)
- **test_no_retry_on_400**: Mock Stripe returning 400 → PaymentError raised immediately, 1 request made (Gate: see Test Gates)
- **test_retry_exhausted**: Mock 503 for all attempts → PaymentError after 4 total attempts (Gate: see Test Gates)
- **test_idempotency_key_sent**: Verify `Idempotency-Key` header present on create_charge (Gate: see Test Gates)
- **test_idempotency_key_stable**: Same key used across all retry attempts of one create_charge call (Gate: see Test Gates)
- **test_no_idempotency_on_refund**: No `Idempotency-Key` header on refund_charge (Gate: see Test Gates)
- **test_connection_error_retried**: Mock ConnectionError then success → function succeeds (Gate: see Test Gates)
- **test_backoff_timing**: Verify sleep calls are approximately 0.5s, 1.0s, 2.0s (Gate: see Test Gates)

## Tasks

- [ ] G.01 — Implement `_is_transient()`
- [ ] G.02 — Implement `_request_with_retry()`
- [ ] G.03 — Modify `create_charge()` to use retry + idempotency key
- [ ] G.04 — Modify `refund_charge()` to use retry
- [ ] G.05 — Modify `get_charge()` to use retry
- [ ] G.06 — Wire in `test_is_transient_classification` (from Test Gates)
- [ ] G.07 — Wire in `test_retry_on_429` / `test_retry_on_502` (from Test Gates)
- [ ] G.08 — Wire in `test_no_retry_on_400` (from Test Gates)
- [ ] G.09 — Wire in `test_retry_exhausted` (from Test Gates)
- [ ] G.10 — Wire in `test_idempotency_key_sent` / `test_idempotency_key_stable` (from Test Gates)
- [ ] G.11 — Wire in `test_no_idempotency_on_refund` (from Test Gates)
- [ ] G.12 — Wire in `test_connection_error_retried` (from Test Gates)
- [ ] G.13 — Wire in `test_backoff_timing` (from Test Gates)
- [ ] G.14 — Run full test suite

### G.01 — Implement `_is_transient()`

> **Depends on**: None

Implement `_is_transient(status_code: int) -> bool` — return True for 429, 502, 503; False for
everything else.

### G.02 — Implement `_request_with_retry()`

> **Depends on**: G.01

Implement `_request_with_retry(method: str, url: str, idempotency_key: str | None = None, **kwargs) -> requests.Response`:

- Wrap `requests.request()` with a retry loop
- Backoff schedule: [0.5, 1.0, 2.0] seconds
- On transient error (per `_is_transient`) or `ConnectionError`: `time.sleep(backoff)` and retry
- On non-transient error: raise `PaymentError` immediately
- On success: return response
- After retries exhausted: raise `PaymentError` with the last status code
- Log each retry at WARNING: `f"Retry {attempt}/{max} for {method} {url}: {status_code}"`
- If `idempotency_key` is provided, add it as the `Idempotency-Key` header

### G.03 — Modify `create_charge()` to use retry + idempotency key

> **Depends on**: G.02

Replace the direct `requests.post()` call with `_request_with_retry()`. Generate a UUID4
idempotency key before the request and pass it through. All other behavior preserved: same
parsing, same return type, same exception type.

### G.06 — Wire in `test_is_transient_classification` (from Test Gates)

> **Depends on**: G.01

Copy the `_is_transient` gate from the Test Gates section above into
`tests/test_gateway_client.py` as a new test function. It should now pass.

*(G.04–G.05, G.07–G.13 follow the same shape — modify one function per implementation task,
wire in one already-written gate per test task — omitted here for brevity.)*

### G.14 — Run full test suite

> **Depends on**: all preceding tasks

Run `pytest tests/test_gateway_client.py -v` — all Test Gates now pass, and all pre-existing
tests listed in Change Boundary still pass.
```

That's the complete spec: one document, Summary through Tasks, nothing generated separately.

## Multi-Spec Changes

When a change is not one coherent change — it fails the fresh-session separability test from Sizing above, e.g. it truly spans multiple modules with no shared fixtures or decisions — write one spec per coherent part. Each spec is fully self-contained, tasks included; there is no shared `tasks.md` or `tasks/` directory to coordinate.

**Two different reasons a change ends up as multiple specs — and they get different treatment below:**
1. **The parts interact** — Spec A changes an interface Spec B depends on. This is the case Numbering, Cross-Spec Dependencies, and Interface Seams below are written for.
2. **The parts don't interact at all** — they were only ever bundled by ticket/sprint, not by the codebase (e.g. unrelated features in unrelated modules with zero shared file, fixture, or interface). Numbering is still useful for unambiguous IDs, but Cross-Spec Dependencies and Interface Seams will be **legitimately empty** for this case — that's the correct outcome, not a sign something's missing. Don't invent a dependency or shared interface to make those sections feel populated; state plainly that there is none.

### Numbering

Prefix task IDs with a letter per spec to keep cross-references unambiguous:
- Spec A (`gateway_client`): `A-01`, `A-02`, `A-03` — in the Tasks section of `specs/gateway_client.md`
- Spec B (`checkout_api`): `B-01`, `B-02`, `B-03` — in the Tasks section of `specs/checkout_api.md`

### Cross-Spec Dependencies

State them explicitly in the `**Depends on**` line of each affected task:

```markdown
> **Depends on**: Spec A (gateway_client) tasks A-01–A-05 must complete before
> this task, because checkout_api's test mocks depend on the new retry behavior.
```

### Interface Seams

If Spec A changes an interface that Spec B calls, BOTH specs must describe the interface. Spec A defines it; Spec B describes it as external input with the relevant details inlined. Never write "see Spec A for details" — each spec must be implementable on its own.
