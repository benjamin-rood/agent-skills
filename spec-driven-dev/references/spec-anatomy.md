# Spec Anatomy Reference

## Template

Every spec follows this structure. Sections marked (required) must be present; others are included
when relevant. Two sections are **required only for modification specs** — specs that touch a module
which already exists — and are omitted from greenfield ones; they are marked accordingly.

**The spec carries its own tasks**, as a `#### Tasks` block under each contract section, plus a
preamble for preconditions and a coda for build order and verification. See `task-anatomy.md` for
how the blocks themselves are written, and `SKILL.md` §Why the tasks live inside the spec for why
they are not a separate file. The short version: adjacency is what stops a decomposition silently
dropping a row of the section above it.

````markdown
# Spec NN: Module Name (`src/project/module.py`)

## Summary (required)

**What this does:** one sentence a non-author understands.
**Why now:** the cost of not doing it.
**Approach:** the SHAPE of the solution — deterministic code or model reasoning? new module or
  changed one? tooling built, or source edited directly? Name it explicitly. This is the line
  the user checks.
**What it does NOT do:** the nearby things a reader will assume are included.
**Cost:** the scope of this module, plus which specs it blocks.

<!-- STOP: the phase's Summaries are endorsed as a set before anything below this line is
     written. Replace this line with the endorsement record once that happens — e.g.
     "User endorsed the phase's Approach lines on <date>; Test Gates written after."
     A spec that still carries the STOP is a spec whose gate was skipped or is still open. -->

## Role in the System (required)

One sentence: what this module does.

**Who calls it**: Which module(s) call into this one, and when in the flow.
**What it receives**: Input types and where they come from (with source module).
**Who consumes the output**: Which module(s) use this module's output, and what they do with it.
**Why it matters**: One sentence on what goes wrong if this module is bad. (optional but useful)

**Depends on**: SPEC_NN (name), SPEC_NN (name) — list all specs that must be implemented first.

## Current State (required for modification specs; omit if greenfield)

What this module does today, limited to the parts the change touches.

### Current Interface

```python
# Exact signatures, copied from the code — not retyped from memory.
def existing_function(param: str) -> Result: ...
```

### Current Behavior

What the code does now, for the specific flows being changed. Skip internals the change
does not touch.

### Current Gaps

What is wrong or missing that motivates this spec. Links back to the design doc's problem
statement.

## Change Boundary (required for modification specs; omit if greenfield)

### What's Changing

- `function_name()` — what is being added or modified, and why
- `NewType` — what is being introduced

### What's NOT Changing

- `other_function()` — must continue to work as-is
- Public signatures — callers must not need modification
- `SomeError` and its fields — callers catch this

### Existing Tests That Must Continue to Pass

- `tests/test_module.py::test_name` — what it verifies

## Preconditions (if applicable)

Tasks that verify what this spec consumes actually shipped, before any of it is built. These belong
to no contract section — they are about the world the spec lands in — so they go here, at the top.

- [ ] **N.1** Confirm `SPEC_MM`'s `foo()` exists with the signature this spec assumes.
      **Done when**: `from project.mm import foo` resolves and `inspect.signature(foo)` matches.

## Test Gates (required)

The gate for every Success Criterion below, **written before any of `## Spec` was drafted**.
See `SKILL.md` §REQUIRED: Test Gates. Real test code in the project's real framework — not prose,
not pseudocode.

⚠ **Authoring order here is not document order, and this is the only section where that is true.**
A gate is written *for* a criterion, so the criteria must exist before the gates do: **name every
Success Criterion first** — the bold names alone, no descriptions, no task numbers — then write one
gate per name, then draft the contract, then fill both lists out. `## Success Criteria` is
positioned near the end because that is where a *reader* wants it, after the contract it summarises;
it is written near the beginning because that is what makes "one gate per criterion" a countable
claim rather than a hope. Do not reorder the sections to match — say the order once, here.

```python
def test_jaccard_both_empty():
    assert jaccard_similarity(set(), set()) == 0.0
```

