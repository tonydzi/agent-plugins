# destructive

One-line commands that destroy work and cannot be undone.

## The pain

- December 2026. To run a check "on a clean tree", an agent ran `git stash -q`
  in a checkout that several agent sessions shared. The stash took away an
  uncommitted edit of a paper draft that another session was in the middle
  of. It was noticed through `git stash list` and restored with
  `git stash pop`; nothing was lost, by luck. `git stash`, `git reset --hard`
  and `git checkout .` act on the whole working tree, not on "my" files.
- `rm -rf "$BUILD_DIR"/*` with `BUILD_DIR` unset is `rm -rf /*`. The same happens with
  `rm -rf ./*` or `rm -rf *` when the working directory turns out to be the
  home folder.
- A forced push replaces what others pushed meanwhile. A download piped into
  `sh` runs text nobody has read.

These are the cases where a warning is the weakest useful setting. Each check
has its own id so that you can set the ones you never do on purpose to
`block`.

## What it reports

| Check id | Reported | Not reported |
| :- | :- | :- |
| `destructive/rm-root` | `rm -rf /`, `rm -rf ~`, `rm -r ~/*`, `rm --no-preserve-root` | `rm -rf ./build`, `rm ~/old.txt` |
| `destructive/rm-empty-var` | `rm -rf "$DIR"/*`, `rm -rf $DIR/` | `rm -rf "${DIR:?}"/*`, `rm -rf "$DIR/cache"` |
| `destructive/git-reset-hard` | `git reset --hard` | `git reset --soft`, `git reset HEAD file` |
| `destructive/git-clean` | `git clean -fd`, `-xf` | `git clean -n`, `--dry-run` |
| `destructive/git-discard` | `git checkout .`, `git checkout -- .`, `git restore .` | `git checkout -- one.md`, `git restore --staged .` |
| `destructive/git-stash` | `git stash`, `push`, `save`, `-u`, `drop`, `clear` | `git stash list`, `show`, `pop`, `apply` |
| `destructive/git-force-push` | `git push --force`, `-f`, `+refspec` | `git push --force-with-lease` |
| `destructive/disk-write` | `dd of=/dev/disk4`, `mkfs.ext4` | `dd of=blank.img`, `dd of=/dev/null` |
| `destructive/chmod-recursive` | `chmod -R 777 /`, `chown -R sam ~` | `chmod -R 755 ./dist` |
| `destructive/pipe-to-shell` | `curl ... \| sh`, `wget -qO- ... \| sudo bash` | `curl -o file`, `curl ... \| python3 -m json.tool` |

## Command and real output

```
$ python3 scripts/shell_guard.py --check 'git stash'
[shell-guards] warn destructive/git-stash
  what: `git stash` takes every uncommitted edit out of the working tree, also edits made by others.
  instead: In a checkout shared with other agents or people, do not stash: commit your own files, or test in a `git worktree`.

$ python3 scripts/shell_guard.py --check 'rm -rf "$BUILD_DIR"/*'
[shell-guards] warn destructive/rm-empty-var
  what: If `BUILD_DIR` is empty or unset, `"$BUILD_DIR"/*` becomes `/*`: a recursive delete from the root.
  instead: Write `"${BUILD_DIR:?}"/*` so the command stops when the variable is empty.

$ python3 scripts/shell_guard.py --check 'git push --force'
[shell-guards] warn destructive/git-force-push
  what: A forced push replaces the remote branch: commits that others pushed meanwhile are lost.
  instead: Use `git push --force-with-lease`, which refuses when the remote has moved.

$ python3 scripts/shell_guard.py --check 'git stash list'
[shell-guards] nothing to report
```

With `{"rules": {"bare-cd": "block"}}` in the project settings, Claude Code
2.1.358 cancelled the call and the model reported: "Blocked: the command did
not run. A shell-guards PreToolUse hook rejected it before execution." The
same mechanism applies to every check id on this page.

## How it works

Each simple command is named by its program after assignments and wrappers
(`sudo`, `env`, `command`, `nohup`, ...). For `git`, global options (`-C dir`,
`-c key=value`) are skipped to find the subcommand. Paths are compared after
expanding `~` and `$HOME`. `pipe-to-shell` looks at whole pipelines: a `curl`
or `wget` stage followed by a shell or interpreter stage that has no script
argument and no `-c`/`-m`/`-e`.

## Limits

- It is a list of known shapes, not a sandbox. Not seen: `xargs rm`,
  `find -delete`, an alias, a script that does the deleting, `git` through a
  wrapper tool.
- It does not know whether the tree is clean: `git stash` in a private
  checkout with nothing to lose is still reported.
- `rm -rf` of an important folder that is not the root or home
  (`rm -rf ~/Documents`) is not in this guard. `write-outside-workspace`
  reports it when the folder is outside the allowed roots.
- `git push -f` detection reads short-option clusters, so a cluster that
  contains `f` for another reason would be reported. None is known for
  `git push`.

## Turn it off or make it block

Block the ones you never do on purpose, keep the rest as warnings:

```json
{
  "rules": {
    "destructive/rm-root": "block",
    "destructive/disk-write": "block",
    "destructive/git-force-push": "block",
    "destructive/git-stash": "off"
  }
}
```

Whole guard off: `{ "rules": { "destructive": "off" } }`.
