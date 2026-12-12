# Linux with systemd-coredump

Where the evidence lives on a Linux system whose crashes are caught by
systemd-coredump. The method is in [`SKILL.md`](SKILL.md).

## The crash record

```bash
coredumpctl info <pid>     # signal, command line, cgroup/unit, per-thread stacks
coredumpctl list           # every recorded crash: one-off or pattern?
```

The `Control Group` and `Unit` lines in `coredumpctl info` say who started the
process: a desktop app's scope, a systemd service, a terminal, a background job.

The stacks in `coredumpctl info` are symbolized only as far as the binary's own
symbols reach. The core itself is kept only while the `Storage:` line says
`present`; older entries show `missing`.

## Boring causes

```bash
free -h
journalctl -k --since "<crash time - 5min>" --until "<crash time>" | grep -iE "oom|killed process"
```

A process killed by the OOM killer dies with SIGKILL and leaves no core.

## Timeline

```bash
journalctl --since "<crash time - 1min>" --until "<crash time + 1min>"     # system
journalctl --user --since "<crash time - 1min>" --until "<crash time + 1min>"   # user session
```

Recent package updates: on Arch and its derivatives, `/var/log/pacman.log`; on
Debian and Ubuntu, `/var/log/apt/history.log`; on Fedora, `dnf history`.

The program's own stderr — where a panic or assertion message goes — usually
reaches the journal only for services. For anything else, look for the message
in the core:

```bash
strings -n 12 "$core" | grep -iE "panicked|assert|terminate|fatal"
```

## Symbolizing

```bash
core=$(mktemp -t crash-XXXXXX.core)
trap 'rm -f "$core"' EXIT
coredumpctl dump <pid> --output="$core"
gdb -q <executable> "$core" -batch -ex 'set debuginfod enabled on' -ex 'thread apply all bt'
```

gdb fetches debug symbols from the debuginfod servers named in
`DEBUGINFOD_URLS`. Most distributions' `debuginfod` package sets it from a file
in `/etc/debuginfod/`; check it is set before relying on it. If it is not, set it
for the distribution `/etc/os-release` names (or its `ID_LIKE`):

| Distribution | Server |
|---|---|
| Arch Linux, and derivatives such as Omarchy | `https://debuginfod.archlinux.org` |
| Fedora | `https://debuginfod.fedoraproject.org` |
| Debian | `https://debuginfod.debian.net` |
| Ubuntu | `https://debuginfod.ubuntu.com` |
| openSUSE | `https://debuginfod.opensuse.org` |

A program you or a tool built locally — a `cargo` or `cmake` build, a test
binary — has no debuginfod entry; its symbols, if any, are in the binary itself,
which `coredumpctl info` already used. Rust symbols appear mangled
(`_RNv…`); `rustfilt` or `c++filt` demangles them, and the readable parts of
the mangled name (crate, module, function) can be read directly.
