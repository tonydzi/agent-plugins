# pipe-exit-code

The exit code of a pipeline is the exit code of its last stage. When the last
stage is `tail`, `head` or `tee`, that code is almost always 0, whatever
happened before the pipe.

## The pain

Measured in bash:

```
$ bash -c 'false | tail -1; echo "status: $?"'
status: 0
```

Two cases from our own logs:

- July 2026. A pre-commit secret check was written as
  `if git diff --cached | grep -nE '<patterns>' | head -10; then`. The status the
  `if` read was the status of `head`, so the condition carried no information
  about the diff. A secret reached a public repository, and three later
  sessions repeated the same wrong conclusion from the same line.
- July 2026, four days later. `python install.py | tail -5 && ... && deploy_apply.py`
  on a machine where `python` did not exist (exit 127). `tail` returned 0, `&&`
  went on, and the deploy step recorded "done". Nothing had been installed.

The rule "do not read `$?` after a pipe" had been written down after the first
case. It stopped nobody, including its author. A check that runs before the
command does.

## What it reports

| Check id | Shape |
| :- | :- |
| `pipe-exit-code/status-read` | `cmd \| tail -3; echo $?` |
| `pipe-exit-code/chained` | `cmd \| tail -3 && next` or `\|\| next` |
| `pipe-exit-code/condition` | `if cmd \| head -5; then`, also `while`, `until`, `elif` |
| `pipe-exit-code/final-runner` | the whole command ends with a build or test runner piped into a formatter, so the tool call itself reports the formatter's status |

## Command and real output

```
$ python3 scripts/shell_guard.py --check 'python3 install.py | tail -5 && python3 deploy.py'
[shell-guards] warn pipe-exit-code/chained
  what: `&&` after `python3 | tail` reads the status of `tail`, not of `python3`: a failure of `python3` is not seen.
  instead: Run the command without the pipe and read its status first, or start with `set -o pipefail;`, or write the output to a file and format the file afterwards.

$ python3 scripts/shell_guard.py --check 'pytest -q 2>&1 | tail -5'
[shell-guards] warn pipe-exit-code/final-runner
  what: The command ends with `pytest | tail`, so the tool call reports the status of `tail`. If `pytest` fails, the call still looks successful.
  instead: Run the command without the pipe and read its status first, or start with `set -o pipefail;`, or write the output to a file and format the file afterwards.

$ python3 scripts/shell_guard.py --check 'set -o pipefail; pytest -q 2>&1 | tail -5'
[shell-guards] nothing to report
```

## How it works

The command is split into pipelines with a quote-aware reader
(`scripts/shellguards/parse.py`). A pipeline is reported only when all of this
holds:

1. It has two or more stages and the last one is a formatter: `tail`, `head`,
   `tee`, `cat`, `sort`, `uniq`, `wc`, `sed`, `awk`, `cut`, `tr`, `column`,
   `less`, `more`, `fmt`, `nl`, `fold`, `rev`, `tac`.
2. The first stage is not a pure text source (`echo`, `printf`, `cat`, `ls`,
   `true`, `yes`, `seq`, `date`, `pwd`).
3. The status is used: `$?` in the next command, `&&` or `||` after it, an
   `if`/`while`/`until` in front of it, or it is the last thing in the command
   and starts with a program from `options.runners` (or a `./script`).

It stays silent when the command contains `pipefail`, `PIPESTATUS` or
`pipestatus` anywhere, and for `... || true`.

## Limits

- `grep` as the last stage is never reported. Its status is a real answer
  (found or not found), but it still hides a crash of the producer:
  `crashing-cmd | grep -q x` reads as "not found".
- `final-runner` knows only the programs in `options.runners`. A custom build
  tool piped into `tail` is not reported until you add it.
- A pipeline inside `$(...)`, backticks or `bash -c '...'` is not read.
- `pipefail` anywhere in the command silences the guard, even if it is set
  after the pipeline.

## Turn it off or make it block

In the settings file (see the plugin README for where it lives):

```json
{ "rules": { "pipe-exit-code": "off" } }
```

One check only: `{ "rules": { "pipe-exit-code/final-runner": "off" } }`.
To block instead of warn: `"block"`.
