---
name: diagnose-crash
description: >
  Diagnose why a program crashed, from the crash record the operating system
  kept (a systemd-coredump core on Linux, a crash report on macOS), and find the
  fault and how to fix it, whichever project owns it.
  Use when a process has segfaulted, aborted, or otherwise dumped core, when asked
  why an application crashed or disappeared, or when a "Process crashed:" desktop
  notification is acted on. Triggers: crash, segfault, SIGSEGV, SIGABRT, core dump,
  coredumpctl, crash report, .ips, "why did X crash", "X keeps crashing",
  backtrace symbolization.
---

# Diagnosing a Crash

Work from evidence. The goal is an honest account of what happened, and of
where the fault lives and how to fix it — not a plausible-sounding story.

The method below holds on every system. Where to find the evidence differs by
platform, so first identify the platform and read its notes alongside this file.

## Identify the platform

Check the machine itself, not what you expect it to be:

- **Linux with systemd-coredump** (`coredumpctl` exists): read
  [`linux.md`](linux.md). `/etc/os-release` names the distribution, which
  decides where debug symbols come from.
- **macOS** (`uname -s` prints `Darwin`): read [`macos.md`](macos.md).
- **An Omarchy system** (`/etc/os-release` has `ID=omarchy`): Omarchy is Arch
  Linux underneath, so `linux.md` applies. [`omarchy.md`](omarchy.md) is read
  only if the fault turns out to lie in Omarchy's own code or configuration.
- **Anything else** — Linux without systemd-coredump, the BSDs, Windows: this
  skill has no notes for it. Say so, apply the method below with the platform's
  own tools, and be explicit about what you could not check.

## Establish the facts

Start from the crash record for the process: its signal or exception, its
backtrace, and the **command line** it was started with. The command line
usually reveals what the program was working on when it died, which is often the
whole answer. Note who started it — a desktop session, a service, a terminal, a
background agent — since that says whose work it was.

List the other recent crashes. Repeated crashes of the same program, or several
programs dying together, point somewhere different than a single failure does.

## Rule out the boring causes first

Check resource exhaustion before blaming the program: memory, and the system
log for the kernel killing processes under memory pressure. A process killed for
memory is not a bug in that process.

## Correlate against the timeline

The crash timestamp is the most underused piece of evidence. Compare it against:

- **Filesystem mtimes.** A directory or file whose mtime lands on the same second
  as the crash strongly suggests what triggered it.
- **The system log** around that moment, for related warnings from the same or
  neighbouring processes.
- **Recent package or system updates.** A crash that starts right after an update
  points at the update.
- **Records kept by whatever drove the process** — a build log, a test runner's
  output, an agent's session log — when one exists.

## Read the whole record, not just frame 0

Thread stacks other than the crashing one show what work was **in flight** —
thumbnailers, image loaders, IPC readers, GPU queues. That context often explains
the trigger even when the crashing frame itself cannot be symbolized.

Read the panic or assertion message when there is one: a language runtime that
aborts on purpose (a Rust panic, a C++ `std::terminate`, a failed `assert`)
usually wrote why, to the terminal and often into the process's memory too.

Note any third-party code in the address space: file-manager or browser
extensions, plugins, out-of-tree drivers. In-process third-party code is a common
crash source and worth flagging — but do not pin blame on it without evidence
that it is actually implicated.

## Symbolize when you can

The platform notes say how. Two rules hold everywhere:

- A core, or any extracted copy of process memory, is a verbatim copy of the
  process's memory and can hold passwords, tokens, and private documents. Write
  it to a fresh private temporary path rather than a predictable shared one, and
  delete it when you are done.
- Many programs ship no debug symbols. When frames stay unresolved, say so —
  never invent function names to fill the gap. An unsymbolized stack still has
  shape: which library each frame belongs to, and whether the crash came from a
  signal handler, a main loop, or a worker thread.

## Report

1. What crashed, and what it was doing at the time.
2. The most likely mechanism — separating clearly what the evidence **proves**
   from what you are **inferring**.
3. Whether any user data was lost, and where it can be recovered from. Check the
   trash before concluding anything is gone.
4. **Where the fault lives and how to fix it.** Name the component that holds
   the defect — the program's own code, a library it links, a plugin loaded into
   it, a driver, the system's configuration, or the code or test that drove it —
   down to the file and function when the source is at hand. State the fix there,
   and any workaround that avoids the crash until the fix lands.
5. Whether it is likely to recur, and under what conditions.

Be straight about the limits of the evidence. If the cause is genuinely
ambiguous, say so rather than assembling confidence out of guesswork.

**Leave the system as you found it.** Diagnosis reads; it does not fix, tidy, or
reconfigure. The one thing to clean up is your own: delete any copy of process
memory you extracted.

## Routing the fault

Who owns the faulty code decides where the fix goes.

- **The user's own code, or work running on their behalf** (a project checkout,
  a test run, a background agent's job): name the place to change and the
  change. If a session or agent was driving the process, say which one, and
  whether the crash was the expected outcome of its work, such as a bug
  reproduction, or an accident.
- **A third-party project**: name it, and its issue tracker if known. Search
  that tracker for an existing report and say what you find. Filing there is
  the user's decision; offer the finished title and body, never file unasked.
- **The operating system or distribution itself**: the same as a third-party
  project, with the distribution's own tracker. On an Omarchy system, when the
  fault lies in Omarchy's own code or configuration, read
  [`omarchy.md`](omarchy.md) before offering to file anything.
