"""Guard: a shell command writes outside the folders the agent was given.

The pain: a "trial run on a copy" that names the live path; `sed -i` on a
file in another project; a redirect into the home folder. The command
succeeds, and the damage is outside the project where nobody looks.

What it reports:
  outside    a write target that resolves outside every allowed root
             (`allowed_roots` in the settings; by default the project folder,
             plus the temp folders when `allow_temp` is true)
  protected  a write target that matches `protected_paths`, even inside an
             allowed root (by default ~/.ssh, ~/.aws and any .env file)

What counts as a write target: the file after `>`, `>>`, `&>`; arguments of
`tee`, `rm`, `rmdir`, `touch`, `mkdir`, `truncate`, `mv`; the destination of
`cp`, `ln`, `install`, `rsync`; files edited by `sed -i`; `dd of=`.

How paths are compared: symlinks are resolved on both sides, so a link in
the project that points elsewhere does not hide the real destination.

What it leaves alone: /dev/null and other /dev files, reads, and every
target it cannot resolve: a path with a variable or command substitution, or
a relative path when the command changes directory itself.

What it cannot see: writes done by the program being run (`python3 build.py`
can write anywhere). This guard reads the command line, it is not a sandbox.
"""

import os

from ..core import Finding, is_inside, matches_any, real, temp_roots
from ..parse import positionals, redirect_writes

NAME = "write-outside-workspace"

CHECKS = {
    "write-outside-workspace/outside": "write target outside the allowed folders",
    "write-outside-workspace/protected": "write target matches protected_paths",
}

_ALL_ARGS = {"tee", "rm", "rmdir", "touch", "mkdir", "mv", "truncate", "unlink"}
_LAST_ARG = {"cp", "ln", "install", "rsync"}
_VALUE_OPTS = {"truncate": ("-s", "--size", "-r", "--reference"), "mkdir": ("-m", "--mode"),
               "touch": ("-t", "-d", "-r", "--date", "--reference"), "install": ("-m", "-o", "-g"),
               "rsync": ("-e", "--exclude", "--include")}


def targets(seg):
    """Words of one segment that name a file or folder the command writes to."""
    out = []
    for op, tok in seg.redirects:
        if redirect_writes(op, tok):
            out.append(tok.val)
    name = seg.name
    pos = [t.val for t in positionals(seg.args, _VALUE_OPTS.get(name, ()))]
    if name in _ALL_ARGS:
        out.extend(pos)
    elif name in _LAST_ARG and len(pos) >= 2:
        out.append(pos[-1])
    elif name == "sed":
        raws = [t.raw for t in seg.args]
        in_place = any(r == "--in-place" or r.startswith("--in-place=") or
                       (r.startswith("-") and not r.startswith("--") and "i" in r[1:]) for r in raws)
        if in_place:
            has_script_opt = any(r in ("-e", "-f", "--expression", "--file") or
                                 r.startswith(("--expression=", "--file=")) for r in raws)
            files = [t.val for t in positionals(seg.args, ("-e", "-f", "--expression", "--file"))]
            out.extend(files if has_script_opt else files[1:])
    elif name == "dd":
        out.extend(t.val[3:] for t in seg.args if t.val.startswith("of="))
    return out


def allowed_roots(ctx):
    """Real paths of the folders the agent may write to."""
    roots = []
    for raw in ctx.options["allowed_roots"]:
        text = ctx.expand(raw)
        if text and os.path.isabs(text):
            roots.append(real(text))
    if ctx.options["allow_temp"]:
        roots.extend(temp_roots(ctx))
    return roots


def check(ctx):
    """Return the findings for one command (see module docstring)."""
    out = []
    roots = None
    seen = set()
    for seg in ctx.segs:
        for word in targets(seg):
            path = ctx.resolve(word)
            if path is None or path.startswith("/dev/") or path in seen:
                continue
            seen.add(path)
            if matches_any(path, ctx.options["protected_paths"], ctx) or \
                    matches_any(real(path), ctx.options["protected_paths"], ctx):
                out.append(Finding(
                    "write-outside-workspace/protected",
                    "`%s` writes to `%s`, which matches protected_paths in the settings."
                    % (seg.name or "redirect", word),
                    "Leave this file to its owner, or remove the pattern from protected_paths "
                    "if the agent is meant to edit it."))
                continue
            if roots is None:
                roots = allowed_roots(ctx)
            if not roots:
                continue
            rp = real(path)
            if not any(is_inside(rp, root) for root in roots):
                out.append(Finding(
                    "write-outside-workspace/outside",
                    "`%s` writes to `%s` (resolves to `%s`), outside the allowed folders."
                    % (seg.name or "redirect", word, rp),
                    "Write inside the project or a temp folder. If this folder is meant to be "
                    "writable, add it to allowed_roots in the settings."))
    return out
