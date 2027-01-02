# bare-cd

`cd` outside a subshell changes where the session's later commands run.

## The pain

An agent runs `cd docs && make html`. What happens next depends on the
harness, and both outcomes were seen:

- The session stays in `docs`. Every later relative path is now counted from
  there. In November 2026 this happened three times in two days on one
  machine; the last one was `cd projects/some-tool && some-cli debug ...`,
  after which the app showed the subfolder as the primary working directory.
- The harness silently puts the session back in the start folder. The next
  command, written for `docs`, runs somewhere else. While this plugin was being
  built, the harness printed "Shell cwd was reset" after four commands in one
  session.

Neither is an error. The command exits 0, and the wrong folder shows up
later, as a missing file or as a write in the wrong place.

## What it reports

| Check id | Shape |
| :- | :- |
| `bare-cd/top-level` | `cd`, `pushd` or `popd` that runs in the session shell itself |

## Command and real output

```
$ python3 scripts/shell_guard.py --check 'cd build && make'
[shell-guards] warn bare-cd/top-level
  what: `cd build` runs in the session shell: the working directory of later commands changes, or is reset, without notice.
  instead: Wrap it in a subshell: `(cd build && your-command)`, or pass the folder to the tool: `git -C DIR`, `make -C DIR`, `npm --prefix DIR`.

$ python3 scripts/shell_guard.py --check '(cd build && make)'
[shell-guards] nothing to report
```

The same warning as Claude Code 2.1.358 showed it to the model, in a clean
folder with the plugin loaded (the model quoted it back word for word):

```
[shell-guards] warn bare-cd/top-level
  what: `cd /tmp` runs in the session shell: the working directory of later commands changes, or is reset, without notice.
  instead: Wrap it in a subshell: `(cd /tmp && your-command)`, or pass the folder to the tool: `git -C DIR`, `make -C DIR`, `npm --prefix DIR`.
```

## How it works

The reader counts subshell parentheses. A `cd` at depth 0 is reported. A `cd`
inside `( ... )`, inside `$( ... )`, or inside a quoted string such as
`bash -c 'cd x && make'` is not at depth 0 and is left alone. At most one
finding per command.

## Limits

- `{ cd x; make; }` is reported, correctly: braces do not start a subshell.
- A `cd` inside a shell function or a sourced script is not seen.
- The guard does not check whether the target is inside the project. A `cd`
  to the folder the session is already in is still reported.

## Turn it off or make it block

```json
{ "rules": { "bare-cd": "off" } }
```
