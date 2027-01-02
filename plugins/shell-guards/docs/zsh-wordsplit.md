# zsh-wordsplit

zsh does not split an unquoted `$VAR` into words. Code written from bash habit
runs, returns an answer, and the answer is wrong.

## The pain

The agent's shell tool is usually called "Bash". It runs the user's login
shell, and on macOS that is zsh. Measured in zsh 5.9:

```
$ zsh -c 'ids="a b c"; n=0; for id in $ids; do n=$((n+1)); done; echo "loops: $n"'
loops: 1
$ zsh -c 'ids="a b c"; n=0; for id in ${=ids}; do n=$((n+1)); done; echo "with split: $n"'
with split: 3
```

Six dated cases on two machines between September and October 2026, each
first filed under a different name:

- `for id in $ORDER` passed 24 ids as one argument; the next tool failed with
  "File name too long".
- `for p in "owner repo 123"; do set -- $p; ...` left `$2` and `$3` empty. The
  API call that used them returned an error six times in one session and 404
  fourteen times in another. Both times the error was read as "this door is
  closed", which by our own rules meant "stop working on it". The door was
  open; the caller was broken.
- `$PIPESTATUS` is empty in zsh (the zsh name is `$pipestatus`). Together with
  an unquoted file list this produced two false red results of a leak check in
  one run.

The class had been diagnosed correctly after the first case and written to
memory. Five more cases followed.

## What it reports

Only when the shell is zsh (`options.shell`, default `auto` reads `$SHELL`).

| Check id | Shape |
| :- | :- |
| `zsh-wordsplit/for-list` | `for x in $VAR` where the list is exactly one bare variable |
| `zsh-wordsplit/set-args` | `set -- $VAR` |
| `zsh-wordsplit/pipestatus` | `$PIPESTATUS` or `${PIPESTATUS[0]}` |

## Command and real output

```
$ SHELL=/bin/zsh python3 scripts/shell_guard.py --check 'ids="a b c"; for id in $ids; do echo "item: $id"; done'
[shell-guards] warn zsh-wordsplit/for-list
  what: zsh does not split `$ids` into words: this loop runs once, with the whole value as one item.
  instead: Use `for x in ${=ids}` (zsh split), or an array: `items=(a b c); for x in $items`, or run the loop under `bash -c '...'`.

$ SHELL=/bin/zsh python3 scripts/shell_guard.py --check 'for id in ${=ids}; do echo "item: $id"; done'
[shell-guards] nothing to report
```

## How it works

For each simple command the guard looks at the words as written. A word counts
as a bare variable only if its raw text is exactly `$NAME` or `${NAME}`:
quoted forms, `${=NAME}`, `${NAME[@]}`, `$@`, `$*` and `$(...)` do not match.
Well-known single-value variables (`HOME`, `PWD`, `OLDPWD`, `TMPDIR`, `USER`,
`SHELL`, `HOSTNAME`, `LOGNAME`) are skipped.

It stays silent when the command switches splitting on for itself
(`setopt shwordsplit`, `emulate sh`) and for anything inside `bash -c '...'`,
because that text is run by bash.

## Limits

- `auto` trusts `$SHELL`. If the harness runs a different shell than the
  login shell, set `"shell": "zsh"` or `"bash"` in the settings.
- Not seen: a command kept in a variable (`$GIT status`), a variable used as
  several arguments (`ls $FLAGS`), a loop list with more than one word
  (`for f in $A $B`). They break the same way.
- The guard does not know the value. `for x in $ONE_WORD` is reported although
  it happens to work.

## Turn it off or make it block

```json
{ "rules": { "zsh-wordsplit": "off" } }
```

Or force the shell: `{ "options": { "shell": "bash" } }` silences it as well.
