# shell-guards

Seven guards that read a shell command before an agent runs it and say what
will go wrong. It is a PreToolUse hook for the Bash tool in Claude Code and a
command-line check you can call from anything else.

Every guard here exists because the mistake happened to us in practice, more
than once. Each page under `docs/` starts with that case.

By default a guard only warns: the command runs, and the agent gets a note
with the problem and a safer form. A guard blocks only what you switch to
`block` in the settings file.

## The guards

| Guard | What it catches | Page |
|---|---|---|
| `pipe-exit-code` | `npm test \| tail -5 && git push`: the status is the status of `tail`, a failed test run looks green | [docs/pipe-exit-code.md](docs/pipe-exit-code.md) |
| `zsh-wordsplit` | `for id in $ids` in zsh runs once with the whole string; bash-only `$PIPESTATUS` | [docs/zsh-wordsplit.md](docs/zsh-wordsplit.md) |
| `bare-cd` | `cd build && make` in the session shell moves the working directory of later commands | [docs/bare-cd.md](docs/bare-cd.md) |
| `broad-search` | `find`, `grep -r` or `rg` started at `/`, the home folder or a folder you list as too large | [docs/broad-search.md](docs/broad-search.md) |
| `heredoc-code` | a code file written from an unquoted heredoc, where the shell rewrites `$`, backticks and backslashes | [docs/heredoc-code.md](docs/heredoc-code.md) |
| `destructive` | recursive `rm` of the root or home, `rm -rf "$VAR"/*`, `git reset --hard`, `git clean -f`, `git stash`, forced push, `dd`/`mkfs`, recursive `chmod`, `curl \| sh` | [docs/destructive.md](docs/destructive.md) |
| `write-outside-workspace` | a write that lands outside the folders you allow, or on a protected path such as `~/.ssh/*` | [docs/write-outside-workspace.md](docs/write-outside-workspace.md) |

Seven guards, 24 checks. `python3 scripts/shell_guard.py --list` prints every
check id with its current mode.

## Install

Needs Python 3.9 or newer as `python3`. Standard library only.

Claude Code:

```
/plugin marketplace add tonydzi/agent-plugins
/plugin install shell-guards@agent-plugins
```

To try it without installing, from a clone of this repository:

```
claude --plugin-dir plugins/shell-guards
```

Then ask the agent to run `cd /tmp && ls`. It should get this note and the
command should still run:

```
[shell-guards] warn bare-cd/top-level
  what: `cd /tmp` runs in the session shell: the working directory of later commands changes, or is reset, without notice.
  instead: Wrap it in a subshell: `(cd /tmp && your-command)`, or pass the folder to the tool: `git -C DIR`, `make -C DIR`, `npm --prefix DIR`.
```

Codex and other agents: the catalog entry installs the files, but whether
Codex runs `hooks/hooks.json` is not verified (see below). The command-line
check works anywhere.

## Use from the command line

```
$ python3 scripts/shell_guard.py --check 'npm test | tail -5 && git push'
[shell-guards] warn pipe-exit-code/chained
  what: `&&` after `npm | tail` reads the status of `tail`, not of `npm`: a failure of `npm` is not seen.
  instead: Run the command without the pipe and read its status first, or start with `set -o pipefail;`, or write the output to a file and format the file afterwards.
```

Exit code: 0 for nothing found or warnings only, 2 when a finding is in
`block` mode. `--json` prints findings as JSON, `--cwd DIR` sets the folder
the command would run in, `--config FILE` picks a settings file.

## Settings

Without a settings file every check is in `warn` mode. To change that, copy
[`shell-guards.example.json`](shell-guards.example.json) (its folders are
invented) to one of these places. The first one found is used:

1. the path given with `--config`
2. the path in `$SHELL_GUARDS_CONFIG`
3. `<project>/.claude/shell-guards.json`
4. `~/.config/shell-guards/config.json`

