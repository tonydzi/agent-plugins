#!/usr/bin/env python3
"""Break the code on purpose and check that the tests notice.

What it does: for each entry in MUTANTS it copies the plugin to a temp
folder, replaces one piece of code with a wrong one, and runs the test
suite there. A mutant is "caught" when the suite fails. A mutant that
survives means a rule can be broken without any test going red.

Why: a green suite proves little until it has been seen red. This list is
hand-written (one or more behavior changes per guard, plus the hook
protocol); it is not an exhaustive mutation run.

Run: python3 tests/mutants.py     Exit 0 = every mutant caught, 1 = some survived.
It never edits the real files.
"""

import os
import shutil
import subprocess
import sys
import tempfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

# (file relative to the plugin, exact text to replace, replacement, what the change breaks)
MUTANTS = [
    ("scripts/shellguards/guards/pipe_exit_code.py", 'if _opted_out(ctx):', 'if False:',
     "pipefail / PIPESTATUS no longer silence the guard"),
    ("scripts/shellguards/guards/pipe_exit_code.py", 'or first.name in PURE_SOURCES', '',
     "pipelines that start with echo/cat are reported"),
    ("scripts/shellguards/guards/pipe_exit_code.py", 'elif pipe.link in ("&&", "||"):', 'elif pipe.link in ("&&",):',
     "`||` after a pipeline is missed"),
    ("scripts/shellguards/guards/pipe_exit_code.py", 'if nxt is not None and nxt.stages[0].name in ("true", ":"):',
     'if False:', "`|| true` is reported"),
    ("scripts/shellguards/guards/pipe_exit_code.py", '"tail", "head", "tee",', '"tail", "head", "tee", "grep",',
     "grep counts as a formatter"),
    ("scripts/shellguards/guards/zsh_wordsplit.py", 'if ctx.shell() != "zsh" or', 'if', "guard speaks in bash too"),
    ("scripts/shellguards/guards/zsh_wordsplit.py", 'return None if name in _SCALARS else name', 'return name',
     "single-value variables such as $HOME are reported"),
    ("scripts/shellguards/guards/zsh_wordsplit.py", 'and len(seg.args) == 2 and', 'and len(seg.args) == 3 and',
     "set -- $VAR is missed"),
    ("scripts/shellguards/guards/bare_cd.py", 'if seg.depth == 0 and', 'if', "cd inside a subshell is reported"),
    ("scripts/shellguards/guards/bare_cd.py", '("cd", "pushd", "popd")', '("cd",)', "pushd is missed"),
    ("scripts/shellguards/guards/broad_search.py", '"-prune" in raws or ', '', "-prune no longer silences find"),
    ("scripts/shellguards/guards/broad_search.py", 'if path == home:', 'if False:', "home folder is not broad"),
    ("scripts/shellguards/guards/broad_search.py", '            if not recursive:\n                continue\n', '',
     "non-recursive grep is reported"),
    ("scripts/shellguards/guards/broad_search.py", 'paths = pos if _pattern_by_option(flags) or "--files" in flags else pos[1:]', 'paths = pos',
     "rg pattern is taken for a path"),
    ("scripts/shellguards/guards/heredoc_code.py", '        if h["quoted"]:\n            continue\n', '',
     "quoted delimiter is reported"),
    ("scripts/shellguards/guards/heredoc_code.py", 'if os.path.splitext(target)[1].lower() in exts:', 'if True:',
     "non-code files are reported"),
    ("scripts/shellguards/guards/heredoc_code.py", '        if nxt.name == "tee":', '        if nxt.name == "no":',
     "heredoc piped to tee is missed"),
    ("scripts/shellguards/guards/destructive.py", 'if not (_has_short(seg.args, "rR") or "--recursive" in raws):',
     'if False:', "non-recursive rm is reported"),
    ("scripts/shellguards/guards/destructive.py", 'if sub == "reset" and "--hard" in raws:', 'if sub == "reset":',
     "git reset --soft is reported"),
    ("scripts/shellguards/guards/destructive.py", 'if action in ("push", "save", "drop", "clear"):',
     'if action in ("push", "save", "drop", "clear", "pop"):', "git stash pop is reported"),
    ("scripts/shellguards/guards/destructive.py", 'forced = any(r in ("-f", "--force")', 'forced = any(r.startswith("--force")',
     "--force-with-lease is reported, -f is missed"),
    ("scripts/shellguards/guards/destructive.py", 'and not (_has_short(rest, "n") or "--dry-run" in raws)', '',
     "git clean -n is reported"),
    ("scripts/shellguards/guards/destructive.py", '_EMPTY_VAR.match(tok.val)', '_EMPTY_VAR.match(tok.raw)',
     "quoted \"$DIR\"/* is missed"),
    ("scripts/shellguards/guards/write_outside_workspace.py", 'if not any(is_inside(rp, root) for root in roots):',
     'if not any(is_inside(path, root) for root in roots):', "symlinks are not resolved"),
    ("scripts/shellguards/guards/write_outside_workspace.py", 'or path.startswith("/dev/")', '',
     "/dev/null is reported"),
    ("scripts/shellguards/guards/write_outside_workspace.py", '        if in_place:', '        if True:',
     "sed without -i counts as a write"),
    ("scripts/shellguards/guards/write_outside_workspace.py", 'elif name in _LAST_ARG and len(pos) >= 2:\n        out.append(pos[-1])',
     'elif name in _LAST_ARG and len(pos) >= 2:\n        out.extend(pos)', "cp source counts as a write"),
    ("scripts/shellguards/core.py", 'if not relative_ok or not self.cwd or self.changes_dir:', 'if not relative_ok or not self.cwd:',
     "relative paths are judged after a cd"),
    ("scripts/shellguards/core.py", '        if check in self.rules:\n            return self.rules[check]\n', '',
     "a check id no longer overrides its guard"),
    ("scripts/shellguards/parse.py", '            if state["word"] is None:\n                end_seg("(")\n                state["depth"] += 1',
     '            if state["word"] is None:\n                end_seg("(")', "subshell depth is not counted"),
    ("scripts/shellguards/parse.py", 'if c == "#" and state["word"] is None:', 'if c == "#" and False:',
     "comments are parsed as commands"),
    ("scripts/shell_guard.py", 'if any(f.mode == "block" for f in findings):\n        return 2, "", text',
     'if any(f.mode == "block" for f in findings):\n        return 0, "", text', "hook never blocks"),
    ("scripts/shell_guard.py", '    strict = _strict(env)\n', '    strict = False\n',
     "strict mode never fails closed"),
    ("scripts/shell_guard.py", 'mode = "block" if strict else "warn"', 'mode = "warn"',
     "a crashed guard lets the command through in strict mode"),
    ("scripts/shellguards/parse.py", 'return kind == ">&" and not tok.val.isdigit() and tok.val != "-"', 'return False',
     "`>& file` is not seen as a write"),
    ("scripts/shellguards/guards/broad_search.py", '        if ch in "ef":\n            return letters[:i + 1]\n', '        pass\n',
     "letters of an attached -e pattern are read as options"),
    ("scripts/shellguards/guards/broad_search.py", '            if not paths and id(seg) in piped_into:\n                continue', '            if False:\n                continue',
     "rg reading a pipe is judged as a folder walk"),
    ("scripts/shellguards/guards/destructive.py", '    return worktree or not staged', '    return not staged',
     "git restore --staged --worktree is missed"),
    ("scripts/shellguards/guards/destructive.py", 'if t.val != "-"]', 'if True]',
     "curl | python3 - is missed"),
    ("scripts/shellguards/guards/destructive.py", '        action = pos[0] if named else "push"', '        action = pos[0] if pos else "push"',
     "the stash message is read as the action"),
    ("scripts/shellguards/guards/destructive.py", '    if path == os.sep:  # `/.`', '    if False:  # `/.`',
     "rm -rf /. is missed"),
    ("scripts/shellguards/parse.py", 'if argv[0].raw == "command" and len(argv) > 1 and argv[1].raw in ("-v", "-V"):', 'if False:',
     "command -v is treated as running the tool"),
    ("scripts/shellguards/parse.py", 'if flag in WRAPPER_VALUE_OPTS.get(wrapper, ()) and argv:', 'if False:',
     "the value of a wrapper option is taken for the command"),
    ("scripts/shellguards/guards/pipe_exit_code.py", 'pipe.link in ("", ";", "\\n") and', 'pipe.link == "" and',
     "a trailing semicolon hides the final runner"),
    ("scripts/shellguards/core.py", '            self.problems.append("`rules` must be a JSON object; no rule from this file is applied")', '            pass',
     "rules of the wrong type are dropped silently"),
    ("scripts/shell_guard.py", '    if config.problems and strict:', '    if config.problems:',
     "a settings problem cancels calls without strict mode"),
    ("scripts/shellguards/core.py", '        if named:\n            return named\n', '        if named and os.path.isfile(named):\n            return named\n',
     "a named settings file that is missing is silently skipped"),
    ("scripts/shellguards/guards/destructive.py", '    path = ctx.resolve(base)\n', '    path = ctx.resolve(base, relative_ok=False)\n',
     "relative rm from the home folder is missed"),
    ("scripts/shell_guard.py", 'payload.get("tool_name") != "Bash"', 'payload.get("tool_name") == "Nope"',
     "hook judges every tool"),
    ("scripts/shell_guard.py", '            if mode == "off":\n                continue\n', '',
     "`off` does not switch a check off"),
]


