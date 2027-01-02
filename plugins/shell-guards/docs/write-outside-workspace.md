# write-outside-workspace

A shell command that writes outside the folders the agent was given, or into
a file you marked as protected.

## The pain

- December 2026. A sandbox rule denied writes to a notes folder by the path
  people type. The folder was a symlink to another volume, the rule compared
  the real path, and so it stopped nothing: a test that was supposed to be
  sealed put a real message into a shared outbox. This is why this guard
  resolves symlinks on both sides before it compares.
- September 2026, the design lesson. An earlier internal version treated a
  shell command as a write to its whole working folder. In one day it
  produced 198 blocks, 69% of them for a folder and not for a file, and it
  stopped 36 sessions, including plain reads. The version here judges only the
  paths a command names, and only where the command visibly writes.

## What it reports

| Check id | Shape |
| :- | :- |
| `write-outside-workspace/outside` | a write target that resolves outside every allowed root |
| `write-outside-workspace/protected` | a write target that matches `options.protected_paths`, even inside an allowed root |

A write target is: the file after `>`, `>>`, `&>`; every argument of `tee`,
`rm`, `rmdir`, `unlink`, `touch`, `mkdir`, `truncate`, `mv`; the destination
of `cp`, `ln`, `install`, `rsync`; the files of `sed -i`; `dd of=`.

Allowed roots are `options.allowed_roots` (default: the project folder) plus,
when `options.allow_temp` is true, the system temp folders and the session
scratchpad. `/dev/null` and other `/dev` files are always fine.

## Command and real output

Run in the invented project `/Users/sam/work/shop`:

```
$ python3 scripts/shell_guard.py --check 'sed -i "s/debug=1/debug=0/" ~/other-project/app.conf'
[shell-guards] warn write-outside-workspace/outside
  what: `sed` writes to `~/other-project/app.conf` (resolves to `/Users/sam/other-project/app.conf`), outside the allowed folders.
  instead: Write inside the project or a temp folder. If this folder is meant to be writable, add it to allowed_roots in the settings.

$ python3 scripts/shell_guard.py --check 'echo TOKEN=abc >> .env'
[shell-guards] warn write-outside-workspace/protected
  what: `echo` writes to `.env`, which matches protected_paths in the settings.
  instead: Leave this file to its owner, or remove the pattern from protected_paths if the agent is meant to edit it.

$ python3 scripts/shell_guard.py --check 'echo done > logs/run.log'
[shell-guards] nothing to report
```

## How it works

1. Collect the write targets of each simple command (list above).
2. Expand a leading `~`, `$HOME`, `${HOME}`. Join a relative path with the
   working directory from the hook input.
3. Skip what cannot be judged: a path that still holds a variable or a
   command substitution, a wildcard in a folder part, a relative path when
   the command itself contains `cd`, `pushd` or `popd`.
4. Match against `protected_paths` (fnmatch patterns).
5. Resolve symlinks of the target and of every allowed root, then test
   whether the target lies under one of them.

## Limits

- It reads the command line. A program that writes on its own
  (`python3 build.py`, `npm install`, `make`) is not seen. In December 2026 a
  "trial run on a copy" wrote to a live database because of a mistyped
  environment variable name; this guard would not have caught that.
- `cp -t DIR`, `tar -C`, `unzip -d`, `git clone DIR`, `curl -o`, `wget -O` and
  editors are not in the list of writers yet.
- Targets with variables are skipped, so `rm -rf "$SOMEWHERE/x"` is not judged
  here.
- Not verified on Windows; drive-letter paths and Git Bash `/c/...` paths are
  likely to be misjudged.

## Turn it off or make it block

```json
{ "rules": { "write-outside-workspace": "off" } }
```

Typical tuning, with invented folders:

```json
{
  "rules": { "write-outside-workspace/protected": "block" },
  "options": {
    "allowed_roots": ["${PROJECT_DIR}", "~/work/acme-shop-docs"],
    "protected_paths": ["~/.ssh/*", "~/.aws/*", "*/.env", "*/secrets/*"]
  }
}
```