**Modification specs**: run each gate against the current tree and show the real output —
the exact error, wrong value, or exception. Not asserted, shown. A regression gate that
already passes says so plainly, with why.

**Greenfield specs**: state the result once for the whole section rather than pasting N
identical tracebacks —

> All 11 gates fail with `ImportError: cannot import name … from project.module`; the module
> does not exist. **A gate that does not fail here is a finding.**

Any criterion with no automated gate is written out as the concrete procedure a human runs,
labelled **Manual — no automated gate**. See `spec-anatomy.md` §Gating is three-state.

## Config Parameters Used (if applicable)

| Parameter | Config Path | Default | Role in This Module |
|-----------|------------|---------|-------------------|
| Budget cap | `config.budgets.limit` | 3000 | Total token cap for output |

Include every config parameter this module reads. This prevents the implementer from guessing about parameter names or defaults.

## Spec (required)

The implementation contract. Written by walking the Test Gates above and specifying exactly what
makes each one pass — not the other way round. Contains:

### Function/Class Signatures

Exact signatures with type annotations. Include docstrings that describe behavior, not implementation.

#### Tasks

- [ ] **N.4** Implement `foo(bar: str) -> int` exactly as signed above.
      **Done when**: `foo("x") == 1`.

### Data Formats

Input and output structures. Show examples for any non-trivial format (JSON schemas, markdown templates, log line formats).

### Algorithm Descriptions

For non-trivial logic, describe the algorithm step by step. Use pseudocode or numbered steps rather than prose.

### Concurrency (whenever state outlives a single call)

If this module introduces or touches state that outlives one call — a cache, a counter, a lock, a
file other processes also write, any cross-request structure — state the decision outright. Either
concurrent access is addressed, and how, or it is deliberately out of scope, and why.

**Never leave it unmentioned.** "Not addressed" and "considered and ruled out" read identically to
the implementer unless the spec says which one it is:

**Too vague**: (no mention at all, despite a module-level dict holding per-user counts)
**Specific**: "Single-process, single-threaded per the deployment model in the design doc. The
counter dict is not thread-safe and that is acceptable under that constraint. If the deployment
model changes, this needs a lock around its read-modify-write section — out of scope here."

A module with no persistent state will never prompt you to check this. Check on every spec.

### Error Handling

What happens when things go wrong. For every failure mode, specify:
- What the fallback behavior is
- Whether to retry, skip, or raise
- What gets logged or reported
- **Whether anything is left written when it fails.** "Error, exit 2" and "error, exit 2 *before
  writing anything*" are different contracts, and only the second one tells the implementer where
  in the step order the check belongs

Prefer a table, one row per failure mode. The table's shape is what makes it inheritable: the tasks
directly beneath it decompose it row by row (see `task-anatomy.md`), and a row is a unit a
decomposition can count. A paragraph is not.

#### Tasks

**One task per row of the table above, in the same order.** Do not re-list the failure modes here —
point at them. An enumeration can drop a row and look complete; a pointer plus a count cannot.

- [ ] **N.11** One test per row of the table above — 6 rows, 6 tests. Each asserts the exit code
      **and** whether anything was left written.
      **Done when**: 6 tests exist and pass.
      **Fails when**: deleting the precondition for any single row turns exactly that row's test red.

Any row not automatically gated says so here — as **Manual** with its procedure, or as **ungated**
with the reason. Three states, no silent fourth.

### Edge Cases

Explicitly call out boundary conditions: empty inputs, single-element collections, None/null values, equal values in comparisons, budget exactly met.

#### Tasks

Same rule as the failure table: one task per listed edge case, pointing at the list rather than
restating it, and any case left manual or ungated named as such with its reason.

## Success Criteria (required)

Concrete test cases for `tests/test_module.py`. Each criterion is one testable assertion. **The
bold names here were written before `## Test Gates`** (see the warning in that section); the
descriptions and task numbers are filled in last.

