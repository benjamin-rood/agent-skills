# Phase-Scoping Design Documents

## Why Phase-Scope

A design document describes the entire system. Implementation happens in phases. If an implementing agent sees the full design doc, it will drift toward future-phase work: building scaffolding for features not yet needed, importing modules that don't exist yet, or making design decisions that should be deferred.

A phase-scoped design reference contains ONLY what the current phase implements. It's not a summary — it's a curated subset with explicit boundaries.

## The Two Framing Statements

Every phase-scoped design doc opens with these two statements. They are the guardrails that prevent drift:

```markdown
> **Scope**: This document covers only what Phase N implements: [list of modules].
> [List of what is NOT in scope] are Phase N+1 or later.
> If something is described here but not in a spec, do not implement it.

> **Authority**: The individual spec documents are the implementation contracts.
> This document is background context for resolving ambiguity.
> When they conflict, the spec wins.
```

The scope statement is a positive boundary (what's in) and a negative boundary (what's out). The authority statement prevents the design doc from being treated as an implementation spec.

## What to Keep

### Architecture diagrams — annotated

Keep the system's structural diagrams but annotate which components belong to the current phase and which are future. This gives the implementing agent the "shape of the hole" — it can see where its module fits in the larger system without being tempted to build the adjacent modules.

```
│   ┌─────────────┐    ┌─────────────┐    ┌─────────────┐         │
│   │    DISK     │───▶│   INJECT    │───▶│    WORK     │         │
│   │             │    │             │    │  (Phase 2)  │         │
│   │ state.json  │    │ (Phase 1)   │    │             │         │
```

### Data formats and storage schemas — complete

Keep ALL data format definitions, even those consumed by future-phase modules. The current phase needs to write data that future phases will read. If the storage format is incomplete, Phase 2 will need schema migrations.

Add a note explaining why:
```markdown
Note: The full schema is defined in Phase 1 even though some fields are only consumed
by Phase 2+ modules. This is intentional — the data layer is complete from day one
so that future modules can read their data without schema changes.
```

### Configuration schema — complete

Same reasoning as data formats. The config system should be complete in Phase 1. Future modules read their parameters from it without config changes.

### Responsibility split — reorganized

Replace the original "our code vs LLM" split (or equivalent) with a "current phase vs future phase" split. This is the single most useful diagram for preventing drift:

```
│   PHASE 1 BUILDS                      PHASE 2+ BUILDS          │
│   ──────────────                      ────────────────          │
│   • Config loading + validation       • Work executor           │
│   • All data model types              • Tool handlers           │
│   • Token estimation + truncation     • Streaming renderer      │
```

### Algorithms that span phases

If Phase 1 implements the algorithm but Phase 2 calls it, keep the algorithm description but note the phase split:

```markdown
## Correction Zones

This algorithm is implemented by `text_utils.py` (Phase 1, similarity calculation)
and consumed by `facts.py` (Phase 2, applies thresholds). The data model and threshold
config are Phase 1:
```

## What to Cut

### Execution flows for future phases

Work phase loops, streaming state machines, main loops, exploration flows — any runtime behavior that the current phase doesn't implement. These are the primary source of drift.

### System prompts

Prompt engineering is typically a late-phase activity. Including prompts in an early phase design doc tempts the agent into building prompt management infrastructure.

### UX details

Streaming renderers, terminal formatting, progress indicators, CLI subcommands — unless the current phase specifically implements these.

### Validation gates for future phases

Keep the validation gates for the current phase's exit criteria. Remove gates for transitions between future phases.

### Implementation order

The implementation order from the original design doc is replaced by each spec's §Build Order and Verification coda. Remove it to prevent confusion about sequencing.

### "Not in scope" lists for the overall MVP

These describe what the full product won't have. Replace with a focused "What This Phase Does NOT Build" section.

## The Negative Boundary Section

The most important addition is the closing section that explicitly lists everything the agent should NOT build:

```markdown
## What Phase N Does NOT Build

The following are Phase N+1 or later. Do not implement any of these:

- Work executor (agentic tool-use loop)
- Tool handlers (read_file, write_file, edit_file, bash)
- Streaming renderer
- Main loop + slash commands
- System prompts
- CLI argument parsing (config defines the mapping, but main.py parses args)
```

Be specific. "Don't build future features" is too vague. List every module or component by name. If something is partially in-scope (e.g., "config defines CLI flag mappings but main.py parses args"), say so explicitly.

## The Phase Is Also the Endorsement Unit

Two things in `SKILL.md` are scoped to the phase rather than to a single spec, and phase-scoping is
what makes them meaningful:

- **Summary endorsement.** Every spec in the phase gets its `## Summary` written first, and the set
  is presented for an explicit yes on the Approach lines before any Test Gates or contract text
  exists. A phase is the unit a false premise propagates across — that is why the gate sits here
  and not per spec.
- **Cross-spec consistency.** The five checks run over the phase's specs as a set.

Both assume the phase is a *coherent slice of one system*. Scoping it well is what makes them work.

## A Phase Whose Specs Share Nothing Is Mis-Scoped

`SKILL.md`'s cross-spec review notes that any single check may be legitimately empty — a phase of
pure utility modules reads no config, so the config check is honestly N/A, and padding it would be
worse than leaving it empty.

**But if all five checks come back empty, that is a finding about this document, not a clean pass.**
A phase whose specs share no dependency edge, no config parameter and no data type was grouped by
convenience rather than by the architecture. Take it back to the design doc and re-cut the boundary:
either these components belong to different phases, or a shared piece was left out of the scope.

## Process

1. Start with the full design document
2. List every section/component and mark it as: current phase, future phase, or shared (needed by both)
3. For "current phase" items: keep as-is or with minor annotation
4. For "shared" items: keep but annotate the phase boundary
5. For "future phase" items: remove entirely
6. Add the two framing statements at the top
7. Add the negative boundary section at the bottom
8. Review: read through and ask "could an agent see this and start building something not in a spec?" If yes, cut or annotate further.
9. Sanity-check the cut: do the phase's components actually share dependencies, types, or config? If not, see the section above.

## Checklist

- [ ] Scope statement present with positive and negative boundaries
- [ ] Authority statement present (spec wins over design doc)
- [ ] Diagrams annotated with phase labels
- [ ] Data/config schemas complete (not trimmed to current phase)
- [ ] Responsibility split reorganized as current vs future phase
- [ ] No execution flows for future-phase components
- [ ] No system prompts (unless current phase)
- [ ] No UX details (unless current phase)
- [ ] "What This Phase Does NOT Build" section present with specific module/component names
- [ ] No "not in scope (MVP)" list from original design doc
- [ ] The phase's specs share at least one dependency edge, data type, or config parameter — if
      none do, the boundary is wrong (see above)
- [ ] For any phase after the first: components that already exist are identified as such, so their
      specs are written as modification specs (Current State + Change Boundary) rather than greenfield