```json
{
  "default_mode": "warn",
  "rules": {
    "destructive/rm-root": "block",
    "write-outside-workspace/protected": "block",
    "zsh-wordsplit": "warn",
    "broad-search/rg": "off"
  },
  "options": {
    "allowed_roots": ["${PROJECT_DIR}", "~/work/acme-shop-docs"],
    "protected_paths": ["~/.ssh/*", "*/.env"],
    "broad_roots": ["/srv/archive"]
  }
}
```

- `rules` maps a guard name or a check id to `off`, `warn` or `block`. A check
  id wins over its guard name.
- `options` holds everything about your own folders and tools: `shell`
  (`auto`, `zsh`, `bash`), `allowed_roots`, `allow_temp`, `protected_paths`,
  `broad_roots`, `max_depth_ok`, `runners`, `code_extensions`. Each guard page
  names the options it reads.

If the settings file is missing at a path you named, or is not valid JSON, the
hook says so in every note and falls back to the defaults. That means your
`block` rules are not applied until you fix the file.

### When the guard itself breaks

By default the hook fails open: broken input, an internal error or an unusable
settings file never stops a command. A guard should not halt work because of
its own bug. The price is that such a call is not protected.

Set `SHELL_GUARDS_STRICT=1` in the environment to turn this around: then
broken input, a guard that crashes on the command, or an unusable settings
file cancels the call until it is fixed.

## How it works

`scripts/shellguards/parse.py` is a small quote-aware reader: it splits a
command into segments, pipelines, redirects and heredocs and tracks subshell
depth. It does not run anything and does not expand variables. Guards look at
what a segment does, not at substrings, so `echo "rm -rf /"` and
`git commit -m "cd build"` are not reported.

`scripts/shell_guard.py` loads the settings, runs the guards and prints either
a note for the agent (exit 0) or a refusal (exit 2).

## Tests

```
python3 -m unittest discover -s tests     # 60 tests
python3 tests/mutants.py                  # 50 deliberately broken variants
```

Every check has a dangerous command that must be reported and a look-alike
safe command that must stay silent; a false alarm fails the test the same way
a miss does. `tests/mutants.py` breaks the code in 50 places, one at a time,
and expects the tests to fail each time. Measured on macOS, Python 3.9:
60 tests pass, 50 of 50 broken variants are caught.

## Guards we run that are not published here

These exist in our own setup and are not in this plugin, because they depend
on our layout or are not cleaned up yet:

- a write lease between parallel agents editing the same folder
- full escape analysis of heredoc bodies (this plugin only checks the delimiter)
- `find` path mangling under MSYS on Windows
- a guard for files dropped straight into the home folder
- a check that command output does not print secrets
- GPU device ordering, antivirus-triggering spawns, silent waits
- linting of `--help` flags before a tool is called
- edits inside receive-only synced folders
- patterns for settings files, `ssh` and data exfiltration

## What is not verified yet

- **Windows.** Not run at all. `hooks/hooks.json` calls `python3`, which is
  often `python` there, and drive-letter paths are not handled.
- **Linux.** Not run. Nothing is macOS-specific by design, but that is a
  design claim, not a measurement.
- **Codex.** The catalog entry exists; whether Codex runs the hook was not
  tested.
- **Claude Code versions.** The hook was tested live on 2.1.358 only, in
  `warn` and in `block` mode, through `--plugin-dir`.
- **The shell reader is not a shell.** Aliases, functions, `eval`, variables
  that hold a command, and commands built at run time are invisible to it.
  Each guard page lists its own gaps.
- **The broken variants are hand-written**, so 50 of 50 says the tests catch
  those 50, not that they catch everything.
- **Review by other models.** Three rounds, five other model
  families in total (OpenAI, Mistral, Moonshot, Alibaba, Google) plus a
  second Anthropic reader. Every round found new misses or false alarms:
  3 in the first, 2 in the second, 13 in the third. All 18 were reproduced,
  fixed and pinned by a test; a 19th (`cp -t DIR file`) is an open issue. One reviewer found nothing in any round. The
  fixes of the third round were not read by another model, and a count that
  grows from round to round says more commands of this kind exist. One
  reviewer argued that a guard should fail closed by default; it fails open
  by default and closed with `SHELL_GUARDS_STRICT=1`.

## License

MIT, see the repository root.
