# macOS

Where the evidence lives on macOS. The method is in [`SKILL.md`](SKILL.md).

macOS does not keep core dumps by default. What it keeps for every crash is a
**crash report**: an `.ips` file written by ReportCrash, which holds what
`coredumpctl info` holds on Linux and usually more — exception type, signal,
the crashing thread, every thread's stack, the loaded images with their
addresses, and often the abort message.

## The crash record

```bash
ls -lt ~/Library/Logs/DiagnosticReports/ | head        # the user's processes
ls -lt /Library/Logs/DiagnosticReports/ | head         # system processes
```

Files are named `<process>-<date>-<time>.ips`. Older ones move into a `Retired/`
subdirectory. Console.app shows the same reports under Crash Reports.

An `.ips` file is two JSON documents: a one-line header (process name, OS
version, incident id), then the full report. Read it with:

```bash
tail -n +2 <report>.ips | python3 -c 'import json,sys; r=json.load(sys.stdin); print(json.dumps({k: r[k] for k in ("procPath","exception","termination","asi","faultingThread") if k in r}, indent=1))'
```

Fields that answer the first questions:

- `procPath` and `parentProc`: what ran, and who started it. The report does
  not record the full command line; `parentProc`, the timeline, and the logs of
  whatever drove the process have to supply it.
- `exception` (`type` such as `EXC_BAD_ACCESS` or `EXC_CRASH`, `signal` such as
  `SIGSEGV` or `SIGABRT`) and `termination`.
- `asi` ("application specific information"): abort messages, assertion text,
  and often a Rust or Swift panic message.
- `faultingThread`, then `threads[]` with each thread's `frames[]`, and
  `usedImages[]` mapping each frame's `imageIndex` to a library and its load
  address.

## Boring causes

Memory pressure on macOS ends in a jetsam kill, which leaves a
`JetsamEvent-<date>.ips` report in the same directories instead of a crash
report for the process. Check for one near the crash time, and the current state
with `memory_pressure` or `vm_stat`.

## Timeline

```bash
log show --start "YYYY-MM-DD HH:MM:SS" --end "YYYY-MM-DD HH:MM:SS" --predicate 'process == "<name>"'
log show --start "…" --end "…" --predicate 'eventMessage CONTAINS[c] "<name>"'
```

`log show` covers the unified log (the journal's counterpart) and is slow over
wide ranges; keep the window to a minute or two. Software updates are in
`/Library/Receipts/InstallHistory.plist`, or `softwareupdate --history`;
Homebrew's in `brew log` and the mtimes under `$(brew --prefix)/Cellar`.

## Symbolizing

Frames in Apple's own libraries arrive already symbolized in the report. A
third-party or locally built binary's frames are symbolized only if its symbols
were available when the report was written. To resolve one afterwards, with the
binary, or its `.dSYM`, from the same build:

```bash
atos -o <binary or .dSYM/Contents/Resources/DWARF/binary> -arch arm64 -l <image load address> <frame address>
```

The load address is the image's `base` in `usedImages[]`; the frame address is
`base + imageOffset`. Use `-arch x86_64` on an Intel Mac or for a Rosetta
process. A rebuilt binary has different addresses and will not match.

If a core does exist — only when core dumps were enabled (`ulimit -c unlimited`
in the crashing shell, written to `/cores/core.<pid>`) — read it with
`lldb <binary> -c /cores/core.<pid>`, then `bt all`. Cores are large and hold
the process's memory: delete them when done.

## Trash

The user's trash is `~/.Trash`; external volumes keep theirs in `.Trashes` at
the volume's root.
