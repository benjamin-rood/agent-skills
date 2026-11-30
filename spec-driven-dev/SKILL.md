---
name: spec-driven-dev
description: "Use this skill whenever the user wants to plan, architect, or prepare a codebase for agent-driven implementation using Spec-Driven Development (SDD). Triggers include: requests to break a project into specs, create implementation plans from design docs, generate task lists for Claude Code, prepare a codebase for agentic coding, or any mention of 'spec-driven', 'SDD', 'implementation specs', or 'task breakdown'. Also use when the user has a design document and wants to derive module-level specs, when they want to scope a design doc to a specific phase, or when they ask how to structure work for coding agents. Use this skill even if the user just says 'help me plan this project' or 'how should I break this down for implementation' — SDD is the recommended methodology for any non-trivial project."
---

# Spec-Driven Development (SDD)

Write comprehensive specifications *before* touching code, then let agents execute against them. Front-load decision-making and review into the spec phase rather than being interrupted dozens of times during implementation.

**This skill is for multi-phase work: a new system, a new architecture, or a phase of one.** For a
bounded change to an existing system — a feature addition, a refactor, a bugfix — use the
`targeted-sdd` skill instead. Here the spec unit is **the module**, derived from a design doc's
component boundaries.

## The SDD Pipeline

```
design.md ──→ SPEC_NN_MODULE.md (per module) ──→ Implementation
    │                │
    │                ├─ Summary (REQUIRED — endorsed before anything below it)
    │                ├─ Role in the System
    │                ├─ Current State + Change Boundary (modification specs only)
    │                ├─ Test Gates (REQUIRED — written before the contract)
    │                ├─ Implementation contract, with its tasks interleaved
    │                └─ Success Criteria + Build Order coda
    └─ Architecture, data models, component relationships
```

Three artifacts, built in order:

1. **Design document** — Architecture decisions, data models, component relationships, data flow. The user typically already has this or is building it with you.
2. **Phase-scoped design reference** — The design doc trimmed to only what the current implementation phase covers. Prevents agent drift into future work.
3. **Per-module specs** — One spec per module/component, each containing both the implementation contract (signatures, data formats, behaviour rules, error handling, success criteria) **and the tasks that implement it**, with each task sitting under the section it implements.

The critical insight: the spec is the *authoritative implementation contract*. The design doc is background context. When they conflict, the spec wins. When the contract and a Test Gate conflict, **the gate wins** — it was run against real behaviour; prose can be wrong.

### Why the tasks live inside the spec

**This looks like a formatting choice and is not. Do not split them back out.**

The separate task file exists to be the thing execution reads, so that execution can run at lower
effort or on a cheaper model than planning. That economy is only collected if the executor reads
the task file *instead of* the spec. In practice it stops being true almost immediately: as a spec
set matures, task files fill up with pointers back into the spec — in the project these rules come
from, the last task file written sent the reader to a named spec section **26 times**, across eight
task files whose pointer counts ran 1, 1, 1, 6, 6, 18, 22, 26. By then the executor is loading both
documents anyway, and the split is pure cost.

Two failure classes are that cost, and both are structural rather than careless:

- **The lossy copy.** A task file restating a spec section is a paraphrase of something its author
  is not looking at. A spec's 13-row failure table became a four-item enumeration in the task file,
  the missing row was a `$HOME` precondition, and it shipped unimplemented and untested — the spec
  stated it correctly in three separate places and nobody read it at that point.
- **Half-propagated amendments.** A correction applied to a spec but not to its task file leaves
  the executed artifact contradicting the contract. This happened twice in one project, once to a
  *gate* that would have passed a pre-amendment implementation and failed a correct one. The
  defence was a manual "check every affected spec's task file too" step; one file removes the class
  instead of policing it.

**Adjacency is what does the work, not the merge.** A task directly beneath the failure table it
implements makes a dropped row visible on one screen; a task list concatenated after the contract
sits exactly as far away as a separate file did. So the blocks **interleave** — each sits under the
contract section it implements — rather than being gathered into one section at the end. A
thirteen-row failure table with a four-item task list beneath it is wrong on sight; the same two
things twenty pages apart are not.

The cost of interleaving is that no single view shows the whole plan, so the §Build Order and
Verification coda carries a flat checkbox index of every task in execution order. See
`references/task-anatomy.md`.

