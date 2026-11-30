---
name: targeted-sdd
description: "Use this skill when the user has a targeted change, feature addition, bugfix, or refactor to make in an existing codebase — work that is well-defined and bounded. Triggers include: 'I need to add X to my system', 'help me plan this change', 'I need to refactor this module', 'how should I approach this fix', or any request to plan implementation work that involves modifying an existing system. Also use when the user has a design doc or problem description for a bounded piece of work and wants to prepare it for agent-driven implementation. If the work involves multiple phases, new system architecture, or building a new system from scratch, use the full spec-driven-dev skill instead."
---

# Targeted Spec-Driven Development

Write a precise specification *before* touching code, then let agents execute against it. Front-load decision-making and review into the spec phase so the implementing agent works mechanically rather than making design choices on the fly.

This methodology is for **bounded changes to existing systems**: a feature addition, a refactor, a bugfix, a new integration. The system may be large and complex, but the *scope of the change* is well-defined.

> **⚠ Methodology lock — do not silently change:**
> **REVERSED TWICE, by the skill's author, each time on evidence.**
>
> **First reversal:** per-task files (a `tasks/` directory, one file per task) were
> reversed to a single `tasks.md` per spec, after the per-file convention was
> measured in production on a real migration and found to manufacture
> bookkeeping overhead: **56 progress-tracking commits against 51 delivery
> commits**, and one phase with a `feat`/`test`/`docs` ratio of 11 / 14 / **14**.
> 206 task files across six specs also proved unreviewable by a human, which is
> how a spec set with a **false premise** passed nine review passes.
>
> **Second reversal:** `tasks.md` as a *separate file* is reversed again — tasks are
> now a section **inside the spec document itself**. A baseline run on the prior
> wording confirmed the split was still live: a fresh agent produced
> `spec.md` + `tasks.md` as two files, quoting the old rule verbatim. One spec,
> one file: Summary → Test Gates → Role/Current State → Change Boundary →
> Implementation Contract → **Tasks**. Same-session reasoning still applies —
> this isn't a return to per-task files, it's collapsing the *last* remaining
> split.
>
> Same date, two further changes:
> - **Spec scope is no longer sized by session/batch capacity.** The unit is
>   **one coherent change** (the thing the context doc already describes) —
>   never fragmented down to single-task specs. Split *within* that only when a
>   part is genuinely separably-executable (see Sizing below); tasks inside stay
>   atomic and individually gate-able regardless.
> - **Every spec now opens (after the Summary) with Test Gates**: the actual
>   failing tests/assertions for the Success Criteria, written and confirmed
>   failing against current code, **before** the Implementation Contract is
>   drafted. This is TDD's red step promoted into the spec artifact, not a
>   post-hoc description of what tests will eventually check.
>
> If tempted to restore a separate `tasks.md`, size by session capacity, or write
> the contract before the test gates, STOP and ask the user to confirm — and
> bring evidence, because both prior reversals had some.

## The Pipeline

```
context doc ──→ change-scoped spec(s) ──→ implementation
     │                │
     │                ├─ Summary (REQUIRED)
     │                ├─ Test Gates (REQUIRED, written FIRST — failing now)
     │                ├─ Role in the System
     │                ├─ Current State
     │                ├─ Change Boundary
     │                ├─ Implementation contract
     │                │  (function sigs, behavior, errors)
     │                └─ Tasks (checkbox index + one `##` section each)
     │
     └─ Problem statement, relevant architecture, constraints
```

Two artifacts, built in order:

1. **Context document** — The problem, the relevant existing architecture, constraints, and what "done" looks like. This is the implementing agent's orientation material. It answers: *what's the situation?*
2. **Change-scoped spec(s)** — One per coherent change. Each spec is a single self-contained document: executive summary, failing test gates, implementation contract, and the task checklist derived from it. It answers: *what exactly do we change, what proves it's done, and in what order do we do it?*

The context doc is background. The spec — summary through tasks — is the whole implementation contract in one file. **When a task and the contract above it conflict, the contract wins; if the contract and a test gate conflict, the test gate wins** (it was verified against real behavior; prose can be wrong).

### Default: tasks live INSIDE the spec, not in a separate file

**The spec document ends with a `## Tasks` section: a checkbox index, then one `##`-under-`##` (i.e. `###`) per task.** Do not create a separate `tasks.md`, and do not create a `tasks/` directory of individual per-task files.

