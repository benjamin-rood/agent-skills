---
name: progress-table
description: >
  Write a progress update as a table or small graph instead of prose, so the
  reader gets the state of the work at a glance. Use when asked for a progress
  update, status, "what progress", "where are we", a recurring status report,
  or when long-running work (runs, builds, sweeps, migrations, reviews) has
  several parts in different states. Triggers: progress, status update,
  "update the table", "give me a table", "quick update", scoreboard, tracker.
---

# Progress updates as tables and graphs

The goal is high signal per line: the reader sees what is done, what is running,
what is next and what the results are, without reading a paragraph. Use this for
any update on work with more than two parts. A single fact needs one sentence,
not a table.

## The shape of an update

1. **One outcome sentence first.** What is finished, what is not, and anything
   that needs the reader. Example: "Two of six benchmarks done; one is slower than
   expected; nothing needs you."
2. **One table.** One row per unit of work, in the order the work happens.
3. **One health line** if resources matter: the two or three numbers that decide
   whether the work can continue (free disk, free memory, load, queue depth).
4. **One line for what happens next and when the next update is due.**

Nothing else. No narration of what you did to get the numbers, no history of
earlier updates, no restating of the task.

## The table

Columns, in this order, and only these unless the work needs another:

| Unit of work | Size | Status | Result |

- **Unit of work**: a name the reader recognises, spelled out (not an internal
  code, an abbreviation or a row number). A cell with a bare identifier is a
  defect, because the reader has to look it up. Write "BFCL multi-turn missing
  function", not "bfcl-mt-mf".
- **Size**: the denominator (items, tasks, files, cases). It lets the reader judge
  the result and the time left.
- **Status**: exactly one of `done`, `running` (add progress: "14 of 30"), `queued`,
  `blocked` (add the reason), `failed` (add the reason), `not started`. A running
  row carries elapsed time only when it is unusual.
- **Result**: the number, in the unit the reader judges it by (0.875, 8 of 10, 42 s).
  Empty until there is one. If a result has a known caveat, put a short caveat in
  the same cell ("1.0 on its own scorer, 0.8 re-scored"); the full caveat goes
  below the table only if it changes what the reader would decide.

Rules that keep it dense:

- Sort by the order of work, not by importance. Completed rows stay (the table is
  the running record); do not collapse them into a count.
- Put a baseline or comparison in a column ("Baseline", "Now", "Change") instead
  of in sentences. Compare like with like: same sample, same settings.
- Round to the precision the sample supports. Ten items do not support three
  decimals.
- Mark a changed cell since the last update with a trailing `*` and say so once,
  or add a "Changed" line listing the rows. Use this for repeated updates so the
  reader finds what moved.
- Never leave a failed or invalid row out. A row that was thrown away still
  appears, with the reason.

## When a graph is better

Use a graph when the reader must see a trend or a comparison across many values:
scores for several models, a metric over time, a distribution. Use a table when
the reader must read exact values or states.

- In a terminal, draw it as text: a bar per row, scaled to a fixed width, the
  value printed at the end. Same scale on every bar.

  ```
  Small local model     ███████████████████▌ 0.97
  Large hosted model    ████████████████████ 1.00
  Mid-size hosted model ███████████████████▌ 0.99
  ```

- When a page or artifact is asked for, use the `dataviz` skill; label the axes
  with units, start bar charts at zero, and keep the table beside it so exact
  values stay readable.
- One chart makes one comparison. Do not stack several comparisons into one.

## Recurring updates

When asked to repeat an update on an interval ("every 30 minutes until it is
done"):

- Start a background timer (`sleep N` as a background Bash command, which wakes
  the session when it ends), re-measure from the files and processes themselves
  at each tick, and post the whole table again with the rows that moved marked.
- Re-measure; never copy the previous table forward. State that comes from the
  conversation rather than the machine goes stale.
- Stop when every row is `done`, `failed` or `blocked` with nobody left to unblock
  it, and say that the series has ended. Do not schedule a timer after the last
  update.
- A tick with nothing changed still posts the table, with one line saying nothing
  moved and why that is expected; silence reads as a stall.

## Measure before you write

Every cell comes from a read of the real state: a log, a result file, a process
list, a count. If you cannot measure a cell, write `unknown` and say what you need
to find out; never fill it from memory or from what you expect.

## Do not

- Do not describe a table's contents in prose that repeats it.
- Do not use a table to hide an important caveat; if a result is invalid or
  inflated, say so in the outcome sentence.
- Do not put more than about twelve rows in one table; group related rows under a
  single named row or split into two tables with headings.
- Do not use colour, emoji or decoration as a signal; the words in the Status
  column are the signal.
