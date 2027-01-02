"""A small, quote-aware reader for shell command lines.

What it does: splits one command string into segments (simple commands) at
`;`, `&&`, `||`, `|`, `&`, newlines and subshell parentheses, keeps track of
quoting, redirections and heredoc bodies, and groups segments into pipelines.

Why: every guard in this plugin judges what a command DOES, not whether a
substring appears somewhere. `echo "cd /tmp"` must not look like `cd /tmp`.

What it does not do: it is not a shell. It does not expand variables, globs,
aliases or functions, it does not parse `case` arms, arithmetic or `[[ ]]`
precisely, and it treats `$(...)`, backticks and quoted strings as opaque
text. Guards therefore stay silent when they cannot judge.

Input: a command string. Output: `parse()` returns (segments, heredocs).
Standard library only, Python 3.9+.
"""

import os
import re

# Words that open or continue a compound command. They are peeled off the
# front of a segment so that `if make | tail; then` is seen as `make`.
KEYWORDS = {"if", "then", "else", "elif", "do", "while", "until", "!", "{", "time"}

# Commands that only run another command. They are skipped when naming a segment.
WRAPPERS = {"sudo", "command", "env", "nohup", "nice", "exec", "builtin", "noglob"}
# Wrapper options that take the next word as their value (`nice -n 10 cmd`, `env -u VAR cmd`).
WRAPPER_VALUE_OPTS = {
    "sudo": ("-u", "-g", "-h", "-p", "-U", "-C", "-D", "-R", "-T"),
    "nice": ("-n", "--adjustment"),
    "env": ("-u", "--unset", "-C", "--chdir"),
    "exec": ("-a",),
}

_ASSIGN = re.compile(r"^[A-Za-z_][A-Za-z0-9_]*\+?=")


class Token(object):
    """One shell word or one redirection operator.

    raw: the text exactly as written, quotes included.
    val: the text with one level of quoting removed (no expansion).
    op: True for a redirection operator such as `>`, `2>>` or `<<`.
    quoted: True if any part of the word was quoted or backslash-escaped.
    """

    __slots__ = ("raw", "val", "op", "quoted")

    def __init__(self, raw, val=None, op=False, quoted=False):
        self.raw = raw
        self.val = raw if val is None else val
        self.op = op
        self.quoted = quoted

    def __repr__(self):
        return "Token(%r)" % self.raw


class Segment(object):
    """One simple command between two separators.

    toks: every token of the segment, in order.
    depth: how many subshell parentheses enclose it (0 = runs in the session shell).
    sep_before / sep_after: the separator on each side ("" at the ends).
    close_then: for a segment that ends a subshell, the separator after `)`.
    keywords: leading compound-command words that were peeled off.
    redirects: list of (operator text, target Token).
    name: basename of the program, after assignments and wrappers ("" if none).
    args: the tokens after the program name, redirections excluded.
    """

    def __init__(self, toks, depth, sep_before, sep_after):
        self.toks = toks
        self.depth = depth
        self.sep_before = sep_before
        self.sep_after = sep_after
        self.close_then = ""
        self.keywords = []
        self.redirects = []
        argv = []
        i = 0
        while i < len(toks):
            t = toks[i]
            if t.op:
                if i + 1 < len(toks) and not toks[i + 1].op:
                    self.redirects.append((t.raw, toks[i + 1]))
                    i += 2
                    continue
                i += 1
                continue
            argv.append(t)
            i += 1
        while argv and not argv[0].quoted and argv[0].raw in KEYWORDS:
            self.keywords.append(argv.pop(0).raw)
        # `[[ a > b ]]` is a comparison, not a redirection.
        if argv and argv[0].raw == "[[":
            self.redirects = []
        changed = True
        while changed and argv:
            changed = False
            while argv and not argv[0].quoted and _ASSIGN.match(argv[0].raw):
                argv.pop(0)
                changed = True
            if argv and not argv[0].quoted and argv[0].raw in WRAPPERS:
                # `command -v tool` only looks a name up; it does not run the tool.
                if argv[0].raw == "command" and len(argv) > 1 and argv[1].raw in ("-v", "-V"):
                    break
                wrapper = argv.pop(0).raw
                changed = True
                while argv and argv[0].raw.startswith("-"):
                    flag = argv.pop(0).raw
                    if flag in WRAPPER_VALUE_OPTS.get(wrapper, ()) and argv:
                        argv.pop(0)
        self.argv0 = argv[0].val if argv else ""
        self.name = os.path.basename(self.argv0.replace("\\", "/")) if argv else ""
        self.args = argv[1:]

    def text(self):
        """The segment as written, for messages."""
        return " ".join(t.raw for t in self.toks)


