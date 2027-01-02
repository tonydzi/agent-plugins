"""Guard: zsh does not split an unquoted $VAR into words.

The pain: the agent's shell tool is often called "Bash" but runs the user's
login shell, and on macOS that is zsh. In zsh, `ids="a b c"; for id in $ids`
loops ONCE with the whole string, and `set -- $line` sets only $1. Nothing
fails: the command returns an answer, and the answer is wrong.

What it reports (only when the shell is zsh):
  for-list    `for x in $VAR` where the list is exactly one bare variable
  set-args    `set -- $VAR`
  pipestatus  `$PIPESTATUS`, which is empty in zsh (the zsh name is `$pipestatus`)

What it leaves alone: quoted `"$VAR"`, zsh's explicit split `${=VAR}`, arrays
such as `${files[@]}`, `$@` and `$*`, command substitution `$(...)`, the
well-known single-value variables (HOME, PWD, ...), anything inside
`bash -c '...'`, and commands that switch splitting on (`setopt shwordsplit`,
`emulate sh`).

What it cannot see: a command kept in a variable (`$GIT status`) and
variables used as several arguments (`ls $FLAGS`). Both break the same way.
"""

import re

from ..core import Finding
from ..parse import KEYWORDS

NAME = "zsh-wordsplit"

CHECKS = {
    "zsh-wordsplit/for-list": "for loop over one unquoted variable in zsh",
    "zsh-wordsplit/set-args": "set -- with one unquoted variable in zsh",
    "zsh-wordsplit/pipestatus": "bash-only $PIPESTATUS used in zsh",
}

_BARE_VAR = re.compile(r"^\$(?:([A-Za-z_][A-Za-z0-9_]*)|\{([A-Za-z_][A-Za-z0-9_]*)\})$")
_SCALARS = {"HOME", "PWD", "OLDPWD", "TMPDIR", "USER", "SHELL", "HOSTNAME", "LOGNAME"}
_PIPESTATUS = re.compile(r"(?<!\\)\$\{?PIPESTATUS\b")  # `\$PIPESTATUS` is literal text


def _bare_var(tok):
    """Name of the variable if the token is exactly one unquoted $VAR or ${VAR}, else None.

    The pattern is anchored on the raw text, so a quoted or escaped form never matches.
    """
    m = _BARE_VAR.match(tok.raw)
    if not m:
        return None
    name = m.group(1) or m.group(2)
    return None if name in _SCALARS else name


def _splitting_enabled(ctx):
    """True if the command turns bash-style splitting on for itself."""
    for seg in ctx.segs:
        raws = [t.raw.lower().replace("_", "") for t in seg.toks]
        if seg.name in ("setopt", "set") and "shwordsplit" in raws:
            return True
        if seg.name == "emulate" and any(r in ("sh", "bash", "ksh") for r in raws):
            return True
    return False


def check(ctx):
    """Return the findings for one command (see module docstring)."""
    if ctx.shell() != "zsh" or _splitting_enabled(ctx):
        return []
    out = []
    for seg in ctx.segs:
        words = [t for t in seg.toks if not t.op]
        while words and not words[0].quoted and words[0].raw in KEYWORDS:
            words = words[1:]
        raws = [t.raw for t in words]
        if len(words) >= 4 and raws[0] == "for" and raws[2] == "in" and len(words) == 4:
            name = _bare_var(words[3])
            if name:
                out.append(Finding(
                    "zsh-wordsplit/for-list",
                    "zsh does not split `$%s` into words: this loop runs once, with the whole "
                    "value as one item." % name,
                    "Use `for x in ${=%s}` (zsh split), or an array: `items=(a b c); for x in "
                    "$items`, or run the loop under `bash -c '...'`." % name))
        if seg.name == "set" and len(seg.args) == 2 and seg.args[0].raw == "--":
            name = _bare_var(seg.args[1])
            if name:
                out.append(Finding(
                    "zsh-wordsplit/set-args",
                    "zsh does not split `$%s` into words: `set --` gets one argument, so $2 and "
                    "later stay empty." % name,
                    "Use `set -- ${=%s}`, or read the fields with `read -r a b c <<< \"$%s\"`."
                    % (name, name)))
        for tok in seg.toks:
            if not tok.raw.startswith("'") and _PIPESTATUS.search(tok.raw):
                out.append(Finding(
                    "zsh-wordsplit/pipestatus",
                    "`$PIPESTATUS` is a bash variable and is empty in zsh.",
                    "Use `$pipestatus[1]` (zsh, counts from 1), or run the pipeline under "
                    "`bash -c '...'`."))
                break
    return out
