"""Hook and CLI tests: what the script prints and which exit code it returns.

What these tests guard: the contract with the agent harness. A warning must
exit 0 and carry the text in `hookSpecificOutput.additionalContext`; a block
must exit 2 with the reason on stderr; a clean command, another tool, broken
input or a broken settings file must never stop the call (fail-open).

The script is run as a real subprocess, the way the harness runs it, with an
invented home folder and project. No checked command is ever executed.
"""

import json
import os
import subprocess
import sys
import tempfile
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
SCRIPT = os.path.join(os.path.dirname(HERE), "scripts", "shell_guard.py")
EXAMPLE = os.path.join(os.path.dirname(HERE), "shell-guards.example.json")


class HookCase(unittest.TestCase):
    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        base = os.path.realpath(self._tmp.name)
        self.home = os.path.join(base, "home", "sam")
        self.project = os.path.join(self.home, "work", "shop")
        os.makedirs(os.path.join(self.project, ".claude"))
        self.env = {"HOME": self.home, "SHELL": "/bin/zsh", "PATH": os.environ.get("PATH", ""),
                    "CLAUDE_PROJECT_DIR": self.project}
        if os.environ.get("SYSTEMROOT"):  # Python on Windows needs it to start
            self.env["SYSTEMROOT"] = os.environ["SYSTEMROOT"]

    def tearDown(self):
        self._tmp.cleanup()

    def settings(self, data):
        """Write the project settings file. `data` may be a dict or raw text."""
        path = os.path.join(self.project, ".claude", "shell-guards.json")
        with open(path, "w", encoding="utf-8") as fh:
            fh.write(data if isinstance(data, str) else json.dumps(data))

    def hook(self, command, tool="Bash", raw=None):
        """Run the hook once. Returns (exit code, stdout, stderr)."""
        payload = raw if raw is not None else json.dumps(
            {"hook_event_name": "PreToolUse", "tool_name": tool, "cwd": self.project,
             "tool_input": {"command": command}})
        p = subprocess.run([sys.executable, SCRIPT], input=payload, capture_output=True,
                           text=True, env=self.env, timeout=30)
        return p.returncode, p.stdout, p.stderr

    def cli(self, *args):
        p = subprocess.run([sys.executable, SCRIPT] + list(args), capture_output=True, text=True,
                           env=self.env, cwd=self.project, timeout=30)
        return p.returncode, p.stdout, p.stderr


