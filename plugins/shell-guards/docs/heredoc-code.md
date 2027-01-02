# heredoc-code

A code file written through a heredoc whose delimiter is not quoted. The shell
rewrites the body before it reaches the file.

## The pain

Measured in bash:

```
$ cat demo.sh
cat <<EOF
name = "$NOPE"
path = "C:\\\\temp"
EOF
$ bash demo.sh
name = ""
path = "C:\\temp"
```

The variable is gone and half of the backslashes are gone. Redirect that into
`check.py` and the write succeeds; the file is simply not the code that was
typed. It fails later, often in someone else's hands.

From our logs: the class was first written down in August 2026 ("write code
with the file tool, not with a heredoc"). On one day in September it fired
seven times in a single session, the next day three more times, in three
different files; one of them was a test file that stopped parsing because
the backslashes in it had collapsed. A guard was added, and four more cases
followed within a week, because its pattern did not know uppercase escapes
such as `C:\Users`. The rule in memory had not been applied once.

## What it reports

| Check id | Shape |
| :- | :- |
| `heredoc-code/unquoted-delimiter` | `cat > file.py <<EOF`, `cat <<EOF > file.sh`, `cat <<EOF \| tee file.js`, when the body holds something the shell rewrites |

"Something the shell rewrites" is: `$name`, `${...}`, `$(...)`, backticks, and
the backslash pairs an unquoted heredoc consumes (`\\`, `\$`, `` \` ``, backslash
at end of line).

## Command and real output

The command has line breaks, so it is shown as the agent would send it:

```
cat > check.py <<EOF
name = "$USER"
print(f"hello {name}")
EOF
```

```
[shell-guards] warn heredoc-code/unquoted-delimiter
  what: The heredoc that writes `check.py` has an unquoted delimiter `EOF`, so the shell rewrites the body before it reaches the file: `$...` is expanded.
  instead: Quote the delimiter (`<<'EOF'`), or create the file with the agent's file-writing tool instead of the shell.
```

The same command with `<<'EOF'`:

```
[shell-guards] nothing to report
```

## How it works

The reader records every heredoc: its delimiter, whether the delimiter was
quoted (`'EOF'`, `"EOF"`, `\EOF`), its body, and the command it belongs to.
The guard reports when all three hold: the delimiter is unquoted, the body
contains something from the list above, and the command redirects (`>`, `>>`)
or pipes to `tee` into a file whose extension is in `options.code_extensions`.

## Limits

- Escaping lost above the shell is not seen: if the tool call's JSON already
  turned `\n` into a line break, a quoted delimiter does not help. The safe
  habit is still the file-writing tool.
- Expansion is sometimes intended (a script generated from a template with
  `$VERSION`). The guard cannot know; it warns.
- Only the segment that carries `<<` and a directly following `tee` are
  checked. `cat <<EOF | sed ... > x.py` is not reported.
- Files without a known code extension (`Makefile`, `Dockerfile`, `.yaml`) are
  not reported. Add extensions in the settings.

## Turn it off or make it block

```json
{ "rules": { "heredoc-code": "off" } }
```