class Pipeline(object):
    """Consecutive segments joined by `|` or `|&`.

    stages: the segments, first to last.
    link: the separator that follows the whole pipeline.
    """

    def __init__(self, stages, link):
        self.stages = stages
        self.link = link


def _match_paren(s, i):
    """Index of the `)` that closes the `(` at s[i]; quote-aware. End of string if unbalanced."""
    depth = 0
    n = len(s)
    while i < n:
        c = s[i]
        if c == "\\":
            i += 2
            continue
        if c == "'":
            j = s.find("'", i + 1)
            i = n if j < 0 else j + 1
            continue
        if c == '"':
            i = _scan_dq(s, i) + 1
            continue
        if c == "(":
            depth += 1
        elif c == ")":
            depth -= 1
            if depth == 0:
                return i
        i += 1
    return n - 1


def _scan_dq(s, i):
    """Index of the `"` that closes the double quote opened at s[i]."""
    n = len(s)
    i += 1
    while i < n:
        c = s[i]
        if c == "\\":
            i += 2
            continue
        if c == '"':
            return i
        if c == "$" and i + 1 < n and s[i + 1] == "(":
            i = _match_paren(s, i + 1) + 1
            continue
        i += 1
    return n - 1


def parse(cmd):
    """Split a command string into segments and heredocs.

    Returns (segments, heredocs). Each heredoc is a dict with keys
    `delim`, `quoted` (delimiter was quoted, so the shell leaves the body
    alone), `body` and `seg` (index of the segment that carries the `<<`).
    Never raises on odd input: unbalanced quotes run to the end of the string.
    """
    segs = []
    heredocs = []
    pending = []
    state = {"toks": [], "word": None, "depth": 0, "sep_before": ""}
    n = len(cmd)

    def add(raw, val=None, quoted=False):
        w = state["word"]
        if w is None:
            w = state["word"] = {"raw": "", "val": "", "quoted": False}
        w["raw"] += raw
        w["val"] += raw if val is None else val
        w["quoted"] = w["quoted"] or quoted

    def end_word():
        w = state["word"]
        if w is not None:
            state["toks"].append(Token(w["raw"], w["val"], quoted=w["quoted"]))
            state["word"] = None

    def end_seg(sep):
        end_word()
        if state["toks"]:
            segs.append(Segment(state["toks"], state["depth"], state["sep_before"], sep))
        elif segs and segs[-1].sep_after == ")" and not segs[-1].close_then and sep not in ("(", ")"):
            segs[-1].close_then = sep
        state["toks"] = []
        state["sep_before"] = sep

    i = 0
    while i < n:
        c = cmd[i]
        nxt = cmd[i + 1] if i + 1 < n else ""
        if c == "\\" and nxt:
            if nxt == "\n":
                i += 2
                continue
            add(cmd[i:i + 2], nxt, quoted=True)
            i += 2
            continue
        if c == "'":
            j = cmd.find("'", i + 1)
            j = n - 1 if j < 0 else j
            add(cmd[i:j + 1], cmd[i + 1:j], quoted=True)
            i = j + 1
            continue
        if c == '"':
            j = _scan_dq(cmd, i)
            add(cmd[i:j + 1], cmd[i + 1:j], quoted=True)
            i = j + 1
            continue
        if c == "$" and nxt == "(":
            j = _match_paren(cmd, i + 1)
            add(cmd[i:j + 1])
            i = j + 1
            continue
        if c == "$" and nxt == "{":
            j = cmd.find("}", i)
            j = n - 1 if j < 0 else j
            add(cmd[i:j + 1])
            i = j + 1
            continue
        if c == "`":
            j = cmd.find("`", i + 1)
            j = n - 1 if j < 0 else j
            add(cmd[i:j + 1])
            i = j + 1
            continue
        if c in " \t":
            end_word()
            i += 1
            continue
        if c == "\n":
            end_seg("\n")
            i += 1
            # Heredoc bodies start on the line after the operator.
            while pending:
                h = pending.pop(0)
                lines = []
                while i < n:
                    e = cmd.find("\n", i)
                    e = n if e < 0 else e
                    line = cmd[i:e]
                    i = min(e + 1, n)
                    probe = line.lstrip("\t") if h["dash"] else line
                    if probe == h["delim"]:
                        break
                    lines.append(line)
                h["body"] = "\n".join(lines)
            continue
        if c == "#" and state["word"] is None:
            e = cmd.find("\n", i)
            i = n if e < 0 else e
            continue
        if c == ";":
            end_seg(";")
            i += 1
            while i < n and cmd[i] == ";":
                i += 1
            continue
        if c == "&":
            if nxt == "&":
                end_seg("&&")
                i += 2
                continue
            if nxt == ">":
                end_word()
                op = "&>>" if cmd[i + 2:i + 3] == ">" else "&>"
                state["toks"].append(Token(op, op=True))
                i += len(op)
                continue
            end_seg("&")
            i += 1
            continue
        if c == "|":
            if nxt == "|":
                end_seg("||")
                i += 2
            elif nxt == "&":
                end_seg("|&")
                i += 2
            else:
                end_seg("|")
                i += 1
            continue
        if c == "(":
            if state["word"] is None:
                end_seg("(")
                state["depth"] += 1
                i += 1
            else:
                j = _match_paren(cmd, i)
                add(cmd[i:j + 1])
                i = j + 1
            continue
        if c == ")":
            end_seg(")")
            state["depth"] = max(0, state["depth"] - 1)
            i += 1
            continue
        if c in "<>":
            if nxt == "(":  # process substitution, opaque
                j = _match_paren(cmd, i + 1)
                add(cmd[i:j + 1])
                i = j + 1
                continue
            fd = ""
            w = state["word"]
            if w is not None and w["raw"].isdigit():
                fd = w["raw"]
                state["word"] = None
            else:
                end_word()
            op = c
            for cand in ((">>", ">&", ">|") if c == ">" else ("<<<", "<<-", "<<", "<&")):
                if cmd.startswith(cand, i):
                    op = cand
                    break
            i += len(op)
            state["toks"].append(Token(fd + op, op=True))
            if op in ("<<", "<<-"):
                while i < n and cmd[i] in " \t":
                    i += 1
                j = i
                while j < n and cmd[j] not in " \t\n;|&<>()":
                    j += 1
                raw = cmd[i:j]
                delim = re.sub(r"[\\'\"]", "", raw)
                h = {"delim": delim, "quoted": raw != delim, "dash": op == "<<-",
                     "body": "", "seg": len(segs)}
                pending.append(h)
                heredocs.append(h)
                state["toks"].append(Token(raw, delim, quoted=h["quoted"]))
                i = j
            continue
        add(c)
        i += 1
    end_seg("")
    return segs, heredocs