**Why one file, not two, not many** (learned the hard way — see the failure mode below):
- **Per-task files manufacture bookkeeping.** Each file becomes a commit boundary, each boundary
  invites a progress-tracking commit, and the ratio inverts: one real project ended with **56
  session-state bookkeeping commits against 51 delivery commits**, and a phase whose `feat`/`test`/
  `docs` split was 11 / 14 / **14**. The treadmill is a property of the file layout, not the work.
- **A separate `tasks.md` still manufactures a seam.** The first reversal's fix collapsed N task files to
  1, but a baseline test of that wording still produced two files (`spec.md` + `tasks.md`) — the
  agent quoted the rule and followed it literally. Two files is still two things that can drift out
  of sync (a task's "self-contained" retelling of the contract vs. the contract itself), two reads
  instead of one, and a spec that can be "reviewed and endorsed" without its own execution plan ever
  being read in the same sitting.
- **Reviewability.** A reviewer judging whether the plan is *right* wants the whole thing — premise,
  proof it's needed, contract, and steps — on one page. 206 task files across six specs was not
  reviewable by a human in practice, which is exactly how a spec set with a false premise passed nine
  review passes.
- **Cross-task context stays visible.** Shared fixtures, ordering constraints, and "don't do X until
  Y" read naturally as prose between sections and get lost when split across files.

Keep tasks individually addressable *within* the spec: stable IDs (`P2.07`), one heading each, and a
checkbox list at the top of the Tasks section as the index.

## Language Adaptation

The reference files use Python examples because they read clearly. The methodology is language-agnostic. When generating specs and tasks for a project, adapt to the project's language and ecosystem:

- **File paths and extensions**: `src/payments/gateway.ts`, `pkg/handler/handler.go`, `src/payments/retry.rs`
- **Type syntax**: Use the language's native type system in function signatures
- **Test commands**: `npm test`, `go test ./...`, `cargo test`, `pytest` — use whatever the project uses
- **Module structure**: Packages, crates, namespaces — match the language's idiom
- **Naming conventions**: `camelCase`, `snake_case`, `PascalCase` — match the project's style

The level of specificity shown in the examples is what matters, not the syntax. A Go task should be just as precise as a Python one: `Modify HandlePayment to accept retryConfig RetryConfig parameter` not `Add retry support to the handler`.

## Step 1: Assess What Exists

Before generating anything, understand the situation:

**User has a clear problem statement + knows the codebase?** → Help them write the context doc (or validate what they have), then write specs.

**User has a vague goal?** → Help them sharpen it. Key questions: What's the current behavior? What should the new behavior be? What are the constraints? What existing code is involved?

**User already has a plan or spec?** → Review against the quality criteria in `references/targeted-spec.md`, then fill gaps.

## Step 2: Write the Context Document

The context doc frames the problem and gives the implementing agent enough architectural understanding to work safely — especially important in large, complex systems where a change to one module can propagate.

Read `references/context-doc.md` for the full template. Key principles:

- **Problem-first**: Lead with what's wrong or missing, not system architecture. Architecture is supporting context.
- **Relevant architecture only**: Include the parts of the system the change interacts with. A 50-service diagram is noise if the change touches 2 services.
- **Existing behavior is explicit**: Describe what the code does today, not just what it should do after. The agent needs a baseline.
- **Adjacent modules documented**: Modules that interact with the changed code but are NOT changing need their interface contracts listed. This is how the agent knows what it must preserve.
- **Constraints up front**: Performance, backward compatibility, migration concerns, API contracts that can't change — anything that restricts the solution space.

### Sizing

The context doc is proportional to **blast radius**, not system size:

| Change scope | Context doc size |
|---|---|
| Single function bugfix | Half a page |
| Feature in one module | 1–2 pages |
| Cross-cutting change (2–3 modules) | 2–4 pages |
| New integration / new module | 3–5 pages |

### Spec sizing: one coherent change, not a session-capacity guess

**A spec's scope is one coherent change — the thing the context doc already describes.** That is
both the floor and the default. Do **not** size a spec by number of tasks, number of files, lines of
code, or a guess at how much of a session's context budget it will consume — an agent cannot reliably
estimate its own future context usage, and a rule that asks it to try just gets rationalized away
under time pressure.

**Never fragment a coherent change down to one spec per task.** A single task is trivially
"separable" from everything else by definition, so a rule that only asks "what must share context"
degenerates to a spec-per-task — reinventing the per-task-file treadmill this methodology already
paid to discover and reverse (see the lock above). The floor exists precisely to block that
degenerate reading.

**Split *within* a coherent change only when a part fails the fresh-session test:** could a session
with *nothing but the spec document* (no memory of the session that wrote it) pick up that part and
execute it correctly? If yes for a sub-part — because it doesn't need any file already read, any
design call already made, or any fixture/intermediate state already built by the rest of the
change — it belongs in its own spec, even though the whole thing would technically still fit in one
session. If no — executing it requires re-deriving something the earlier tasks already established —
it stays in this spec.

**Signals a "coherent change" is actually two:**
- It spans work whose *shape* changes (build a library, then run a pipeline, then author prose) —
  those need different context loaded and don't share a fresh-session dependency.
- Two parts touch different modules with no shared fixture, decision, or interface between them —
  they'd pass the fresh-session test independently.
- You catch yourself writing a resume/handoff procedure into the spec. That is the tell: it means you
  already expect execution to not finish in one pass, which means the parts weren't coherent to begin
  with.

**Signals you've over-split:** two "specs" share one context doc, one set of fixtures, and neither
would pass the fresh-session test independently (each depends on state the other built) — merge them.

Regardless of spec scope, **tasks inside the spec stay atomic and individually gate-able** — one
function, one type, or one test per task (see Tasks below). Coarse-grained specs do not license
coarse-grained tasks.

⚠ **Sizing the spec is not the same as sizing for the reviewer.** The user still has to be able to
endorse the direction in a minute — that is what the executive summary is for (below).

## Step 3: Write Change-Scoped Specs

One spec per coherent change (see Sizing above) — not one per module by default; a coherent change
may touch more than one module, and a large module may warrant more than one coherent change. Each
spec is self-contained: an agent implements the change by reading only the context doc and that one
spec, start to finish, tasks included.

Read `references/targeted-spec.md` for the full template and quality criteria. Key principles:

### REQUIRED: the executive summary comes first

**Every spec opens with a human-readable executive summary, before the preamble and before any
technical content.** It is written for the user — someone who is working on several things at once,
has not read the spec, and needs to endorse or reject the *direction* in under a minute.

**Required shape — 5 bullets or fewer, plain English, no jargon:**

```markdown
## Summary

**What this does:** one sentence a non-author understands.
**Why now:** the cost of not doing it.
**Approach:** the *shape* of the solution — agent judgment per site, or deterministic
  automation? tooling built, or source edited directly? Name it explicitly.
**What it does NOT do:** the nearby things a reader will assume are included.
**Cost:** the scope of one coherent change (see sizing), plus anything it blocks.
```

**Why this is mandatory.** A spec review checks whether a spec is *well-formed* — internally
consistent, complete, testable. It does **not** check whether the premise is *true*. A real spec set
in this codebase passed **nine review passes** and 33 executed tasks while resting on a false
premise: it assumed data had to be reconstructed by tooling when that data was in fact directly
readable, and the user's actual intention was for an agent to exercise judgment per site rather than
for automation to do it deterministically. The user later named the root cause precisely: *"I didn't
convey my intention… I didn't review the specs manually — that was the root problem."*

An executive summary is the cheapest possible fix. It puts the premise and the solution-shape on one
screen, where a busy user can reject it in a minute instead of discovering it 33 tasks later.

**The Approach line is the load-bearing one.** It is where a wrong premise becomes visible. Be blunt
and specific — "a script derives X from Y" versus "an agent reads Y and judges each site" are
different projects, and the user must be able to tell which one they are approving.

⚠ **Get explicit endorsement of the summary before writing the Test Gates or task 1.** Not "does this
look well-formed?" but *"is this the shape of solution you want?"* Ask; do not infer approval from
silence.

### REQUIRED: Test Gates — written and failing, before the Implementation Contract

**Immediately after the endorsed Summary, and before a single line of the Implementation Contract is
drafted, the spec contains the actual test code (or, for non-code artifacts, the actual concrete
verification procedure) for every Success Criterion — run against the CURRENT code, confirmed
failing.** This is the red step of TDD, but promoted from "something the implementing agent does
later" into an artifact of the spec itself.

**Why this has to come first, not last.** A baseline run of this skill (wording from before the second reversal)
showed the failure mode directly: Success Criteria were written as prose *descriptions* of tests
("Mock Stripe returning 429 twice then 200 → create_charge succeeds"), positioned *after* the full
Implementation Contract, and never executed — description, not proof, and derived from the contract
rather than the other way around. A description written after the contract tends to describe what the
contract *does*, which is a tautology dressed as verification. A test written and run against current
code, before the contract exists, can only describe what's *observably wrong or missing* — which is
the actual point of the gate.

**The criteria are named before the gates.** A gate is written *for* a Success Criterion, so the
criteria must exist before the gates do: write every criterion's `test_name` first — names only —
then one gate per name, then the Implementation Contract, then fill in the criteria's descriptions.
`## Success Criteria` still sits near the end of the spec because that is where a reader wants it,
after the contract it summarises; it is written near the beginning because that is what makes "one
gate per criterion" a countable claim rather than a hope. **This is the only place in the spec where
authoring order runs against document order** — so it is stated outright rather than left to be
inferred from "for every Success Criterion below", which reads as though the criteria already exist.

**What goes in this section:**
- The runnable test file(s)/function(s) — real syntax for the project's actual test framework, not
  pseudocode — asserting the behavior each Success Criterion demands.
- Confirmation of what each one **actually does today** against the code as it stands, with the real
  output shown (error message, wrong return value, exception type) — not asserted, shown. Most will
  fail; a regression-style criterion (preserving accidental-today, intentional-after behavior) may
  already pass — say so plainly rather than forcing a "failing" label onto it.
- If a criterion can't be expressed as an automated test (a manual verification step, an operational
  check), it still gets a concrete, executable-by-a-human procedure here, and it's named as manual
  explicitly — "no automated gate exists for this" is a fact worth stating, not something to paper
  over with prose.
