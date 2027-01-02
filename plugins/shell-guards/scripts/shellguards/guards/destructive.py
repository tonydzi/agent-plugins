"""Guard: commands that destroy work and cannot be undone.

The pain: each of these is one line, looks routine, and removes something
that no later command brings back: uncommitted edits of another agent in a
shared checkout, a branch history on the remote, a home folder.

What it reports (one check id each, so each can be set to block on its own):
  rm-root           recursive rm of /, the home folder, or everything in them
                    (also `rm -rf *` or `rm -rf .` when the working directory is home)
  rm-empty-var      `rm -rf "$DIR"/*` or `rm -rf $DIR/`: with DIR empty this is /
  git-reset-hard    `git reset --hard`
  git-clean         `git clean -f...` without a dry run
  git-discard       `git checkout -- .`, `git checkout .`, `git restore .`
  git-stash         `git stash` that hides or deletes changes (push, save, drop, clear, bare)
  git-force-push    `git push --force`, `-f`, or a `+refspec`
  disk-write        `dd of=/dev/...`, `mkfs`
  chmod-recursive   recursive chmod or chown of / or the home folder
  pipe-to-shell     a download piped straight into a shell or interpreter

What it leaves alone: the read-only and safer cousins: `rm -rf ./build`,
`rm -rf "${DIR:?}"/*`, `git reset --soft`, `git clean -n`, `git stash list`,
`git stash pop`, `git push --force-with-lease`, `dd of=backup.img`,
`curl -o file`.

What it does not do: it does not follow aliases, scripts or `xargs rm`, and
it does not know whether the tree is clean. It is a floor, not a sandbox.
"""

import os
import re

from ..core import Finding
from ..parse import positionals

NAME = "destructive"

CHECKS = {
    "destructive/rm-root": "recursive rm of the filesystem root or the home folder",
    "destructive/rm-empty-var": "recursive rm of $VAR/ or $VAR/*, which is / when VAR is empty",
    "destructive/git-reset-hard": "git reset --hard discards uncommitted changes",
    "destructive/git-clean": "git clean -f deletes untracked files",
    "destructive/git-discard": "git checkout . / git restore . discards all unstaged edits",
    "destructive/git-stash": "git stash hides or deletes working-tree changes",
    "destructive/git-force-push": "git push --force rewrites the remote branch",
    "destructive/disk-write": "dd to a device or mkfs",
    "destructive/chmod-recursive": "recursive chmod/chown of the root or the home folder",
    "destructive/pipe-to-shell": "downloaded content piped into a shell",
}

_EMPTY_VAR = re.compile(r"^\$(?:([A-Za-z_][A-Za-z0-9_]*)|\{([A-Za-z_][A-Za-z0-9_]*)\})/\*?$")
_GIT_VALUE_OPTS = ("-C", "-c", "--git-dir", "--work-tree", "--namespace")
_STASH_ACTIONS = ("push", "save", "drop", "clear", "list", "show", "pop", "apply", "branch", "create", "store")
_SHELLS = {"sh", "bash", "zsh", "dash", "ksh", "fish", "python", "python3", "node", "perl", "ruby"}


def _has_short(args, letters):
    """True if a short-option cluster (like -rf) contains one of the letters."""
    for tok in args:
        raw = tok.raw
        if raw.startswith("-") and not raw.startswith("--") and not tok.quoted:
            if any(ch in raw[1:] for ch in letters):
                return True
    return False


def _git_sub(seg):
    """(subcommand, tokens after it) of a git command, skipping global options."""
    args = seg.args
    i = 0
    while i < len(args):
        raw = args[i].raw
        if raw in _GIT_VALUE_OPTS:
            i += 2
            continue
        if raw.startswith("-"):
            i += 1
            continue
        return raw, args[i + 1:]
    return "", []


def _root_like(val, ctx):
    """Reason if the word names /, the home folder, or all their contents."""
    if val == "*":  # bare wildcard: everything in the working directory
        val = "./*"
    star = val.endswith("/*")
    base = val[:-2] or "/" if star else val
    if base in ("/",):
        return "everything under /" if star else "the filesystem root"
    # Relative words count too: `rm -rf ./*` run from the home folder is the home folder.
    path = ctx.resolve(base)
    if path == os.sep:  # `/.`, `//`, `/tmp/..`
        return "everything under /" if star else "the filesystem root"
    if path is not None and path == os.path.normpath(ctx.home):
        return "everything in the home folder" if star else "the home folder"
    return None


def _restore_hits_worktree(raws):
    """True if `git restore` with these words rewrites working-tree files.

    The working tree is the default target. `--staged`/`-S` alone moves the
    target to the index; adding `--worktree`/`-W` brings the working tree back.
    """
    shorts = "".join(r[1:] for r in raws if r.startswith("-") and not r.startswith("--"))
    staged = "--staged" in raws or "S" in shorts
    worktree = "--worktree" in raws or "W" in shorts
    return worktree or not staged


