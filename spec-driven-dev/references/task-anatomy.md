# Task Anatomy Reference

**Tasks live inside their spec**, as `#### Tasks` blocks under the contract sections they implement
— not in a separate `TASKS_NN.md`, and not gathered into one section at the end.
`spec-anatomy.md` has the whole-file template; `SKILL.md` §Why the tasks live inside the spec has the
reasoning, and is worth reading before changing anything here. This reference covers how an
individual task block is written.

## Template

A block sits directly beneath the contract text it implements:

```markdown
### Error Handling

| Failure | Behaviour |
|---------|-----------|
| … six rows … |

#### Tasks

- [ ] **N.11** One test per row of the table above — 6 rows, 6 tests.
      **Done when**: 6 tests exist and pass.
      **Fails when**: deleting any single row's precondition turns exactly that row's test red.
```

and the spec ends with:

```markdown
## Build Order and Verification

- [ ] **N.1** Precondition: `SPEC_MM.foo()` exists as assumed
- [ ] **N.4** Implement `foo()`
- [ ] **N.5** Implement `bar()`
- [ ] **N.8** Implement the ranking algorithm
- [ ] **N.11** Failure-table tests — 6 rows, 6 tests
- [ ] **N.14**–**N.20** Criteria tests
- [ ] **N.21** `pytest tests/test_module.py -v` — all tests pass
- [ ] **N.22** Every "Fails when" mutation above was run, went red, and was reverted.
      Record the reversals.
```

⚠ **The index above is abbreviated to show the shape — a real one has no gaps and no ranges.**
Every task gets its own line, so that N.2 and N.3 missing from the list is a visible defect
rather than a plausible-looking elision. The worked example at the end of this file shows a
complete one.

**Why the build order is a separate section rather than the reading order.** The contract is
organised by concern — signatures, formats, errors, criteria — and construction cuts across all of
them. Interleaving buys adjacency, which is what stops a decomposition dropping a row; it does not
buy a sane execution sequence, so that is stated once, explicitly, at the end.

**Why it is a flat checkbox index and not a bare arrow sequence.** Interleaving scatters the tasks
by concern, so no single view shows the whole plan or its progress. One line per task, in execution
order, restores that at a glance. Keep each line short: the detail already exists upstream, and a
second copy is a second thing that can drift.

## Principles

### One unit of work per task

A task is one function, one dataclass, one constant, or one test. If describing the task requires the word "and", it's probably two tasks.

**Too coarse**: "Implement state and fact operations"
**Right size**: "Implement `read_state(self) -> TaskState | None`"
**Also right**: "Define `STOP_WORDS` as a frozenset of ~50 common English function words"

### Dependency order within a module

Tasks are ordered so that each task can be implemented and (conceptually) verified without tasks below it. This means:

1. Constants and type definitions first
2. Helper/utility functions before the functions that call them
3. Public API functions after their internal dependencies
4. Tests after all implementation tasks
5. Verification (full test suite run) last

Example ordering for a storage module:
```
5.1  fact_to_dict() — serialization helper
5.2  fact_from_dict() — deserialization helper
5.3  Storage.__init__() — constructor
5.4  _atomic_write() — internal helper
5.5  read_state() — uses nothing internal
5.6  write_state() — uses _atomic_write
5.7  clear_state() — simple deletion
...
5.20 Test: round-trip state
5.21 Test: round-trip facts
...
5.33 Verification: pytest tests/test_storage.py -v
```

### Implementation tasks before their tests — in the build order, not on the page

Interleaving puts each task beside the contract text it implements, so tasks no longer appear in
execution sequence: a test task under §Success Criteria sits below an implementation task under
§Function Signatures, but that is a fact about the contract's organisation, not an instruction.

**The §Build Order and Verification coda is what states the sequence**, and there implementation
precedes its tests, with verification last. Build the module, then prove it works.

This is the one thing the merged form gives up, and stating the order explicitly is the price. Do
not try to recover it by reordering the contract sections to match the build — that trades a
readable contract for a redundant one, and the coda is a dozen lines.

### Test tasks wire in gates that already exist

The gates were written before the contract, in `## Test Gates` (see `SKILL.md`). A test task's job
is therefore to **move an already-written assertion into the suite and confirm it now passes** — not
to invent a test at the end from the contract text, which is how a test becomes a paraphrase of the
thing it was supposed to check.

```markdown
- [ ] **3.9** Wire in the `jaccard both-empty` gate from §Test Gates as
      `tests/test_text_utils.py::test_jaccard_both_empty` *(gates: **jaccard both-empty is 0.0**)*
  - **Done when**: it passes.
  - **Fails when**: the both-empty guard is removed — the call raises `ZeroDivisionError`.
```