def pipelines(segs):
    """Group segments into pipelines, in order."""
    out = []
    cur = []
    for s in segs:
        cur.append(s)
        link = s.close_then if s.sep_after == ")" else s.sep_after
        if link in ("|", "|&"):
            continue
        out.append(Pipeline(cur, link))
        cur = []
    if cur:
        out.append(Pipeline(cur, ""))
    return out


def positionals(args, value_opts=()):
    """Non-option argument values of a command.

    args: tokens after the program name. value_opts: options whose next token
    is their value (e.g. `-e`). Everything after a bare `--` is positional.
    Empty-string tokens (as in BSD `sed -i ''`) are dropped.
    """
    out = []
    i = 0
    rest = False
    while i < len(args):
        t = args[i]
        if rest:
            out.append(t)
        elif t.raw == "--":
            rest = True
        elif t.raw.startswith("-") and len(t.raw) > 1 and not t.quoted:
            if t.raw in value_opts:
                i += 1
        elif t.val != "":
            out.append(t)
        i += 1
    return out


def redirect_writes(op, tok):
    """True when the redirect `op word` writes to a file named by `word`.

    One rule for every guard: `>`, `>>`, `>|`, `&>`, `&>>` with an optional
    descriptor number, and `>& word` unless the word is a descriptor (`2>&1`)
    or `-`. Input redirects and heredoc operators are not writes.
    """
    kind = op.lstrip("0123456789")
    if kind in (">", ">>", ">|", "&>", "&>>"):
        return True
    return kind == ">&" and not tok.val.isdigit() and tok.val != "-"
