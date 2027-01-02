# broad-search

A recursive search that starts at the top of the disk or at the home folder.

## The pain

`find / -name "*.log"` and `grep -r token ~` walk every mounted volume, every
cloud-synced folder and every cache. From our logs:

- October 2026, a Windows machine with Git Bash. Five `find /` processes were
  still alive after the agent's task had been moved to the background and
  stopped, holding a large number of open file handles.
- The same day, a `grep -rl` over the whole home folder outlived the session
  that started it: the harness moved it to the background at second 120 and
  the process kept running.
- A week later, a recursive grep over a settings folder ran for two minutes
  before the harness moved it to the background.

The machine is slow for everyone while such a search runs, and the agent that
started it has moved on without the answer.

## What it reports

| Check id | Shape |
| :- | :- |
| `broad-search/find` | `find /`, `find ~`, `find $HOME`, `find /mnt/c`, `find .` when the working directory is the home folder |
| `broad-search/grep` | `grep -r`, `-R`, `--recursive` with the same start folders |
| `broad-search/rg` | `rg PATTERN ~`, `rg PATTERN /` |

A start folder is "broad" when it is the filesystem root, a drive root (`C:\`,
`/c`, `/mnt/c`, `/cygdrive/c`), the home folder, the folder that holds all
home folders, or a folder listed in `options.broad_roots`.

## Command and real output

```
$ python3 scripts/shell_guard.py --check 'find ~ -name "*.log"'
[shell-guards] warn broad-search/find
  what: `find` would walk `~` recursively: that is the home folder.
  instead: Start from the project folder or the one folder you mean, or add a depth limit (`-maxdepth 2`). To locate a file by name on the whole machine, use the system index (`mdfind -name`, `locate`).

$ python3 scripts/shell_guard.py --check 'find ~ -maxdepth 2 -name "*.log"'
[shell-guards] nothing to report

$ python3 scripts/shell_guard.py --check 'grep -rn TODO /'
[shell-guards] warn broad-search/grep
  what: `grep` would walk `/` recursively: that is the filesystem root.
  instead: Start from the project folder or the one folder you mean, or add a depth limit (`-maxdepth 2`). To locate a file by name on the whole machine, use the system index (`mdfind -name`, `locate`).
```

## How it works

For `find`, the start folders are the words before the first expression
(`-name`, `(`, `!`). For `grep`, the first non-option word is the pattern
unless `-e` or `-f` is given; the rest are paths. For `rg` the same, with its
own options that take a value. No path means the working directory. Each
start folder is expanded (`~`, `$HOME`) and compared with the broad list.

Silent when: `find` has `-maxdepth N` or `rg` has `--max-depth N` with
N up to `options.max_depth_ok` (default 2); `find` uses `-prune`; `grep` is not
recursive; the start folder cannot be resolved.

## Limits

- `find / ... -prune` is never reported, whatever is pruned. The guard cannot
  tell a careful prune from a useless one.
- Not covered: `ls -R`, `du`, `fd`, `tree`, `rsync`, and Python or Node code
  that walks the disk (`os.walk`, `glob("**")`).
- A start folder in a variable (`find "$ROOT"`) is not judged.
- Large folders below the home folder (a photo library, a synced drive) are
  not known to the guard. Name them in `broad_roots`.
- Written after a Windows incident, tested only on macOS. See the plugin
  README, "What is not verified yet".

## Turn it off or make it block

```json
{ "rules": { "broad-search": "off" } }
```

Add your own heavy folders:

```json
{ "options": { "broad_roots": ["/srv/archive", "~/Dropbox"] } }
```