Test Gates is where the proof lives and this is the readable index, but the link between them runs
criterion → task → gate: the criterion names its task, and the task names the gate it wires in. Keep
the bold name identical in all three places — that string is what makes the chain followable.

Format as a bulleted list with bold test names:
- **Test name**: Description of setup → expected outcome. *(gated by: N.X)*

The task number is filled in when the task block below is written, and it is not decoration — it is the
only thing that makes "is this criterion actually tested?" a checkable question rather than a
judgment call. A criterion with no task number is unimplemented, unless it is explicitly labelled
Manual or ungated.

**When a criterion warns about how it could be tested badly, that warning is part of the
criterion.** If you write "compare content, not just paths — a path-only comparison passes even
when the block would differ", you have identified a vacuous gate in advance; carry that sentence
into the task's "Fails when" clause rather than leaving it in the spec to be admired. This has been
got wrong with the warning sitting four inches away: the criterion said it, the task restated the
criterion without it, and the test did precisely the thing the criterion forbade.

#### Tasks

One test task per criterion above, each naming the criterion it gates.

## Build Order and Verification (required)

The contract above is ordered by concern; construction is not. This section lists every task as a
flat checkbox index **in execution order** — the one place the whole plan is visible at a glance —
and ends with the verification tasks.

- [ ] **N.1** Precondition: `SPEC_MM.foo()` exists as assumed
- [ ] **N.4** Implement `foo()`
- [ ] **N.5** Implement `bar()`
- [ ] **N.8** Implement the ranking algorithm
- [ ] **N.11** Failure-table tests — 6 rows, 6 tests
- [ ] **N.14**–**N.20** Criteria tests
- [ ] **N.21** `pytest tests/test_module.py -v` — all tests pass
- [ ] **N.22** Every "Fails when" mutation above was run, went red, and was reverted. Record which
      test caught which mutation.

⚠ The index above is **abbreviated to show the shape**: N.2, N.3, N.6 and the rest are missing, and
a real index has no gaps and no collapsed ranges. One line per task, every task — that is what makes
a missing number visible instead of plausible. `task-anatomy.md`'s worked example shows a complete
one.

Interleaving scatters the tasks by concern, which is what buys adjacency; this index is what buys
back the at-a-glance view. Keep it one line per task — the detail lives in the block upstream.
````

## Gating is three-state

Every Success Criterion, every Error Handling row and every Edge Case is in **exactly one** of three
states, and the spec says which:

| State | Meaning | What the spec carries |
|---|---|---|
| **Automated** | A test gates it | The task number |
| **Manual** | A human checks it; no automated proof exists | The concrete procedure, labelled *Manual — no automated gate* |
| **Ungated** | Nobody checks it | The reason |

Two states silently absorb the third: a row marked "ungated" that a human really does verify loses
its procedure, and a criterion dressed in confident prose hides that no proof exists at all. Some
things genuinely cannot be gated in-process — a behaviour that only manifests under a client's
teardown, a licensed toolchain that cannot be distributed to CI. *"No automated gate exists for
this"* is a fact worth stating plainly.

## Quality Criteria for Review

**Run this in a session that did not write the spec.** A review done in the authoring session
anchors on what was just written and re-derives the same assumptions; it is the *set as a set*,
read cold, that makes cross-spec inconsistency visible at all. The reviewing session reads only the
specs and the code they make claims about, and applies corrections **in place, in the spec** — a
findings document alongside the spec is a second instruction set, and the implementer may read it
instead of the spec.

When reviewing a spec (yours or someone else's), check each of these:

### Summary (required)

- [ ] Spec opens with `## Summary` before any technical content
- [ ] The **Approach** line names the solution *shape* (deterministic code vs model reasoning; new
      module vs modified; tooling built vs source edited)
- [ ] Premise independently verified against SOURCE, not against another document
- [ ] The phase's Summaries were **explicitly endorsed as a set** — not inferred from silence —
      before any Test Gates or contract text was written
- [ ] The template's `STOP` marker has been **replaced by the endorsement record** (who endorsed,
      when). A spec still carrying the bare STOP is one whose gate was skipped or is still open