class TestHookProtocol(HookCase):
    def test_clean_command_is_silent(self):
        """Nothing to say: exit 0 and not one byte of output."""
        self.assertEqual(self.hook("git status"), (0, "", ""))

    def test_warning_goes_to_the_model_and_does_not_block(self):
        """Default mode: exit 0, text in additionalContext, a one-line note for the user."""
        code, out, err = self.hook("cd build && make")
        self.assertEqual((code, err), (0, ""))
        data = json.loads(out)
        self.assertEqual(data["hookSpecificOutput"]["hookEventName"], "PreToolUse")
        self.assertIn("bare-cd/top-level", data["hookSpecificOutput"]["additionalContext"])
        self.assertIn("(cd build && your-command)", data["hookSpecificOutput"]["additionalContext"])
        self.assertIn("1 warning", data["systemMessage"])
        self.assertNotIn("permissionDecision", data["hookSpecificOutput"])

    def test_block_mode_exits_2_with_reason_on_stderr(self):
        """Only what the settings name blocks: exit 2, reason on stderr, nothing on stdout."""
        self.settings({"rules": {"destructive/rm-root": "block"}})
        code, out, err = self.hook("rm -rf ~")
        self.assertEqual((code, out), (2, ""))
        self.assertIn("BLOCK destructive/rm-root", err)
        self.assertIn("was not run", err)

    def test_block_setting_does_not_leak_to_other_checks(self):
        """Blocking one check leaves the others as warnings."""
        self.settings({"rules": {"destructive/rm-root": "block"}})
        code, out, _err = self.hook("git reset --hard")
        self.assertEqual(code, 0)
        self.assertIn("warn destructive/git-reset-hard", json.loads(out)["hookSpecificOutput"]["additionalContext"])

    def test_other_tools_are_ignored(self):
        """The hook judges Bash calls only."""
        self.assertEqual(self.hook("rm -rf ~", tool="Write"), (0, "", ""))

    def test_broken_input_fails_open(self):
        """Garbage on stdin must not stop the agent: exit 0, a note on stderr."""
        code, out, err = self.hook("", raw="not json")
        self.assertEqual((code, out), (0, ""))
        self.assertIn("not JSON", err)

    def test_missing_command_fails_open(self):
        self.assertEqual(self.hook("", raw=json.dumps({"tool_name": "Bash", "tool_input": {}})), (0, "", ""))
        self.assertEqual(self.hook("", raw=json.dumps({"tool_name": "Bash", "tool_input": None})), (0, "", ""))

    def test_broken_settings_file_falls_back_to_defaults_and_says_so(self):
        """A settings file that is not JSON: defaults apply, and the warning text names the problem."""
        self.settings("{ not json")
        code, out, _err = self.hook("cd build && make")
        self.assertEqual(code, 0)
        text = json.loads(out)["hookSpecificOutput"]["additionalContext"]
        self.assertIn("bare-cd/top-level", text)
        self.assertIn("could not be read", text)

    def test_named_settings_file_that_is_missing_is_reported(self):
        """SHELL_GUARDS_CONFIG pointing nowhere must not silently fall back: the user is told, even on a clean command."""
        self.settings({"rules": {"bare-cd": "block"}})
        self.env["SHELL_GUARDS_CONFIG"] = os.path.join(self.home, "missing.json")
        code, out, _err = self.hook("git status")
        self.assertEqual(code, 0)
        data = json.loads(out)
        self.assertIn("missing.json", data["systemMessage"])
        self.assertIn("could not be read", data["hookSpecificOutput"]["additionalContext"])

    def test_strict_mode_fails_closed(self):
        """SHELL_GUARDS_STRICT=1: broken input or unusable settings cancel the call instead of passing it."""
        self.env["SHELL_GUARDS_STRICT"] = "1"
        self.assertEqual(self.hook("", raw="not json")[0], 2)
        self.settings("{ not json")
        code, out, err = self.hook("git status")
        self.assertEqual((code, out), (2, ""))
        self.assertIn("SHELL_GUARDS_STRICT", err)

    def test_crashed_guard_warns_by_default_and_blocks_in_strict_mode(self):
        """A settings value that makes one guard raise: the call passes with a note, or is cancelled under strict."""
        self.settings({"options": {"allowed_roots": [None]}})
        code, out, _err = self.hook("echo x > notes.txt")
        self.assertEqual(code, 0)
        self.assertIn("write-outside-workspace/internal-error", out)
        self.env["SHELL_GUARDS_STRICT"] = "1"
        code, out, err = self.hook("echo x > notes.txt")
        self.assertEqual((code, out), (2, ""))
        self.assertIn("write-outside-workspace/internal-error", err)

    def test_rules_of_the_wrong_type_are_reported(self):
        """`"rules": null` must not look like a healthy file: a note by default, a cancelled call under strict."""
        self.settings({"rules": None})
        code, out, _err = self.hook("git status")
        self.assertEqual(code, 0)
        self.assertIn("`rules` must be a JSON object", out)
        self.env["SHELL_GUARDS_STRICT"] = "1"
        self.assertEqual(self.hook("git status")[0], 2)

    def test_strict_mode_leaves_healthy_calls_alone(self):
        """Strict mode changes nothing when input and settings are fine."""
        self.env["SHELL_GUARDS_STRICT"] = "1"
        self.assertEqual(self.hook("git status"), (0, "", ""))
        self.assertEqual(self.hook("cd build && make")[0], 0)

    def test_settings_from_environment_variable(self):
        """SHELL_GUARDS_CONFIG wins over the project file."""
        self.settings({"rules": {"bare-cd": "block"}})
        other = os.path.join(self.home, "guards.json")
        with open(other, "w", encoding="utf-8") as fh:
            json.dump({"rules": {"bare-cd": "off"}}, fh)
        self.env["SHELL_GUARDS_CONFIG"] = other
        self.assertEqual(self.hook("cd build && make"), (0, "", ""))


class TestCli(HookCase):
    def test_check_prints_finding_and_exits_0_on_warning(self):
        code, out, _err = self.cli("--check", "pytest -q | tail -5")
        self.assertEqual(code, 0)
        self.assertIn("warn pipe-exit-code/final-runner", out)

    def test_check_exits_2_when_blocked(self):
        self.settings({"rules": {"destructive": "block"}})
        code, out, _err = self.cli("--check", "git push --force")
        self.assertEqual(code, 2)
        self.assertIn("BLOCK destructive/git-force-push", out)

    def test_check_clean_command(self):
        code, out, _err = self.cli("--check", "ls -la")
        self.assertEqual((code, out.strip()), (0, "[shell-guards] nothing to report"))

    def test_json_output(self):
        code, out, _err = self.cli("--check", "git stash", "--json")
        data = json.loads(out)
        self.assertEqual(code, 0)
        self.assertEqual([f["check"] for f in data["findings"]], ["destructive/git-stash"])
        self.assertEqual(data["findings"][0]["mode"], "warn")

    def test_list_shows_every_check_with_mode(self):
        self.settings({"rules": {"destructive/rm-root": "block", "bare-cd": "off"}})
        code, out, _err = self.cli("--list")
        self.assertEqual(code, 0)
        lines = out.strip().splitlines()
        self.assertEqual(len(lines), 24)
        self.assertTrue(any(l.split()[:2] == ["block", "destructive/rm-root"] for l in lines))
        self.assertTrue(any(l.split()[:2] == ["off", "bare-cd/top-level"] for l in lines))

    def test_missing_config_argument_is_an_error(self):
        code, _out, err = self.cli("--check", "ls", "--config", os.path.join(self.home, "nope.json"))
        self.assertEqual(code, 1)
        self.assertIn("not found", err)

    def test_example_settings_file_is_valid(self):
        """The shipped example loads without a single complaint and blocks what it says it blocks."""
        code, out, _err = self.cli("--list", "--config", EXAMPLE)
        self.assertEqual(code, 0)
        self.assertNotIn("settings:", out)
        self.assertTrue(any(l.split()[:2] == ["block", "destructive/rm-root"] for l in out.splitlines()))


if __name__ == "__main__":
    unittest.main()