def run_suite(folder):
    """Run the tests in `folder`; True if they pass."""
    p = subprocess.run([sys.executable, "-m", "unittest", "discover", "-s", "tests"], cwd=folder,
                       capture_output=True, text=True, timeout=600)
    return p.returncode == 0


def main():
    survived = []
    bad = []
    with tempfile.TemporaryDirectory() as tmp:
        for n, (rel, old, new, what) in enumerate(MUTANTS, 1):
            work = os.path.join(tmp, "m%02d" % n)
            shutil.copytree(ROOT, work, ignore=shutil.ignore_patterns("__pycache__", ".git"))
            path = os.path.join(work, rel)
            with open(path, encoding="utf-8") as fh:
                text = fh.read()
            if text.count(old) != 1:
                bad.append((n, rel, what, text.count(old)))
                print("m%02d BROKEN ENTRY (%d matches) %s: %s" % (n, text.count(old), rel, what))
                continue
            with open(path, "w", encoding="utf-8") as fh:
                fh.write(text.replace(old, new))
            caught = not run_suite(work)
            print("m%02d %-8s %s: %s" % (n, "caught" if caught else "SURVIVED", rel.split("/")[-1], what))
            if not caught:
                survived.append(n)
            shutil.rmtree(work, ignore_errors=True)
    total = len(MUTANTS)
    print("%d of %d mutants caught; %d survived; %d entries did not apply"
          % (total - len(survived) - len(bad), total, len(survived), len(bad)))
    return 1 if survived or bad else 0


if __name__ == "__main__":
    sys.exit(main())