### Test Gates (required)

- [ ] Spec has a `## Test Gates` section positioned before `## Spec`
- [ ] Every Success Criterion has a gate here — real test code, not a prose description
- [ ] Gates were written BEFORE the contract was drafted
- [ ] The Success Criteria **names** were written before the gates — one gate per name, and the
      counts match. This is the one place authoring order runs against document order
- [ ] **Modification specs**: each gate was actually run against the current tree and the real
      result is shown (error / wrong value / exception, or an honestly-labelled already-passing
      regression gate) — not merely asserted
- [ ] **Greenfield specs**: the section states the collective result once, and no gate passes
- [ ] Each gate's assertion strictly requires the feature to exist — a no-op, always-miss, or
      first-thing-that-compiles implementation could not also satisfy it
- [ ] Manual gates are labelled *Manual — no automated gate*, with the procedure

### Preamble Quality

- [ ] Opens with "Role in the System", NOT a system-level overview
- [ ] Caller(s) identified with specific module names and trigger points
- [ ] Consumer(s) identified with what they do with the output
- [ ] Dependencies listed explicitly with spec numbers

### Current State and Change Boundary (modification specs)

- [ ] Regime identified correctly — a spec touching an existing module has both sections
- [ ] Current signatures are copied from the code, not retyped from memory
- [ ] Every file being modified is listed by name
- [ ] Adjacent modules NOT being modified are listed
- [ ] Preserved behaviour is specific: signatures, return types, exception types, side effects
- [ ] Existing tests that must keep passing are listed by name
- [ ] An agent reading only the boundary knows exactly what it may and may not touch

### Self-Containment

- [ ] An agent can implement this spec without reading other specs
- [ ] All referenced types are defined here or their shapes are described
- [ ] Config parameters listed with paths, defaults, and roles
- [ ] No cross-references like "see SPEC_05 for details" without inlining the relevant detail

### Precision

- [ ] Function signatures have type annotations — or, where the language has no such construct,
      the translated equivalent that carries the same precision (see §Language Adaptation below).
      Precision is never dropped because the idiom does not transfer
- [ ] Data formats include concrete examples (not just field names)
- [ ] Algorithmic steps are numbered and unambiguous
- [ ] Edge cases are explicit (empty input, None fields, boundary values)
- [ ] Error handling specifies behavior, not just "handle errors gracefully"
- [ ] **If any state outlives a single call, concurrency is an explicit stated decision** —
      addressed or deliberately out of scope with a reason, never unmentioned

### Testability

- [ ] Every success criterion is a concrete assertion (not "works correctly")
- [ ] Test criteria cover both happy path and error cases
- [ ] Each criterion maps to roughly one test function
- [ ] Every criterion names the task number that gates it — and every test task beneath it names
      the criterion it discharges. Unmatched entries in either direction are findings
- [ ] **Every row of the Error Handling table has a criterion**, or is explicitly Manual or ungated
      with a reason. A failure mode specified but never tested is a requirement that reaches the
      implementer as prose and reaches the test suite not at all
- [ ] Every Edge Case listed above has a criterion, on the same rule
- [ ] Every criterion, row and edge case is in exactly one of the three gating states
- [ ] For any criterion where the obvious assertion could pass vacuously — a substring over a
      path-shaped value, an equality between two collections built by the same code, a check made
      before the state it guards exists — the criterion says so, so the task beneath it can carry
      the warning into a reversal instruction

### Completeness

- [ ] Every public function/method in the module is specified
- [ ] Constructor behavior is specified (what it creates, what directories, what defaults)
- [ ] Serialization round-trips are specified if the module does I/O

### Build Order

- [ ] The coda carries a flat checkbox index of **every** task, in execution order, one line each
- [ ] Implementation precedes its tests in that order; verification is last
- [ ] The final entries run the suite and confirm every "Fails when" mutation was run and reverted

## Preamble Patterns by Module Type