**Existing split spec/task pairs stay as they are.** Retrofitting breaks the `file:line` citations
in every review record that points into a task file, and records get annotated rather than
rewritten. This applies to specs written from here on.

## Language Adaptation

The reference files use Python examples because they read clearly; the methodology is
language-agnostic. Adapt paths, type syntax, test commands, module structure and naming to the
project's idiom.

**When the language lacks the construct a precision requirement names, translate the requirement —
never drop it.** An agent that cannot find "type annotations" in C or Pro\*C retreats into prose,
and the precision bar is silently lost exactly where the codebase is hardest. Every language has an
unambiguous interface contract; `references/spec-anatomy.md` §Language Adaptation has the
per-language translations.

## When to Use Each Step

Read `references/spec-anatomy.md` when writing or reviewing individual module specs.
Read `references/task-anatomy.md` when writing the task blocks inside a spec.
Read `references/phase-scoping.md` when the user needs to scope a design doc to a specific implementation phase.

## Step 1: Assess What Exists

Before generating anything, understand what the user has:

**Has a design document?** → Proceed to Step 2 (phase scoping) then Step 3 (specs).
**Has specs already?** → Review them against the quality criteria below, then proceed to Step 4 (tasks).
**Has nothing yet?** → Help them build the design document first. Focus on: component boundaries, data flow between components, storage formats, configuration, and the responsibility split between deterministic code and LLM reasoning (if applicable).

Also establish, per spec, which **regime** it is in — this determines two required sections:

- **Greenfield spec**: the module does not exist yet. No Current State, no Change Boundary.
- **Modification spec**: the spec touches an already-implemented module. Both are required.

Any phase after the first is mostly modification specs. Treating them as greenfield is a listed
failure mode below, and it is the default drift for a skill whose examples are all first-phase.

## Step 2: Phase-Scope the Design Document

Most design documents describe the entire system. Implementation happens in phases. Before writing specs, create a phase-scoped design reference that includes ONLY what the current phase implements.

Read `references/phase-scoping.md` for the full process. The key principles:

- Add scope and authority statements at the top (the spec wins when they conflict)
- Keep diagrams but annotate which components are current-phase vs future
- Keep the full config/data schema even if some fields are consumed by future modules (the schema should be complete from day one)
- Add an explicit "What This Phase Does NOT Build" section at the end
- Remove: execution flows for future phases, UX details, validation gates for future phases

## Step 3: Write Per-Module Specs, Tasks Included

One spec per module or component. Each spec is a self-contained implementation contract that an
agent can execute against without reading other specs — **and it carries its own task
decomposition**, interleaved, so that every task sits under the contract text it implements.

Read `references/spec-anatomy.md` for the full template and quality criteria, and
`references/task-anatomy.md` for how the task blocks inside it are written.

### REQUIRED: every spec opens with an executive summary

**Every spec opens with a `## Summary` before any technical content** — before the preamble, before
the gates, before the contract. It is written for the user: someone working on several things at
once, who has not read the spec, and who needs to endorse or reject the *direction* in under a
minute.

**Required shape — 5 bullets or fewer, plain English, no jargon:**

```markdown
## Summary

**What this does:** one sentence a non-author understands.
**Why now:** the cost of not doing it.
**Approach:** the *shape* of the solution — deterministic code or model reasoning? new module or
  changed one? tooling built, or source edited directly? Name it explicitly.
**What it does NOT do:** the nearby things a reader will assume are included.
**Cost:** the scope of this module, plus which specs it blocks.
```

**Why this is mandatory.** A spec review checks whether a spec is *well-formed* — internally
consistent, complete, testable. It does **not** check whether the premise is *true*. A real spec set
passed **nine review passes** and 33 executed tasks while resting on a false premise: it assumed
data had to be reconstructed by tooling when that data was in fact directly readable, and the user's
actual intention was for an agent to exercise judgment per site rather than for automation to do it
deterministically. The user later named the root cause precisely: *"I didn't convey my intention… I
didn't review the specs manually — that was the root problem."*

**The Approach line is the load-bearing one.** It is where a wrong premise becomes visible. "A
deterministic pass derives X from Y" and "the model judges each site" are different projects with
different costs and different failure modes, and the user must be able to tell which one they are
approving.