- **Each gate must be checked for coincidence in both directions**, not just run once and recorded.
  A gate that fails today isn't automatically real — a naive/degenerate implementation (no-op,
  always-miss, first-thing-that-compiles) might also fail it for an unrelated reason, or might
  accidentally *pass* it without the feature existing at all (found in practice: an LRU-cache spec
  where 3 of 5 gates initially passed against the no-cache code, because the assertions never
  actually distinguished cached from uncached behavior). The check: would a degenerate implementation
  also satisfy this assertion? If yes, tighten it until only the real feature can pass.

**What this is not:** it is not the Success Criteria list restated. Success Criteria (later in the
spec) stay as the human-readable index of *what* must hold; Test Gates is *where the proof lives* —
the actual assertions, and honest evidence of what they do against current code. Cross-reference by
name.

⚠ **Do not draft the Implementation Contract until every gate is written and run.** Writing the gate
first is what keeps the contract honest: the contract exists to make these specific, already-written
assertions pass — not the reverse. ("Run," not "confirmed failing" — a legitimate regression gate may
already pass; see above.)

### The Preamble: System Role + Current State

Every spec opens with a preamble that covers two things:

**Role in the System** — Where this module sits in the architecture. Who calls it, who consumes its output. This gives the agent blast-radius awareness, which is critical in large systems. An agent that doesn't know `checkout_api.py` calls `gateway_client.create_charge()` might change the return type and break checkout.

