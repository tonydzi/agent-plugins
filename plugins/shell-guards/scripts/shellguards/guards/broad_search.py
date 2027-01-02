"""Guard: recursive search that starts at the top of the disk or the home folder.

The pain: `find / -name "*.log"` or `grep -r token ~` walks every mounted
volume, cloud folder and cache. It takes minutes, floods the agent's context
with permission errors, and on a synced or network drive it can stall the
machine for everyone else.

What it reports: `find`, recursive `grep` and `rg` whose start folder is the
filesystem root, a drive root, the home folder, the folder that holds all
home folders, or a folder listed under `broad_roots` in the settings.
  find         `find / -name x`, `find ~ -type f`
  grep         `grep -r x /`, `grep -rn x ~`
  rg           `rg x ~`

What it leaves alone: a depth limit up to `max_depth_ok` (`find ~ -maxdepth
2`, `rg --max-depth 1`), `find` expressions that use `-prune` (the guard
cannot tell what is pruned, so it stays silent), non-recursive `grep`, and
any start folder it cannot resolve (a variable, a command substitution).
"""

import os
import re

from ..core import Finding
from ..parse import positionals

NAME = "broad-search"

CHECKS = {
    "broad-search/find": "find starts at the disk root, the home folder or a configured broad root",
    "broad-search/grep": "recursive grep starts at the disk root, the home folder or a configured broad root",
    "broad-search/rg": "rg starts at the disk root, the home folder or a configured broad root",
}

_DRIVE = re.compile(r"^(?:[A-Za-z]:[\\/]?|/[a-z]/?|/mnt/[a-z]/?|/cygdrive/[a-z]/?)$")
_GREP_VALUE_OPTS = ("-e", "-f", "-m", "-A", "-B", "-C", "--include", "--exclude",
                    "--exclude-dir", "--regexp", "--file", "--max-count")
_RG_VALUE_OPTS = ("-e", "-f", "-g", "-t", "-T", "-m", "-A", "-B", "-C", "-j", "-d",
                  "--glob", "--type", "--type-not", "--max-depth", "--max-count",
                  "--regexp", "--file", "--threads")

FIX = ("Start from the project folder or the one folder you mean, or add a depth limit "
       "(`-maxdepth 2`). To locate a file by name on the whole machine, use the system index "
       "(`mdfind -name`, `locate`).")


def _broad(text, ctx):
    """Reason string if the start folder is too wide, else None."""
    if _DRIVE.match(text):
        return "a drive root"
    path = ctx.resolve(text)
    if path is None:
        return None
    home = os.path.normpath(ctx.home)
    if path == os.sep:
        return "the filesystem root"
    if path == home:
        return "the home folder"
    if path == os.path.dirname(home):
        return "the folder that holds all home folders"
    for root in ctx.options["broad_roots"]:
        if path == os.path.normpath(ctx.expand(root)):
            return "listed under broad_roots in the settings"
    return None


def _short_letters(flag):
    """Option letters of a short cluster such as `-rn` or `-rnePATTERN`, without an attached value.

    `-e` and `-f` take the rest of the word as their value, so letters after
    them are part of a pattern or a file name, not options. Long options give "".
    """
    if flag.startswith("--") or not flag.startswith("-"):
        return ""
    letters = flag[1:]
    for i, ch in enumerate(letters):
        if ch in "ef":
            return letters[:i + 1]
    return letters


def _pattern_by_option(flags):
    """True if the pattern comes from -e/-f (also `-ePATTERN`, `-rne PATTERN`, `--regexp=...`).

    Then every positional word is a path; otherwise the first one is the pattern.
    """
    return any(f in ("--regexp", "--file") or f.startswith(("--regexp=", "--file=")) or
               re.search(r"[ef]", _short_letters(f)) for f in flags)


def _depth_limited(args, names, limit):
    """True if one of the depth options is present with a value <= limit."""
    for i, tok in enumerate(args):
        raw = tok.raw
        value = None
        if raw in names and i + 1 < len(args):
            value = args[i + 1].val
        else:
            for name in names:
                if name.startswith("--") and raw.startswith(name + "="):
                    value = raw.split("=", 1)[1]
        if value is not None and value.isdigit() and int(value) <= limit:
            return True
    return False


def _report(kind, seg, start, reason):
    return Finding("broad-search/" + kind,
                   "`%s` would walk `%s` recursively: that is %s." % (seg.name, start, reason), FIX)


def check(ctx):
    """Return the findings for one command (see module docstring)."""
    # Segments that read another command's output: for them, no path means stdin.
    piped_into = set(id(st) for p in ctx.pipes for st in p.stages[1:])
    out = []
    limit = ctx.options["max_depth_ok"]
    for seg in ctx.segs:
        args = seg.args
        if seg.name == "find":
            raws = [t.raw for t in args]
            if "-prune" in raws or _depth_limited(args, ("-maxdepth",), limit):
                continue
            starts = []
            for tok in args:
                if re.match(r"^-[HLPEXdsx]+$", tok.raw) and not starts:
                    continue
                if tok.raw.startswith("-") or tok.raw in ("(", "!", "\\(", "\\!"):
                    break
                starts.append(tok.val)
            for start in starts or ["."]:
                reason = _broad(start, ctx)
                if reason:
                    out.append(_report("find", seg, start, reason))
                    break
        elif seg.name in ("grep", "egrep", "fgrep"):
            flags = [t.raw for t in args if t.raw.startswith("-") and not t.quoted]
            recursive = any(f in ("--recursive", "--dereference-recursive") or
                            re.search(r"[rR]", _short_letters(f)) for f in flags)
            if not recursive:
                continue
            pos = [t.val for t in positionals(args, _GREP_VALUE_OPTS)]
            paths = pos if _pattern_by_option(flags) else pos[1:]
            for start in paths or ["."]:
                reason = _broad(start, ctx)
                if reason:
                    out.append(_report("grep", seg, start, reason))
                    break
        elif seg.name == "rg":
            if _depth_limited(args, ("-d", "--max-depth"), limit):
                continue
            flags = [t.raw for t in args if t.raw.startswith("-") and not t.quoted]
            pos = [t.val for t in positionals(args, _RG_VALUE_OPTS)]
            paths = pos if _pattern_by_option(flags) or "--files" in flags else pos[1:]
            if not paths and id(seg) in piped_into:
                continue  # `git log | rg TODO` searches its input, not the folder
            for start in paths or ["."]:
                reason = _broad(start, ctx)
                if reason:
                    out.append(_report("rg", seg, start, reason))
                    break
    return out
