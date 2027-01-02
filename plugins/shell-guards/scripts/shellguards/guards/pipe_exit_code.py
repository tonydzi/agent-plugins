"""Guard: the exit code of a pipeline is the code of its LAST stage.

The pain: `python3 install.py | tail -5 && deploy` runs `deploy` even when
the installer crashed, because the status that `&&` reads belongs to `tail`,
and `tail` almost always returns 0. The same happens with `; echo $?` and
with `if ... | head; then`.

What it reports: a pipeline whose last stage is a formatter (tail, head, tee,
sort, ...) AND whose status is then used as a decision. Four shapes:
  status-read   `cmd | tail -3; echo $?`
  chained       `cmd | tail -3 && next`  (or `||`)
  condition     `if cmd | head -5; then`
  final-runner  the command ends with `pytest | tail -5`, so the tool call
                itself reports tail's status

What it leaves alone: `set -o pipefail` (or zsh `setopt pipefail`) anywhere
in the command, any use of PIPESTATUS / pipestatus, pipelines that start
with a pure text source such as `echo` or `cat`, `grep` as the last stage
(its status is a real answer: found or not), and `|| true`.
"""

from ..core import Finding

NAME = "pipe-exit-code"

CHECKS = {
    "pipe-exit-code/status-read": "$? is read right after a pipeline that ends in a formatter",
    "pipe-exit-code/chained": "&& or || follows a pipeline that ends in a formatter",
    "pipe-exit-code/condition": "if/while/until tests a pipeline that ends in a formatter",
    "pipe-exit-code/final-runner": "the command ends with a build or test runner piped into a formatter",
}

# Programs that return 0 whatever they were fed. Their status says nothing about the producer.
FORMATTERS = {"tail", "head", "tee", "cat", "sort", "uniq", "wc", "sed", "awk", "cut", "tr",
              "column", "less", "more", "fmt", "nl", "fold", "rev", "tac"}

# First stages that cannot fail in an interesting way.
PURE_SOURCES = {"echo", "printf", "cat", "ls", "true", "yes", "seq", "date", "pwd"}

FIX = ("Run the command without the pipe and read its status first, or start with "
       "`set -o pipefail;`, or write the output to a file and format the file afterwards.")


def _opted_out(ctx):
    """True if the command itself deals with pipeline status."""
    for seg in ctx.segs:
        for tok in seg.toks:
            low = tok.raw.lower()
            if tok.raw.startswith("'"):
                continue
            if low in ("pipefail", "pipe_fail") or "pipestatus" in low:
                return True
    return False


def _reads_status(pipe):
    """True if any stage of this pipeline mentions $? outside single quotes."""
    for seg in pipe.stages:
        for tok in seg.toks:
            if "$?" in tok.raw and not tok.raw.startswith("'"):
                return True
    return False


def check(ctx):
    """Return the findings for one command (see module docstring)."""
    if _opted_out(ctx):
        return []
    out = []
    runners = set(ctx.options["runners"])
    for idx, pipe in enumerate(ctx.pipes):
        if len(pipe.stages) < 2:
            continue
        first, last = pipe.stages[0], pipe.stages[-1]
        if last.name not in FORMATTERS or first.name in PURE_SOURCES or not first.name:
            continue
        nxt = ctx.pipes[idx + 1] if idx + 1 < len(ctx.pipes) else None
        shown = "`%s | ... | %s`" % (first.name, last.name) if len(pipe.stages) > 2 else \
            "`%s | %s`" % (first.name, last.name)
        if any(k in ("if", "elif", "while", "until") for k in first.keywords):
            out.append(Finding("pipe-exit-code/condition",
                               "The condition tests %s, but its status is the status of `%s`, "
                               "which is 0 even when `%s` fails." % (shown, last.name, first.name), FIX))
        elif pipe.link in ("&&", "||"):
            if nxt is not None and nxt.stages[0].name in ("true", ":"):
                continue
            out.append(Finding("pipe-exit-code/chained",
                               "`%s` after %s reads the status of `%s`, not of `%s`: a failure of "
                               "`%s` is not seen." % (pipe.link, shown, last.name, first.name, first.name), FIX))
        elif pipe.link in (";", "\n") and nxt is not None and _reads_status(nxt):
            out.append(Finding("pipe-exit-code/status-read",
                               "`$?` after %s is the status of `%s`, not of `%s`."
                               % (shown, last.name, first.name), FIX))
        elif nxt is None and pipe.link in ("", ";", "\n") and \
                (first.name in runners or first.argv0.startswith("./")):
            out.append(Finding("pipe-exit-code/final-runner",
                               "The command ends with %s, so the tool call reports the status of `%s`. "
                               "If `%s` fails, the call still looks successful."
                               % (shown, last.name, first.name), FIX))
    return out