If wiring one in reveals the gate was wrong, fix it in `## Test Gates` **and** say so — a gate
silently rewritten to match the implementation is the failure the whole ordering exists to prevent.

### Tests decomposed from spec success criteria

Each success criterion in the spec becomes one or more test tasks. When the spec bundles multiple assertions into one criterion, split them:

**Spec says**: "Round-trip state: write then read returns identical TaskState. Missing files: read_state() returns None."

**Tasks beneath it**:
```
- [ ] 5.20 Test: round-trip state — write_state then read_state returns identical TaskState
- [ ] 5.21 Test: missing files — read_state() on nonexistent file returns None
```

### A gate is not done until it has been seen red

A test that passes whether or not the behavior exists is not a gate — it is a regression guard
wearing a gate's clothes, and it is worse than no test, because it manufactures confidence in the
session least able to notice.

So every test task carries **two** criteria, not one:

```
- [ ] **5.21** Test: personal scope excludes `.ctx/` wholesale when nothing under it is tracked.
  - **Done when**: the test passes.
  - **Fails when**: the tracked/untracked branch is made to emit `.ctx/local/` in both cases.
    Run that mutation, watch it go red, revert it, record the reversal in the commit message.
```

The "fails when" clause names a **specific single-line mutation** to the implementation. Writing it
is what forces the author to ask what the assertion actually discriminates — which is the question
that catches a vacuous gate before it ships, rather than a review pass catching it a spec later.

**Evidence this is worth the line.** In one project, some test tasks carried an explicit reversal
instruction and some did not, written by the same authors in the same session — a near-controlled
comparison. Every gate whose task carried the instruction held up under later independent review.
Two gates whose tasks did not could not fail at all; one of them stayed green while the entire
1037-test suite ran against a deliberately broken implementation, which is how it was eventually
found — a full year of ordinary test runs would not have surfaced it.

#### And the mutation is not enough on its own: check the degenerate implementation

The "fails when" clause asks *what breaks this test*. That is necessary and not sufficient, because
a gate can fail today for a reason that has nothing to do with the feature — and that case looks
exactly like a correct red step.

So ask the second question too: **would a degenerate implementation also satisfy this assertion?**
A no-op, an always-miss, an always-empty return, the first thing that compiles. If yes, the gate
proves nothing yet — tighten it until only the real feature can pass.

Found in practice on an in-memory LRU-cache spec: **three of five gates passed against the no-cache
implementation**, not because cache-preservation was correct, but because the assertions never
distinguished cached from uncached behaviour at all. A gate shaped *"N distinct keys → N backing
calls"* is satisfied perfectly by never caching anything. The fix is an assertion an uncached
implementation structurally cannot satisfy — *"a repeated key does NOT re-hit the backing store"*.

Run this check in both directions:

- **Gate fails today** → is it failing because the feature is absent, or for an unrelated reason
  (a missing fixture, a typo'd import, a different error entirely)? Read the actual failure output.
- **Gate passes today** → is this a legitimate regression gate, or does the assertion simply not
  test the thing it names?

#### Shapes that pass vacuously

Reach for the reversal instruction hardest when a test task's assertion has one of these shapes:

- **A substring check over a path or identifier.** Path-shaped values nest: `.ctx/local/` contains
  `.ctx/`, `user_id` contains `user`, `/api/v2/users` contains `/api/v2`. `assert ".ctx/" in text`
  is satisfied by the very value it was written to rule out. Assert the parsed list, the exact
  string, or the structured field — never the substring.
- **A comparison of collections that share a generator.** If both sides of an equality come from
  the same code path, the assertion tests that the path is deterministic, not that it is correct.
- **A collect-only or import-only check** standing in for a behavioral one, where the breakage
  being guarded is itself a lazy import.
- **A grep or scan scoped to the directory the change was made in**, which cannot see the case
  that motivated it.
- **A check that runs before the state it guards exists.** A post-condition asserted at setup time
  passes trivially. If the failure only manifests after some later event, the test has to stage
  that event.
- **An assertion a no-op satisfies.** Counting calls that a degenerate implementation makes just as
  often; asserting a return is well-formed without asserting it is *right*; checking a cache's
  interface exists rather than that it caches.

### Every success criterion names the test that gates it

The Success Criteria list and the test tasks beneath it are two views of one mapping, and the
mapping must be explicit in both directions — adjacency makes it easy to check and does not make it
automatic:

- **Spec → task**: each criterion names the test task number that gates it.
- **Task → spec**: each test task names the criterion it discharges.

A criterion with no task number is unimplemented — unless it is explicitly one of the other two
gating states below. A test task with no criterion is either undocumented coverage or scope creep —
both worth knowing before implementation starts.

This is cheap and it closes a specific gap: a spec can *anticipate* a failure mode in prose and the
test can still ignore it. One spec's success criteria said, in as many words, "compare content, not
just paths — a path-only comparison passes even when the block would differ", and the test written
against it compared paths. Nothing connected the two, so nothing noticed.

### Gating is three-state, and a task block says which

The three states — **Automated**, **Manual**, **Ungated** — are defined in `spec-anatomy.md`
§Gating is three-state, along with why two states silently absorb the third. What follows is only
what each looks like *as a task block*:

| State | The task block carries |
|---|---|
| **Automated** | The task, with its **Done when** and **Fails when** |
| **Manual** | The concrete procedure a human runs, labelled *Manual — no automated gate* |
| **Ungated** | One line naming the reason it is not gated |

A manual entry is still a task — it has a place in the build order and something a person does. What
it does not have is a mutation, because there is no assertion to invert:

```markdown
- [ ] **N.19** **Manual — no automated gate**: confirm the server's `finally` block does not run
      under the real client. Start the server, terminate the client, observe that no shutdown
      metrics file is written. Cannot be tested in-process: the client kills stdio servers rather
      than closing stdin, so no in-process harness reproduces it.
```

### The failure table is inherited row by row, and the count is checkable by eye

Every row of the Error Handling table gets a task, or is explicitly marked manual or ungated with a
reason. Not a summary, not "cover the error cases" — one row, one task.

**Adjacency is what makes this enforceable rather than aspirational.** A thirteen-row table with a
four-item enumeration beneath it is wrong on sight; the same two things in different files are not.
That exact mismatch shipped once: the missing row was a `$HOME` precondition specified in three
separate places in the contract, and it reached production with no implementation and no test,
because the enumeration was what the implementer worked from.

So the task points at the table and names the count — *"one test per row of the table above, 6
rows, 6 tests"* — rather than listing the rows again. Do the same for Edge Cases. Both sections
exist because someone thought hard about what goes wrong; a decomposition that drops them discards
that work at the one boundary where it was supposed to pay off.

### A task points at the contract above it; it never restates it

**This reverses a principle this reference used to state** — *"an agent working through the task
list should not need to flip back to the spec"* — and the reversal is the point, so do not restore
it. That principle mandated a copy, and a copy of something its author is not looking at is a
paraphrase. Paraphrases go lossy; pointers cannot.

The self-containment the old rule was reaching for is now supplied by *position*: the task sits
directly under the contract text it implements, so the executor is already looking at it.

**Bad** (restates, and can drop something): "Test the failure paths — `claude` absent, add fails,
unwritable exclude, unwritable CLAUDE.md"
**Good** (points, and cannot): "One test per row of the table above — 6 rows, 6 tests"

**Bad** (restates a signature that may drift from the one above it): "Implement `normalize(text)` —
lowercase, strip punctuation except `/` and `.`, strip commas/semicolons/colons/…"
**Good**: "Implement `normalize` exactly as signed above. **Done when**: `normalize("Foo, Bar.") ==
"foo bar."`"

**What a task may add that the contract does not have**: the done criterion, the "fails when"
mutation, the degenerate-implementation judgment, and the build-order position. Those are
decomposition judgments, not restatements — they are the reason this is a real authoring step
rather than a formatting pass.

### Numbering convention

`{spec_number}.{task_number}` — e.g., tasks in SPEC_03 are 3.1, 3.2, etc. This makes cross-referencing unambiguous across the full task set.

**Numbers are stable once written.** Insert with a letter suffix (`3.2a`); never renumber. Commit
messages, review records and the Build Order index all cite these.

### Verification is always last

Every spec ends with a verification task that runs the full test suite for that module. This is the
gate: if verification passes, the module is done. It lives in the §Build Order and Verification
coda, because it is the one task that belongs to no single contract section.

## Example: A Utility Module, Contract and Tasks Interleaved

Abbreviated — the contract text is cut to its first line in each section so the *shape* is visible.
Note that no task restates the signature above it, and that the test tasks sit under the criteria
they gate rather than in a block of their own.

````markdown
# Spec 03: Text Utilities (`src/project/text_utils.py`)

## Summary

**What this does:** Adds the pure text functions every other module's similarity logic will call.
**Why now:** Specs 04 (dedup) and 06 (ranking) both block on it.
**Approach:** Deterministic code, no model involvement. New module, no existing behaviour touched.
**What it does NOT do:** No stemming, no embeddings, no config — callers pass thresholds.
**Cost:** One module, five functions and a constant. Blocks Specs 04 and 06.

## Role in the System

Pure functions for normalization, tokenization, Jaccard similarity, and keyword extraction.
**Depends on**: SPEC_00 (scaffold).

## Test Gates

The six Success Criteria below were **named first**; these gates were then written against
them, before any of the contract. Greenfield: all six gates fail with
`ImportError: cannot import name … from project.text_utils` — the module does not exist.
A gate that does not fail here is a finding.

*(Three of the six are shown; the two `tokenize` gates and the `text_similarity` gate are cut
for brevity, as the contract text is. A real spec shows all six — one per Success Criterion,
no exceptions.)*

```python
def test_normalize_preserves_slash_and_dot():
    assert normalize("Auth/Config.PY") == "auth/config.py"

def test_jaccard_both_empty():
    assert jaccard_similarity(set(), set()) == 0.0      # settles: returns 0.0, does not raise

def test_extract_keywords_strips_stop_words():
    result = extract_keywords("Fix the auth token in the config")
    assert {"fix", "auth", "token", "config"} <= result
    assert "the" not in result and "in" not in result   # absence too — presence alone
                                                        # passes against an empty stop list
```

## Spec

### Data Definitions

`STOP_WORDS: frozenset[str]` — 49 common English function words: the, a, an, is, are, was,
were, in, on, at, to, for, of, and, or, but, not, with, from, by, this, that, it, as, be, has,
have, had, do, does, did, will, would, can, could, should, may, might, i, we, you, they, he,
she, its, our, my, your, their

#### Tasks

- [ ] **3.1** Define `STOP_WORDS` exactly as listed above.
      **Done when**: `len(STOP_WORDS) == 49` and it is a `frozenset`.

### Function Signatures

```python
def normalize(text: str) -> str: ...          # lowercase; strip all punctuation except / and .
def tokenize(text: str) -> set[str]: ...      # split normalized text on whitespace
def jaccard_similarity(a: set[str], b: set[str]) -> float: ...   # |∩| / |∪|; both empty → 0.0
def text_similarity(a: str, b: str) -> float: ...                # jaccard(tokenize(normalize(·)))
def extract_keywords(text: str) -> set[str]: ...                 # tokenize(normalize(·)) - STOP_WORDS
```

#### Tasks

One task per signature above, in the order given — five tasks, 3.2 through 3.6. Each implements
exactly the signature and behaviour comment beside it; none restates them here.

- [ ] **3.2** `normalize`. **Done when**: `normalize("Auth/Config.PY") == "auth/config.py"`.
- [ ] **3.3** `tokenize`. **Done when**: whitespace-only input returns `set()`.
- [ ] **3.4** `jaccard_similarity`. **Done when**: `(set(), set())` returns `0.0`, not a raise.
- [ ] **3.5** `text_similarity`. **Done when**: it calls 3.2 and 3.3 rather than re-implementing.
- [ ] **3.6** `extract_keywords`. **Done when**: `"the"` is absent from the result.

### Concurrency

No state outlives a call — every function here is pure and takes no module-level structure.
Nothing to decide. (Stated rather than omitted, so a reader knows it was considered.)

## Success Criteria

- **normalize preserves `/` and `.`**: `"Auth/Config.PY"` → `"auth/config.py"` *(gated by: 3.7)*
- **tokenize deduplicates**: a token repeated in the input appears once in the set *(gated by: 3.8)*
- **tokenize handles empty**: whitespace-only input → `set()` *(gated by: 3.8a)*
- **jaccard both-empty is 0.0** *(gated by: 3.9)*
- **text_similarity composes normalize + tokenize** *(gated by: 3.10)*
- **extract_keywords strips stop words** *(gated by: 3.11)*

#### Tasks

One test task per criterion above — six criteria, six tasks. The second `tokenize` criterion
was split out after the gates were written, so it takes the suffix `3.8a` rather than renumbering
what follows it (see §Numbering convention).

- [ ] **3.7** Wire in the `normalize` gate from §Test Gates; add
  `"hello, world! (test)"` → `"hello world test"` *(gates: **normalize preserves `/` and `.`**)*
  - **Done when**: it passes.
  - **Fails when**: `/` and `.` are added to the stripped-punctuation set.
    Asserting the exact string, not `"auth" in result` — the substring passes either way.

- [ ] **3.8** Wire in the `tokenize dedup` gate from §Test Gates
  *(gates: **tokenize deduplicates**)*
  - **Done when**: it passes.
  - **Fails when**: the return type is changed from `set` to `list` — the repeated token
    then appears twice. Asserting the set's length, not just membership: membership alone
    passes against a `list` that never deduplicates at all.

- [ ] **3.8a** Wire in the `tokenize empty` gate from §Test Gates
  *(gates: **tokenize handles empty**)*
  - **Done when**: it passes.
  - **Fails when**: the whitespace-only guard is removed — `"   ".split()` behaviour changes
    to return `{""}` rather than `set()`.

- [ ] **3.9** Wire in the `jaccard both-empty` gate from §Test Gates; add
  ({"a","b","c"}, {"b","c","d"}) → 0.5 *(gates: **jaccard both-empty is 0.0**)*
  - **Done when**: it passes.
  - **Fails when**: the both-empty guard is removed, so the call raises `ZeroDivisionError`.

- [ ] **3.10** Wire in the `text_similarity` gate from §Test Gates; add
  near-duplicate > 0.6, unrelated < 0.3 *(gates: **text_similarity composes normalize + tokenize**)*
  - **Done when**: it passes.
  - **Fails when**: `normalize` is dropped from the composition — without it,
    `"Auth/Config.PY"` and `"auth/config.py"` score 0.0 rather than 1.0.

- [ ] **3.11** Wire in the `extract_keywords` gate from §Test Gates
  *(gates: **extract_keywords strips stop words**)*
  - **Done when**: it passes.
  - **Fails when**: `STOP_WORDS` is emptied. Note this test asserts the *absence* of
    `the` and `in` as well as the presence of the keywords — presence alone passes
    against an empty stop list, which is the degenerate implementation here.

## Build Order and Verification

- [ ] **3.1** Define `STOP_WORDS`
- [ ] **3.2** `normalize`
- [ ] **3.3** `tokenize`
- [ ] **3.4** `jaccard_similarity`
- [ ] **3.5** `text_similarity`
- [ ] **3.6** `extract_keywords`
- [ ] **3.7** Wire in the `normalize` gate
- [ ] **3.8** Wire in the `tokenize dedup` gate
- [ ] **3.8a** Wire in the `tokenize empty` gate
- [ ] **3.9** Wire in the `jaccard both-empty` gate
- [ ] **3.10** Wire in the `text_similarity` gate
- [ ] **3.11** Wire in the `extract_keywords` gate
- [ ] **3.12** `pytest tests/test_text_utils.py -v` — all tests pass
- [ ] **3.13** Each of the six gates' "Fails when" mutations (3.7, 3.8, 3.8a, 3.9, 3.10, 3.11)
      was applied alone, observed red, and reverted; `git status` clean afterwards.
      Record which test caught which mutation.
````

Note what 3.7 and 3.11 have in common: both name the *shape* of the assertion, not just its
subject, because in both cases the obvious assertion would have passed vacuously. That is the
thinking the "Fails when" clause and the degenerate-implementation check are there to force.

## Sizing

**The spec unit is the module, and module boundaries come from the design doc's component
boundaries — not from a task count.** By the time you are writing tasks the scope question is
already settled architecturally, so nothing below is a target, a budget, or a splitting trigger.

The counts are **descriptive** — what specs of that complexity have tended to contain:

| Module complexity | Implementation tasks | Test tasks | Total |
|------------------|---------------------|-----------|-------|
| Simple utility (5-6 functions) | 6-8 | 4-6 | 10-14 |
| Data model (8-15 types) | 12-15 | 6-8 | 18-23 |
| Config/loader (schema + validation) | 12-16 | 12-16 | 24-32 |
| I/O layer (CRUD + serialization) | 18-22 | 12-14 | 30-36 |
| Builder/transformer (complex assembly) | 10-14 | 10-12 | 20-26 |

⚠ **Never merge two real tasks to come in under a count.** That attacks "one unit of work per task"
— the rule that actually matters — to satisfy a proxy that stops correlating with anything real the
moment tasks differ in size. If a simple utility needs nine implementation tasks, it needs nine.

**What a count far outside the range is**: a question about the **module boundary**, to take back to
the design doc — not a reason to reshape the spec. A spec running to ~40 tasks usually means the
component is doing two jobs; splitting the *module* is the fix, splitting the *spec* is not.

⚠ **And there is a floor.** Do not fragment a module into a spec per function. Every single task
trivially looks separable in isolation, so a rule that only asks "could this stand alone?"
degenerates to a spec per task — recreating the per-task-file bookkeeping treadmill one level up
(**56 progress-tracking commits against 51 delivery commits**, in the project that measured it). The
smallest spec is one module.

The ceiling is already handled and does not need a separate test: each spec's explicit
**Depends on** chain states what must be built first, which is a stated fact rather than a judgment
call about what could be picked up cold.
