#!/usr/bin/env python3
"""shell-guards entry point: a PreToolUse hook and a command-line checker.

Hook mode (no arguments): reads the hook JSON from stdin, looks only at
`tool_name == "Bash"`, and answers in the Claude Code hook protocol:
  * nothing to report      -> exit 0, no output
  * warnings only          -> exit 0, JSON on stdout: the text goes to the model as
                              `additionalContext`, one line goes to the user as `systemMessage`
  * at least one block     -> exit 2, the reasons on stderr (the harness cancels the call)

CLI mode: `shell_guard.py --check "<command>"` prints the findings for one
command. Exit 0 = nothing blocks, 2 = something blocks, 1 = bad usage.
`--list` prints every check id with its current mode.

Fail-open by default: if the guard itself breaks (bad JSON on stdin, an
internal error) or the settings file cannot be used, it says so and exits 0.
A guard must not stop work because of its own bug. The price: such a call is
not protected, and a broken settings file means your `block` rules are not
applied. Set the environment variable SHELL_GUARDS_STRICT=1 to turn this
around: then a hook error or an unusable settings file cancels the call
(exit 2) until it is fixed.

Nothing here runs the command, opens the network or writes a file.
Standard library only, Python 3.9+.
"""

import argparse
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from shellguards import core  # noqa: E402
from shellguards.guards import ALL  # noqa: E402


def _strict(env):
    """True when SHELL_GUARDS_STRICT asks for fail-closed behaviour (any value except empty and 0)."""
    return env.get("SHELL_GUARDS_STRICT", "") not in ("", "0")


def evaluate(command, config, cwd="", project_dir="", env=None, scratchpad=""):
    """Run every enabled guard on one command.

    Returns the list of findings whose mode is "warn" or "block", in guard order.
    A guard that raises is skipped and reported as a `<guard>/internal-error`
    finding, so one broken guard does not silence the others. That finding is
    a warning by default and a block when SHELL_GUARDS_STRICT is set in `env`:
    in strict mode a command nobody judged must not run.
    """
    strict = _strict(os.environ if env is None else env)
    ctx = core.Context(command, config, cwd=cwd, project_dir=project_dir, env=env, scratchpad=scratchpad)
    found = []
    for guard in ALL:
        try:
            results = guard.check(ctx)
        except Exception as exc:  # fail-open per guard
            results = [core.Finding(guard.NAME + "/internal-error",
                                    "The %s guard crashed on this command (%s: %s) and did not judge it."
                                    % (guard.NAME, type(exc).__name__, exc),
                                    "Please report the command that caused it.")]
        for f in results:
            if f.check.endswith("/internal-error"):
                mode = "block" if strict else "warn"
            else:
                mode = config.mode_for(f.check)
            if mode == "off":
                continue
            f.mode = mode
            found.append(f)
    return found


def render(findings, config):
    """Plain-text report: one block per finding, plus notes about the settings file."""
    lines = []
    for f in findings:
        lines.append("[shell-guards] %s %s" % ("BLOCK" if f.mode == "block" else "warn", f.check))
        lines.append("  what: " + f.message)
        lines.append("  instead: " + f.fix)
    for problem in config.problems:
        lines.append("[shell-guards] settings: " + problem)
    return "\n".join(lines)


def run_hook(stdin_text, env=None):
    """Handle one hook call. Returns (exit code, stdout text, stderr text)."""
    env = dict(os.environ) if env is None else env
    strict = _strict(env)
    try:
        payload = json.loads(stdin_text)
    except ValueError as exc:
        return (2 if strict else 0), "", "[shell-guards] hook input is not JSON (%s); nothing checked\n" % exc
    if not isinstance(payload, dict) or payload.get("tool_name") != "Bash":
        return 0, "", ""
    tool_input = payload.get("tool_input")
    command = tool_input.get("command") if isinstance(tool_input, dict) else None
    if not isinstance(command, str) or not command.strip():
        return 0, "", ""
    cwd = payload.get("cwd") or ""
    project_dir = env.get("CLAUDE_PROJECT_DIR") or cwd
    config = core.load_config(core.find_config_path(project_dir, env))
    findings = evaluate(command, config, cwd=cwd, project_dir=project_dir, env=env,
                        scratchpad=payload.get("scratchpad_dir") or "")
    if not findings and not config.problems:
        return 0, "", ""
    text = render(findings, config)
    if any(f.mode == "block" for f in findings):
        return 2, "", text + "\n[shell-guards] The command was not run. Modes are set in the settings file.\n"
    if config.problems and strict:
        return 2, "", text + ("\n[shell-guards] SHELL_GUARDS_STRICT is set: the command was not run because "
                              "the settings cannot be trusted. Fix the settings file.\n")
    notes = []
    if findings:
        notes.append("%d warning(s): %s" % (len(findings), ", ".join(sorted(set(f.check for f in findings)))))
    if config.problems:
        # The user must see this even when the command itself is clean: their block rules may be off.
        notes.append("settings problem, defaults may be in use: " + "; ".join(config.problems))
    out = {
        "hookSpecificOutput": {"hookEventName": "PreToolUse", "additionalContext": text},
        "systemMessage": "shell-guards: " + " | ".join(notes),
    }
    return 0, json.dumps(out), ""


def main(argv=None):
    """Command-line entry. Returns the process exit code."""
    ap = argparse.ArgumentParser(description="Check a shell command against the shell-guards rules. "
                                             "With no arguments, act as a PreToolUse hook (JSON on stdin).")
    ap.add_argument("--check", metavar="COMMAND", help="check this command and print the findings")
    ap.add_argument("--cwd", default=os.getcwd(), help="folder the command would run in (default: current)")
    ap.add_argument("--config", help="settings file to use")
    ap.add_argument("--json", action="store_true", help="print findings as JSON")
    ap.add_argument("--list", action="store_true", help="print every check id with its mode and exit")
    args = ap.parse_args(argv)
    if args.check is None and not args.list:
        try:
            code, out, err = run_hook(sys.stdin.read())
        except Exception as exc:  # fail-open for the whole hook, unless strict
            sys.stderr.write("[shell-guards] internal error (%s: %s); nothing checked\n"
                             % (type(exc).__name__, exc))
            return 2 if _strict(os.environ) else 0
        if out:
            sys.stdout.write(out + "\n")
        if err:
            sys.stderr.write(err)
        return code
    env = dict(os.environ)
    project_dir = env.get("CLAUDE_PROJECT_DIR") or args.cwd
    if args.config and not os.path.isfile(args.config):
        sys.stderr.write("settings file not found: %s\n" % args.config)
        return 1
    config = core.load_config(core.find_config_path(project_dir, env, explicit=args.config))
    if args.list:
        for guard in ALL:
            for check_id in sorted(guard.CHECKS):
                print("%-5s %-38s %s" % (config.mode_for(check_id), check_id, guard.CHECKS[check_id]))
        for problem in config.problems:
            print("[shell-guards] settings: " + problem)
        return 0
    findings = evaluate(args.check, config, cwd=args.cwd, project_dir=project_dir, env=env)
    if args.json:
        print(json.dumps({"findings": [f.as_dict() for f in findings], "settings_problems": config.problems},
                         indent=2))
    else:
        print(render(findings, config) or "[shell-guards] nothing to report")
    return 2 if any(f.mode == "block" for f in findings) else 0


if __name__ == "__main__":
    sys.exit(main())