Different module types benefit from different preamble structures:

### Utility Module (pure functions, no state)

Focus on: who calls each function and what threshold/parameter they pass.

```markdown
## Role in the System

Pure text similarity functions used by three callers for three different purposes.

**Callers and what they do with the output**:
- **`facts.py` — dedup gate**: Calls `text_similarity(candidate, existing)`. Compares against threshold.
- **`injection.py` — relevance ranking**: Calls `extract_keywords` on prompts and facts, then `jaccard_similarity`.

This module does not import config — it provides pure functions. Callers pass thresholds.
```

### Data Model Module (type definitions)

Use a table mapping each type to creator and consumer:

```markdown
## Role in the System

Type contracts for all structured data that flows between components.

**Who creates these objects and who consumes them**:

| Type | Created by | Consumed by |
|------|-----------|-------------|
| `Fact` | `facts.py` (after dedup) | `storage.py`, `injection.py` |
| `TaskState` | `extraction.py` (parsed) | `storage.py`, `injection.py`, `main.py` |
```

### I/O Module (storage, API clients)

Focus on: temporal flow — who calls what at start vs end of cycle:

```markdown
## Role in the System

All disk I/O for the project directory. Only module that reads or writes persistent files.

**Who calls it and when**:
- **`main.py`** (start of turn): Calls `read_state()` and `read_facts()` to load context.
- **`main.py`** (end of turn): Calls `write_state()` and `write_facts()` after processing.
- **`injection.py`** (indirectly): Main loop calls `read_recent_conversation(n)` and passes result.
```

I/O modules are the most common place a concurrency decision is owed — locks, atomic writes, and
files other processes also touch all outlive a single call.

### Builder/Transformer Module (complex assembly)

Focus on: input sources and output destination:

```markdown
## Role in the System

Builds the curated context that replaces conversation history. Constructs a markdown document
containing project info, task state, and relevance-ranked facts.

**Who calls it**: `main.py` calls `build()` once per turn, after loading from disk, before work phase.
**What it receives**: ProjectInfo from `storage`, TaskState from `storage`, facts from `storage`, user prompt, conversation history.
**Who consumes the output**: `work.py` prepends injection text to the API call. `main.py` reads metadata for display and metrics.
```

### Config/Foundation Module

Focus on: who reads from it (everyone) and the design rationale:

```markdown
## Role in the System

Foundational module — loaded once at startup, read by every other component.

**Who calls it**: `main.py` calls `load_config()` at startup.
**Who consumes the output**: Every module reads from `Config` but never writes to it. Key consumers:
- `injection.py` reads `config.budgets.*` and `config.injection.*`
- `work.py` reads `config.limits.work_max_tool_calls`
```

## Language Adaptation

The examples in these references are Python because they read clearly; the methodology is
language-agnostic. Adapt file paths, type syntax, test commands, module structure and naming to the
project's own idiom.

**When the language lacks the construct a precision requirement names, translate the requirement —
never drop it.** This is the failure that matters, and it is not a syntax problem. These references
state the precision bar in Python terms ("function signatures have type annotations"), and an agent
that cannot find "type annotations" in the target language tends to retreat into prose — which is
exactly the vagueness the requirement existed to prevent. The requirement is *an unambiguous
interface contract*, and every language has one:

| Where the Python form doesn't fit | Translate to |
|---|---|
| C / C++ | The header declaration, with exact types, ownership, and lifetime of every pointer parameter |
| Pro\*C | The `EXEC SQL` block's host-variable list and their declared types, plus the `sqlca` outcomes handled |
| Go | The exported signature plus the interface it satisfies, and which errors are returned as values |
| Rust | The signature with lifetimes and trait bounds spelled out, and the `Result`/`Error` variants |
| Shell / SQL | Named inputs, exit codes or result-set shape, and the exact failure outputs |

The level of specificity is what matters, not the syntax. A Go task must be as precise as a Python
one: `Modify HandlePayment to accept retryConfig RetryConfig` — not `Add retry support to the
handler`.