The preamble pattern varies by module type:

- **Utility modules**: List callers and what they use each function for
- **Data models**: Table mapping each type to its creator and consumer
- **I/O modules**: Temporal flow — who calls what at startup vs at request time
- **Builder/transformer modules**: Input sources and output destination

**Current State** — What the module does today, focused on the parts relevant to the change. Current function signatures (exact, from the code), current behavior of the flows being changed, and what's wrong or missing. The agent needs this to *modify* rather than *rebuild*.

### The Change Boundary

Every targeted spec includes a change boundary that explicitly states:

- **What files/functions are being modified** — listed by name
- **What files/functions are NOT being modified** — at minimum, adjacent modules
- **What existing behavior must be preserved** — specific: signatures, return types, exceptions, side effects
- **What existing tests must continue to pass** — listed by name

This prevents agent drift. Without it, an agent may refactor adjacent code, "improve" interfaces it shouldn't touch, or break existing behavior it didn't know was intentional.

The boundary must be specific:

**Too vague**: "Don't change the public API"
**Specific**: "`create_charge()`, `refund_charge()`, and `get_charge()` signatures must not change. Callers catch `PaymentError` — this exception type and its fields must be preserved."

### The Implementation Contract

The spec body contains exact function signatures with type annotations, behavior descriptions (numbered steps for non-trivial logic), data formats with examples, error handling for every failure mode, and edge cases explicitly called out. Every clause here exists to make a specific, already-written Test Gate pass — write the contract by walking the failing gates, not the other way around.