⚠ **Under full SDD the endorsement gate is at the phase level, not per spec.** Write every spec's
Summary for the phase, present them as a set, and get an explicit yes on the Approach lines *before*
writing any Test Gates or contracts. Drafting eight contracts before the first endorsement is the
33-executed-tasks failure at phase scale. Ask *"is this the shape of solution you want?"* — not
*"does this look right?"* — and do not infer approval from silence.

### REQUIRED: Test Gates, written before the contract

**The gate for every success criterion is written before a line of the implementation contract is
drafted.** This is TDD's red step promoted into the spec artifact. It goes in a `## Test Gates`
section positioned after Role in the System and **before** `## Spec`, so document order enforces
authoring order.

**Why the ordering carries the value.** A criterion written *after* the contract tends to describe
what the contract already says — a tautology dressed as verification. A gate written before the
contract exists can only describe what is observably missing or wrong, which is the point.

⚠ **A gate is written for a criterion, so the criteria are named first.** Write every Success
Criterion's bold name — names only — then one gate per name, then the contract, then fill the
criteria descriptions and task numbers in. `## Success Criteria` still *sits* near the end of the
spec, where a reader wants it; it is *written* near the beginning, which is what makes "one gate per
criterion" a countable claim. This is the only place in the spec where authoring order runs against
document order, so it is stated rather than inferred.

The two regimes differ in what running the gate can prove:

- **Modification specs** — write the gate, **run it against the current tree, and show the real
  output**: the exact error, the wrong return value, the exception type. Not asserted, shown. Most
  will fail. A regression-style gate (behaviour that is accidental today and intentional after) may
  already pass — say so plainly rather than forcing a "failing" label onto it.
- **Greenfield specs** — the gate is still written first, because that is what forces the contract
  decision (writing `jaccard_similarity(set(), set()) == 0.0` settles *returns 0.0, doesn't raise*
  before the signature is drafted). But do not paste N identical tracebacks: state the result **once
  for the section** — *"all 13 gates fail with ImportError; the module does not exist."* **A
  greenfield gate that does not fail is a finding** — it means the gate tests a dependency, or the
  module boundary is wrong.

**Every gate is checked for coincidence in both directions.** See `references/task-anatomy.md`
§A gate is not done until it has been seen red — the "Fails when" mutation and the
degenerate-implementation check both live there, and both apply to gates in either regime.

Test Gates is where the *proof* lives; `## Success Criteria` stays as the human-readable index of
what must hold, with its test tasks beneath it. Cross-reference by name; do not restate.

### The "Role in the System" Preamble

Every spec opens (after the Summary) with a **"Role in the System"** section instead of repeating the system-level description. This section answers three questions:

1. **What is this module's job?** (one sentence)
2. **Who calls it and when?** (the upstream trigger — which module, at what point in the flow)
3. **Who consumes the output and what do they need?** (the downstream contract)

This is the most valuable context per-token for an implementing agent: where the module sits in the data flow, what shape its inputs arrive in, what shape its outputs must be. A generic system overview wastes tokens the agent already has from the design doc.

**Bad** (repeated system overview): *"A stateless, turn-based coding agent that replaces conversation history with explicit state management…"*
**Good** (caller/callee context): *"All disk I/O for the `.ctx/` project directory — the only module that reads or writes persistent files. **Who calls it**: `main.py` calls `read_state()` at the start of each turn…"*

`references/spec-anatomy.md` §Preamble Patterns by Module Type has the shape for each kind of module — utility, data model, I/O, builder, config.

### Modification specs: Current State and Change Boundary

**Any spec touching an already-implemented module carries both sections.** The template in
`references/spec-anatomy.md` has the full shape; the reasoning is that after Phase 1 a spec is a
*delta*, and a delta written as if it were a greenfield build tells the agent nothing about what it
must not break.

**Current State** is what the module does today, limited to the parts the change touches — signatures
copied from the code, not retyped from memory. **Change Boundary** is the drift-prevention mechanism:
what changes, what must *not*, and which existing tests must keep passing, all by name. Specificity is
the whole point:

**Too vague**: "Don't change the public API"
**Specific**: "`create_charge()`, `refund_charge()` and `get_charge()` signatures must not change.
Callers catch `PaymentError` — this exception type and its fields must be preserved."

### Spec Contents

After the preamble, each spec should contain:

- **Dependencies** — which specs must be implemented first
- **Config parameters used** — if the system has a config module, list every parameter this module reads (with path, default, and role)
- **Function signatures and behavior** — the implementation contract
- **Data formats** — input/output structures, serialization formats
- **Error handling** — what happens on failure, what the fallback behavior is
- **Concurrency, whenever state outlives a single call** — see below
- **Success criteria** — concrete, testable assertions for `tests/test_<module>.py`

**If the module introduces or touches state that outlives one call** — a cache, a counter, a lock, a
file other processes also write, any cross-request structure — **concurrency is an explicit stated
decision.** Addressed, or deliberately out of scope with a reason. Never silently unaddressed:
"not mentioned" and "considered and ruled out" read identically to the implementer unless the spec
says which one it is.

A module with no persistent state will never remind you to check this — check anyway, on every
spec. `references/spec-anatomy.md` §Concurrency has the shape of the decision and the case that
motivated it.

### Cross-Spec Consistency Review

After writing all specs for a phase, review them as a set:

- **Dependency chain**: Must be acyclic. Each spec lists its dependencies explicitly.
- **Config references**: Every `config.X.Y` reference in any spec must trace back to a field defined in the config spec.
- **Data type flow**: Every data type created in one spec and consumed in another must have matching field definitions.
- **Ambiguity check**: Look for behaviors described in the design doc but not pinned down in any spec. Either add them to the appropriate spec or document them as out-of-scope.
- **Failure-mode coverage**: Every row of every spec's Error Handling table has a success criterion. This is the cheapest cross-spec check there is and it catches the expensive kind of gap — a specified precondition that no test looks for reaches the implementer as prose and reaches the suite not at all.

**An individual check may be legitimately empty — say so and move on.** A phase of pure utility
modules reads no config, so the config check is honestly N/A. Do not manufacture an entry, a
numbering scheme, or a cross-reference to make a section feel populated; a padded check is worse
than an empty one, because it looks like evidence.

⚠ **But if all five come back empty, that is a finding about the phase, not a pass.** A phase is a
coherent slice of one system derived from one design doc. If its specs share no dependency edge, no
config parameter and no data type, the phase boundary is wrong — the specs were grouped by
convenience rather than by the architecture.

## Step 4: Check the Decomposition Against the Contract Above It

The tasks were written in Step 3, beside the text they implement. This step is the pass that reads
the finished spec as a whole and checks the two halves against each other. It is a checklist, not a
rethink.

Read `references/task-anatomy.md` for the full template and examples. The key principles:

- **Implementation tasks before their tests** in the build order, but the final task is always a verification step running the full test suite
- **Preserve internal dependency order** — if function B calls function A, task A comes first
- **One assertion per test task** where the spec bundled multiple — prevents the agent from writing one giant test function
- **Every task has a done criterion** that's verifiable without human judgment
- **Every test task also has a "fails when" criterion** — the specific single-line mutation that must turn it red. A test that passes whether or not the behavior exists is worse than no test, and writing the mutation down is what catches that before it ships
- **Every gate is checked against a degenerate implementation** — would a no-op, an always-miss, or the first thing that compiles also satisfy this assertion? If yes, the gate proves nothing yet
- **Every row of the Error Handling table has a task directly beneath it**, or is explicitly marked manual or ungated with a reason. Same for the Edge Cases list. Count the rows and count the tasks: adjacency makes the mismatch visible, and this is the check that catches a dropped precondition
- **Every success criterion names its task, and every task names its criterion.** Unmatched entries in either direction are findings, not bookkeeping
- **A task points at the contract above it; it never restates it.** *"One test per row of §Error Handling"* cannot drop a row. An enumeration of the rows can, and that is the defect this whole arrangement exists to remove

### Gating is a three-state property, not a binary

Every success criterion, every Error Handling row and every Edge Case is **Automated**, **Manual**,
or **Ungated** — exactly one — and the spec says which. Two states silently absorb the third: a row
marked "ungated" that a human really does verify loses its procedure, and a criterion dressed in
confident prose hides that no proof exists at all. Both have happened.

`references/spec-anatomy.md` §Gating is three-state defines what the spec carries for each state;
`references/task-anatomy.md` §Gating is three-state shows what each looks like as a task block.

## Working with the User

### Review Cadence

