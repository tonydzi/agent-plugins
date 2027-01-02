"""Guard: `cd` outside a subshell moves the session's working directory.

The pain: an agent runs `cd build && make`. Depending on the harness the
session then either stays in `build` (and every later relative path points
somewhere else) or is silently reset to the start folder (and the next
command that assumed `build` runs in the wrong place). Both were seen.

What it reports: `cd`, `pushd` or `popd` that runs in the session shell
itself, at the top level of the command.

What it leaves alone: `(cd DIR && cmd)`, `$(cd DIR && pwd)`, `bash -c 'cd DIR
&& cmd'`, and tools that take the folder as an option (`git -C`, `make -C`).
"""

from ..core import Finding

NAME = "bare-cd"

CHECKS = {
    "bare-cd/top-level": "cd, pushd or popd runs in the session shell instead of a subshell",
}


def check(ctx):
    """Return at most one finding per command (see module docstring)."""
    for seg in ctx.segs:
        if seg.depth == 0 and seg.name in ("cd", "pushd", "popd"):
            target = seg.args[0].raw if seg.args else ""
            where = (" " + target) if target else ""
            return [Finding(
                "bare-cd/top-level",
                "`%s%s` runs in the session shell: the working directory of later commands "
                "changes, or is reset, without notice." % (seg.name, where),
                "Wrap it in a subshell: `(cd%s && your-command)`, or pass the folder to the "
                "tool: `git -C DIR`, `make -C DIR`, `npm --prefix DIR`." % (where or " DIR"))]
    return []
