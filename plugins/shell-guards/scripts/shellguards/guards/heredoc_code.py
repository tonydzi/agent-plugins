"""Guard: a code file written through a heredoc whose delimiter is not quoted.

The pain: `cat > check.py <<EOF` looks like "write these lines to a file".
With an unquoted delimiter the shell first rewrites the body: `$name` is
replaced by a variable (usually empty), backticks and `$(...)` are executed,
`\\\\` becomes `\\`. The write succeeds, and the file that lands on disk is
not the code that was typed. It breaks later, for someone else.

What it reports: a heredoc with an UNQUOTED delimiter, whose body contains
something the shell will rewrite, redirected (`>`, `>>`) or piped to `tee`
into a file with a code extension (`code_extensions` in the settings).

What it leaves alone: a quoted delimiter (`<<'EOF'`: the shell copies the
body untouched), heredocs fed to a program's stdin (`python3 - <<EOF`),
files that are not code (.md, .json, .txt), and bodies with nothing to
rewrite.

What it cannot see: escaping lost in layers above the shell (for example a
JSON tool call that already turned `\\n` into a line break).
"""

import os
import re

from ..core import Finding
from ..parse import positionals, redirect_writes

NAME = "heredoc-code"

CHECKS = {
    "heredoc-code/unquoted-delimiter": "code file written from a heredoc body that the shell will rewrite",
}

# What an unquoted heredoc body loses: expansions, command substitution, and
# the four backslash pairs the shell consumes (\\ \$ \` \newline).
_REWRITTEN = (
    (re.compile(r"(?<!\\)\$[A-Za-z_{(0-9@*#?!$]"), "`$...` is expanded"),
    (re.compile(r"(?<!\\)`"), "backticks are executed"),
    (re.compile(r"\\[\\$`\n]"), "backslash pairs are collapsed"),
)


def _targets(ctx, seg_index):
    """Files that receive the heredoc: redirect targets of its segment, or of a following tee."""
    out = []
    if seg_index >= len(ctx.segs):
        return out
    seg = ctx.segs[seg_index]
    for op, tok in seg.redirects:
        if redirect_writes(op, tok):
            out.append(tok.val)
    if seg.sep_after in ("|", "|&") and seg_index + 1 < len(ctx.segs):
        nxt = ctx.segs[seg_index + 1]
        if nxt.name == "tee":
            out.extend(t.val for t in positionals(nxt.args))
    return out


def check(ctx):
    """Return the findings for one command (see module docstring)."""
    out = []
    exts = tuple(e.lower() for e in ctx.options["code_extensions"])
    for h in ctx.heredocs:
        if h["quoted"]:
            continue
        reasons = [why for rx, why in _REWRITTEN if rx.search(h["body"])]
        if not reasons:
            continue
        for target in _targets(ctx, h["seg"]):
            if os.path.splitext(target)[1].lower() in exts:
                out.append(Finding(
                    "heredoc-code/unquoted-delimiter",
                    "The heredoc that writes `%s` has an unquoted delimiter `%s`, so the shell "
                    "rewrites the body before it reaches the file: %s."
                    % (target, h["delim"], ", ".join(reasons)),
                    "Quote the delimiter (`<<'%s'`), or create the file with the agent's "
                    "file-writing tool instead of the shell." % h["delim"]))
                break
    return out