Key standards:
- Every public function/method being added or modified is specified
- Modified functions clearly distinguish new behavior from preserved behavior
- New parameters specify defaults that preserve backward compatibility
- Error handling specifies *behavior* ("retry 3 times then raise"), not intent ("handle errors gracefully")
- If the change introduces or touches state that outlives one call (a cache, a counter, anything
  shared across requests), concurrency is an explicit stated decision — addressed, or deliberately
  out of scope with a reason — never silently unaddressed. A worked example with no persistent state
  will never remind you to check this; check anyway.

### Tasks (final section of the spec — not a separate file)

Once the Test Gates and Implementation Contract are written, close the spec with a `## Tasks` section: a checkbox index, then one heading per atomic unit of work. **This is a section of the spec document, not `tasks.md` and not a `tasks/` directory** — see "Default: tasks live INSIDE the spec" above. Principles:

**Checkbox index first.** A flat `- [ ] P1.03 — <one line>` list opening the Tasks section, so an
executor sees the whole plan and its progress at a glance without scrolling.

**One heading per task, with a stable ID.** `### P1.03 — Implement is_transient()`. IDs stay stable
when tasks are inserted (add `P1.03a`, don't renumber), because commit messages and review notes cite
them.

**One unit of work per task.** One function, one type, or one test. If describing it requires the
word "and," it's probably two tasks.

**Ordered by dependency.** Constants/types first, helpers before their callers, public API next,
wiring the already-written Test Gates in as the test tasks, verification last. For multi-spec
changes, prefix with the spec's letter (`A-01`, `B-01`).

**Self-contained sections.** An executor reading one task should not need to flip elsewhere in the
spec to implement it — inline the relevant signature, behavior, and constraint even though it
duplicates part of the Implementation Contract above. Shared setup that several tasks need goes in
prose *before* the first task, not repeated in each.

**Modification-framed.** "Modify `create_charge()` to add idempotency key generation," not "Implement
`create_charge()`." The framing acknowledges existing code.

**Verification is always last.** The final task runs the full test suite for the change — the Test
Gates plus every existing test that must keep passing.

⚠ **Do not add a per-task progress-log or state section.** Task state belongs in git and in the
executor's todo list, not in the document. A "notes so far" field per task is exactly what turned into
the bookkeeping treadmill the methodology lock describes.

### Success Criteria

Concrete test cases, each one testable assertion, indexing the Test Gates written earlier. Format:
- **test_name**: Setup → expected outcome. (See Test Gates for the actual assertion/proof.)

Each success criterion maps to one or more test tasks in the Tasks section. When a criterion bundles multiple assertions, split them into separate test tasks — and separate gates.

## Step 4: Cross-Spec Review (Multi-Spec Changes Only)

If the change required more than one spec (see Sizing above), review the specs as a set:

- **Change boundaries don't overlap** — two specs shouldn't modify the same function
- **Interface changes propagate** — if Spec A changes a function signature, Spec B (which calls it) accounts for that change
- **Test coverage doesn't gap** — the boundary between specs doesn't leave untested seams
- **Task ordering across specs** — note if one spec's tasks must complete before another's

**If every bullet above is trivially satisfied because the specs touch disjoint files with no shared
interface at all** — this is expected and correct for specs that only share a ticket, not a codebase
seam (e.g. two unrelated features filed under one sprint item). A vacuous pass here is *confirmation*
that the split was right, not a sign this step doesn't apply or was done wrong. Don't manufacture a
numbering scheme, a task-ordering note, or a cross-reference between the specs to make this section
feel non-empty — an honest "N/A, no shared interface" for each bullet is the correct outcome, not a
gap to paper over.

For single-spec changes, skip this step.

## Working with the User

### Review Cadence

The spec is the primary review artifact. For targeted work, the cycle is tight:

1. Write the context doc (or validate what the user has)
2. Write the spec's executive summary **only** — hold off on Test Gates, contract, and tasks
3. **Present the summary and get an explicit yes/no on the APPROACH** — the solution shape, not just
   the wording. Ask *"is this the shape of solution you want?"*, not *"does this look right?"*.
   **Do not proceed on silence.** This is the checkpoint that catches a false premise before it
   costs task-execution time
4. Iterate on feedback until the Approach is endorsed
5. Write the Test Gates against current code (confirm they fail), then the Implementation Contract,
   then the Tasks section — all inside the one spec document
6. Hand off context doc + spec (Test Gates, contract, and tasks all included) to the implementing
   agent

### What to Give the Implementing Agent

For each coherent change:
- The context document (background, relevant architecture)
- The one spec document — executive summary, endorsed Approach, failing Test Gates, Implementation
  Contract, and the Tasks section that closes it

Include this instruction:
> "The spec is the authoritative implementation contract. Follow it exactly. The Test Gates section holds the failing tests this change must make pass — do not consider the work done until they pass and every existing test listed still passes too. The context document is background — use it to understand the system, but do not change anything not specified in the spec. The change boundary section lists what is and isn't in scope. Work through the Tasks section in order."

### Common Failure Modes

**Change boundary too vague** → Agent refactors adjacent code that wasn't in scope. Fix: list specific files and functions in the boundary.

**Current state not described** → Agent doesn't know what exists, writes code that conflicts with existing behavior. Fix: include current function signatures and behavior in the spec.

**No "must preserve" list** → Agent breaks existing tests or behavior while implementing the change. Fix: explicitly list what must continue to work.

**Context doc too broad** → Agent gets distracted by architectural details irrelevant to the change. Fix: include only the architecture that the changed modules interact with.

**Spec assumes greenfield** → Spec describes the module as if it's being written from scratch when it's actually being modified. Fix: frame as delta — what changes, what stays.

**Tasks reference "the spec" without detail** → Agent has to flip between the task section and the spec body. Fix: each task section should be implementable from its own content alone.

**Tasks too coarse** → "Add retry logic to the client" gives the agent too much discretion. Fix: one function per task, one test per task.

**⚠ Spec is well-formed but its PREMISE is false** → The most expensive failure mode, and no amount of
spec review catches it: review checks internal consistency, not whether the underlying assumption
about the system is true. A real spec set survived **nine review passes** and 33 executed tasks while
assuming data had to be reconstructed by tooling that was in fact directly readable. Fix: the
**required executive summary** plus an explicit endorsement of its *Approach* line before task 1 —
and independently verify the premise against source, not against another document.

**⚠ Spec's approach shape was never confirmed with the user** → Deterministic automation gets built
where the user wanted an agent exercising judgment per site (or vice versa). These are different
projects with different costs and different failure modes. Fix: name the shape explicitly in the
Summary's Approach line and ask *"is this the shape of solution you want?"* Users working across
several projects will not always volunteer this — ask.

**Per-task files, or a separate `tasks.md`, instead of a `## Tasks` section in the spec** → Splitting
tasks out — whether to N per-task files or to one sibling `tasks.md` — manufactures a seam that drifts
from the contract and adds a read. Measured: 56 bookkeeping commits vs 51 delivery commits with
per-task files; a baseline run against the (then-current) single-`tasks.md` wording still produced two
files instead of one. Fix: tasks are the spec's last section — see the methodology lock at the top.

**⚠ Test Gates written after the Implementation Contract (or not written at all)** → Success Criteria
become a paraphrase of what the contract already says, instead of proof of what's currently broken —
description, not evidence. A baseline run of this skill showed exactly this: prose-only "test
descriptions" positioned after a fully-drafted contract, never executed. Fix: **Test Gates is its own
required section, immediately after the Summary**, containing real test code run and confirmed
failing against current code, before a single contract clause is drafted.

**⚠ Spec sized by guessing session/context capacity** → An agent cannot reliably estimate its own
future context usage, and asking it to size against a capacity guess gets rationalized away exactly
like a task-count budget did. Worse, "smallest unit that must share context" alone degenerates to a
spec per task — the same treadmill the per-task-file reversal already paid to fix, just moved up one
level. Fix: size to **one coherent change** (the floor), split only on the fresh-session
separability test (the ceiling) — see Sizing above.