The spec is the review artifact, and its task blocks are reviewed with it rather than after it.

**The decomposition is not a mechanical derivative of the contract, and treating it as one is a
known failure mode.** It makes real choices the contract does not make for it: which rows of the
failure table get a task, what mutation each gate must fail against, whether an assertion
discriminates the thing it names. Every one of those can be got wrong against correct contract
text, and each has been. Merging the two halves into one file removes the *copying* error, not the
*judgment* error — so the review still looks for both, it just no longer has to check whether two
documents agree.

Suggested flow — **write** (steps 1–5), **review** (step 6), **execute** (step 7), and the review
is a *separate session*:

1. Write **every spec's `## Summary` for the phase — and nothing else yet**
2. **Present the summaries as a set and get an explicit yes on the Approach lines.** Not "do these
   look well-formed?" but *"is this the shape of solution you want?"* Do not proceed on silence.
   This is the checkpoint that catches a false premise before it costs a phase of execution
3. Iterate until the Approach is endorsed; replace each spec's `STOP` marker with the record of it
4. **Name** every Success Criterion in every spec, then write one Test Gate per name, then the
   contracts, then the interleaved tasks. Criteria are named before their gates — see §REQUIRED:
   Test Gates
5. Present the full set with a cross-spec consistency summary; address feedback, iterate.
   **Write the whole phase's specs before any of them is reviewed or executed** — a half-written set
   reviewed piecemeal is a set nobody ever holds the shape of at once
6. **In a new session**, run the Step 4 checklist and `references/spec-anatomy.md` §Quality Criteria
   for Review over the set — criterion↔task mapping in both directions, one task per Error Handling
   row, a "fails when" on every test task, three-state gating accounted for. Apply corrections **in
   place, in the specs**
7. Provide the phase-scoped design doc + the reviewed specs to the implementing agent

⚠ **Step 6 is a different session from steps 1–5, and step 7 receives only reviewed specs.** A
review run inside the authoring session anchors on the text just written and re-derives the same
assumptions; reading the set cold is the only frame in which cross-spec inconsistency is visible.
And corrections belong *in* the spec, never in a findings document beside it — a second document is
a second source of truth, and the implementer may read it instead of the spec.

### What to Give the Implementing Agent

For each module, the agent receives:
- `DESIGN_PHASE_N.md` — phase-scoped design reference (background context)
- `SPEC_NN_MODULE.md` — the implementation contract **and** its task list (authoritative)

Two artifacts, not three. The executor works through the spec's task blocks in the order given by
the §Build Order and Verification coda, with the contract text for each one directly above it.

Include an instruction at the top of the agent's prompt:
> "The spec is the authoritative implementation contract. Follow it exactly. The Test Gates section holds the tests this module must make pass — the work is not done until they pass and every existing test named in the spec still passes. The design document is background context — use it to resolve ambiguity in the spec, but do not implement anything from the design document that isn't in the spec. Work through the tasks in the order given by the Build Order coda."

### Common Failure Modes

**⚠ Spec is well-formed but its PREMISE is false** → The most expensive failure mode, and no amount of spec review catches it: review checks internal consistency, not whether the underlying assumption about the system is true (evidence in §REQUIRED: every spec opens with an executive summary). Fix: the **required `## Summary`**, an explicit endorsement of its *Approach* line before any contract is drafted, and independent verification of the premise against source — not against another document.

**⚠ The approach shape was never confirmed** → Deterministic code gets built where the user wanted model reasoning, or vice versa. These are different projects. Fix: name the shape in the Approach line and ask *"is this the shape of solution you want?"* Users working across several projects will not always volunteer this — ask.

**Specs too vague** → Agent makes its own design decisions, diverges from intent. Fix: add explicit function signatures, data format examples, edge case behavior.

**Specs too coupled** → Agent needs to read other specs to implement this one. Fix: each spec should be self-contained. Duplicate relevant interface details rather than cross-referencing.

**Missing error handling** → Agent either crashes on edge cases or invents its own recovery behavior. Fix: every spec should describe what happens when things go wrong.

**⚠ Spec assumes greenfield when the module already exists** → The spec describes the module as if it were being written from scratch, so the agent rebuilds rather than modifies, and breaks behaviour it never knew was intentional. This is the default drift for any phase after the first. Fix: modification specs carry Current State (exact current signatures) and a Change Boundary naming what must not change.