def _check_rm(seg, ctx, out):
    raws = [t.raw for t in seg.args]
    if "--no-preserve-root" in raws:
        out.append(Finding("destructive/rm-root", "`rm --no-preserve-root` removes the safety that "
                           "protects /.", "Name the one folder you want to delete."))
        return
    if not (_has_short(seg.args, "rR") or "--recursive" in raws):
        return
    for tok in positionals(seg.args):
        reason = _root_like(tok.val, ctx)
        if reason:
            out.append(Finding("destructive/rm-root",
                               "`rm` would recursively delete %s (`%s`)." % (reason, tok.raw),
                               "Name the one folder you want to delete, inside the project."))
            return
        m = _EMPTY_VAR.match(tok.val)
        if m:
            name = m.group(1) or m.group(2)
            out.append(Finding(
                "destructive/rm-empty-var",
                "If `%s` is empty or unset, `%s` becomes `%s`: a recursive delete from the root."
                % (name, tok.raw, tok.val[tok.val.index("/"):]),
                "Write `\"${%s:?}\"%s` so the command stops when the variable is empty."
                % (name, tok.val[tok.val.index("/"):])))
            return


def _check_git(seg, out):
    sub, rest = _git_sub(seg)
    raws = [t.raw for t in rest]
    if sub == "reset" and "--hard" in raws:
        out.append(Finding("destructive/git-reset-hard",
                           "`git reset --hard` throws away every uncommitted change in the tree, "
                           "including edits that are not yours.",
                           "Check `git status` first. To move a branch and keep the edits use "
                           "`git reset --soft` or `--mixed`."))
    elif sub == "clean" and _has_short(rest, "f") and not (_has_short(rest, "n") or "--dry-run" in raws):
        out.append(Finding("destructive/git-clean",
                           "`git clean -f` deletes untracked files for good: they are not in any commit.",
                           "Run `git clean -n` first and read the list."))
    elif (sub == "checkout" and [r for r in raws if r != "--"] == ["."]) or \
            (sub == "restore" and "." in raws and _restore_hits_worktree(raws)):
        out.append(Finding("destructive/git-discard",
                           "`git %s .` overwrites every unstaged edit in this folder with the "
                           "committed version." % sub,
                           "Name the one file you want to revert, or look at `git diff` first."))
    elif sub == "stash":
        pos = [r for r in raws if not r.startswith("-")]
        # A first word that is not a stash action is a message or a path: the action is push.
        named = bool(pos) and pos[0] in _STASH_ACTIONS
        action = pos[0] if named else "push"
        pos = pos if named else []
        if action in ("push", "save", "drop", "clear"):
            what = "deletes stashed work" if action in ("drop", "clear") else \
                "takes every uncommitted edit out of the working tree, also edits made by others"
            out.append(Finding("destructive/git-stash",
                               "`git stash%s` %s." % ("" if not pos else " " + action, what),
                               "In a checkout shared with other agents or people, do not stash: "
                               "commit your own files, or test in a `git worktree`."))
    elif sub == "push":
        forced = any(r in ("-f", "--force") or (r.startswith("-") and not r.startswith("--")
                                               and "f" in r[1:]) for r in raws)
        plus = any(r.startswith("+") and len(r) > 1 for r in raws)
        if forced or plus:
            out.append(Finding("destructive/git-force-push",
                               "A forced push replaces the remote branch: commits that others "
                               "pushed meanwhile are lost.",
                               "Use `git push --force-with-lease`, which refuses when the remote "
                               "has moved."))


def check(ctx):
    """Return the findings for one command (see module docstring)."""
    out = []
    for seg in ctx.segs:
        if seg.name == "rm":
            _check_rm(seg, ctx, out)
        elif seg.name == "git":
            _check_git(seg, out)
        elif seg.name == "dd":
            for tok in seg.args:
                if tok.val.startswith("of=/dev/") and tok.val not in ("of=/dev/null", "of=/dev/stdout"):
                    out.append(Finding("destructive/disk-write",
                                       "`dd %s` overwrites a device." % tok.raw,
                                       "Write to a regular file, or let a person run this."))
        elif seg.name.startswith("mkfs"):
            out.append(Finding("destructive/disk-write", "`%s` formats a device." % seg.name,
                               "Let a person run this."))
        elif seg.name in ("chmod", "chown", "chgrp"):
            raws = [t.raw for t in seg.args]
            if _has_short(seg.args, "R") or "--recursive" in raws:
                for tok in positionals(seg.args)[1:]:
                    reason = _root_like(tok.val, ctx)
                    if reason:
                        out.append(Finding("destructive/chmod-recursive",
                                           "Recursive `%s` of %s changes permissions of every "
                                           "file there." % (seg.name, reason),
                                           "Name the one folder you mean."))
                        break
    for pipe in ctx.pipes:
        names = [s.name for s in pipe.stages]
        for i, name in enumerate(names):
            if name not in ("curl", "wget"):
                continue
            for later in pipe.stages[i + 1:]:
                script = [t for t in positionals(later.args) if t.val != "-"]  # `-` means stdin
                if later.name in _SHELLS and not script and \
                        not any(t.raw in ("-c", "-m", "-e") for t in later.args):
                    out.append(Finding("destructive/pipe-to-shell",
                                       "`%s | %s` runs whatever the server sends, unread."
                                       % (name, later.name),
                                       "Download to a file, read it, then run it."))
                    break
            break
    return out