**Shared state with no concurrency decision** → A cache, counter or lock ships with no statement of whether concurrent access was considered, and the reader cannot distinguish "ruled out" from "never thought about". Fix: an explicit decision whenever state outlives one call.

**Design doc not phase-scoped** → Agent implements features from future phases. Fix: always scope the design doc before starting specs.

**No "do not build" section** → Agent sees future-phase components in the design doc and builds scaffolding for them. Fix: explicit negative boundary in the phase-scoped design doc.

**Tasks too coarse** → A task like "implement the storage layer" gives the agent too much discretion. Fix: one function per task, one test per task.

**Specs fragmented below the module** → A spec per function recreates the per-task-file bookkeeping treadmill one level up (the measured cost is in `references/task-anatomy.md` §Sizing). Fix: the floor is one module, and it comes from the design doc's component boundaries — not from a task count.

**Gates that cannot fail** → The suite is green, the behavior is absent, and nobody finds out until a review pass a spec or two later. The usual shapes: a substring assertion over a path-shaped value (`.ctx/local/` contains `.ctx/`), an equality between two collections produced by the same code path, or a post-condition checked before the state it guards exists. Fix: every test task names the mutation that must turn it red, and that mutation is actually run and reverted before the task is ticked.

**A gate that a no-op would also satisfy** → Distinct from the above, and harder to see, because the gate *does* fail today — just for an unrelated reason. Fix: for every gate ask whether making it pass strictly requires the feature to exist, and tighten it until only the real feature can. `references/task-anatomy.md` §And the mutation is not enough on its own has the check and the case that produced it.

**Test Gates written after the contract, or not at all** → Success Criteria become a paraphrase of what the contract already says instead of proof of what is currently missing. Fix: `## Test Gates` is its own required section, positioned before `## Spec` so document order enforces authoring order — with Success Criteria *named* before the gates, the one deliberate exception (see §REQUIRED: Test Gates).

**Failure table not inherited** → The contract specifies a failure mode in detail; the decomposition summarises the error cases as one line; the check is never written. Fix: one task per row, directly beneath the table, so the count mismatch is visible.

**A requirement stated only in the contract half** → Whatever the executor actually works from is what gets built; anything a separate task file failed to restate was invisible no matter how carefully the spec stated it (§Why the tasks live inside the spec has the case). Fix: the tasks live in the spec, and each points at the text above it instead of paraphrasing it.

**Half-propagated correction** → An amendment lands on the contract and not on the task that implements it, leaving the executed artifact contradicting the contract. Fix: same file, and correct both halves in the same edit.

**Criteria and tests drift apart** → A spec anticipates a bad test in prose — "compare content, not just paths" — and the test does the thing the spec warned about, because nothing connects the two documents. Fix: bidirectional numbering between criteria and test tasks.

**Precision dropped where the language has no equivalent construct** → An agent that cannot find "type annotations" in C or Pro\*C writes prose instead, and the spec silently loses its precision bar exactly where the codebase is hardest. Fix: translate the requirement — see `references/spec-anatomy.md` §Language Adaptation.

**Reviewed by the session that wrote it** → The review re-derives the assumptions that produced the specs instead of testing them, and cross-spec inconsistency stays invisible because no one reads the set cold. Fix: review is its own session, over the whole phase's specs, with corrections applied in place — see §Review Cadence.

### What this discipline does not buy

The rules above target one failure class: **work that was specified and then not gated**. They are
worth their cost — in the project they came from, every test task that carried a reversal
instruction produced a gate that held up under independent review, and two that did not carry one
produced gates that could not fail at all.

They do **not** address the other half of what reviews of mature spec sets actually find:
documents that are detailed enough to be *wrong*. Stale `file:line` citations, a spec sentence
describing a mechanism its own implementation abandoned as unworkable, a justification comment that
credits a gate with a property it does not have, a requirement stated in three places and
implemented in none. Roughly half the findings in the review that produced these rules were of that
kind, and no amount of task-file rigor prevents them — they are what the separate review phase is
for.

Nor does any of it check whether the premise is true. That is what the `## Summary` and its
endorsement gate are for, and they are cheap precisely because everything else here is not.

State this when presenting a spec set. A methodology that claims to make review unnecessary is
selling the thing that catches its own defects.
