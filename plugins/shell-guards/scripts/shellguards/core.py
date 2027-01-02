"""Shared pieces for all guards: settings, the per-command context, findings.

What it does: loads the JSON settings file, merges it over the defaults,
builds one Context per command (parsed segments, working directory, home
folder) and decides for each finding whether it is off, a warning or a block.

Why one place: every guard must answer "is this mine to judge" from the same
parsed command and the same settings, and no guard decides on its own
whether to block. By default nothing blocks.

What it does not do: it never runs the command, never touches the network
and never writes a file.
"""

import fnmatch
import json
import os
import re
import tempfile

from . import parse as shparse

MODES = ("off", "warn", "block")

DEFAULT_OPTIONS = {
    # "auto" reads $SHELL; set "zsh" or "bash" to force the answer.
    "shell": "auto",
    # Folders the agent may write to. ${PROJECT_DIR} is the project the hook runs in.
    "allowed_roots": ["${PROJECT_DIR}"],
    # Also allow the system temp folders and the session scratchpad.
    "allow_temp": True,
    # Writes here are reported even inside an allowed root. fnmatch patterns.
    "protected_paths": ["~/.ssh/*", "~/.aws/*", "*/.env"],
    # Extra folders that count as "the whole disk" for recursive searches.
    "broad_roots": [],
    # find/rg with a depth limit up to this number are not reported.
    "max_depth_ok": 2,
    # Programs whose exit code matters when they are the first stage of the last pipeline.
    "runners": ["pytest", "python", "python3", "py", "npm", "npx", "yarn", "pnpm", "make",
                "cargo", "go", "node", "pip", "pip3", "tox", "ruff", "mypy", "gradle",
                "mvn", "dotnet", "bash", "sh", "zsh"],
    # File endings that count as code for the heredoc guard.
    "code_extensions": [".py", ".js", ".mjs", ".cjs", ".ts", ".tsx", ".jsx", ".sh", ".bash",
                        ".zsh", ".ps1", ".rb", ".pl", ".go", ".rs", ".c", ".h", ".cpp",
                        ".java", ".php", ".lua", ".sql"],
}


class Finding(object):
    """One thing a guard noticed.

    check: "<guard>/<check>" id, used in settings and in tests.
    message: what is wrong with this command, in one or two sentences.
    fix: what to run instead.
    mode: filled in by the engine: "warn" or "block".
    """

    def __init__(self, check, message, fix):
        self.check = check
        self.guard = check.split("/")[0]
        self.message = message
        self.fix = fix
        self.mode = "warn"

    def as_dict(self):
        return {"check": self.check, "mode": self.mode, "message": self.message, "fix": self.fix}


class Config(object):
    """Settings after merging the file over the defaults.

    default_mode: mode for every check not named in `rules`.
    rules: maps a guard name ("bare-cd") or a check id ("destructive/rm-root")
        to "off", "warn" or "block". The check id wins over the guard name.
    options: see DEFAULT_OPTIONS.
    problems: human-readable notes about a settings file that could not be used.
    """

    def __init__(self, data=None, source=None):
        data = data if isinstance(data, dict) else {}
        self.source = source
        self.problems = []
        self.default_mode = data.get("default_mode", "warn")
        if self.default_mode not in MODES:
            self.problems.append("default_mode %r is not one of off/warn/block; using warn" % (self.default_mode,))
            self.default_mode = "warn"
        self.rules = {}
        rules = data.get("rules", {})
        if isinstance(rules, dict):
            for key, mode in rules.items():
                if mode in MODES:
                    self.rules[key] = mode
                else:
                    self.problems.append("rules[%r] = %r is not one of off/warn/block; ignored" % (key, mode))
        else:
            self.problems.append("`rules` must be a JSON object; no rule from this file is applied")
        self.options = dict(DEFAULT_OPTIONS)
        opts = data.get("options", {})
        if isinstance(opts, dict):
            for key, value in opts.items():
                if key in DEFAULT_OPTIONS and isinstance(value, type(DEFAULT_OPTIONS[key])):
                    self.options[key] = value
                else:
                    self.problems.append("options[%r] is unknown or has the wrong type; ignored" % (key,))
        else:
            self.problems.append("`options` must be a JSON object; defaults are used")

    def mode_for(self, check):
        """Mode of one check id: exact id, then guard name, then default."""
        if check in self.rules:
            return self.rules[check]
        guard = check.split("/")[0]
        if guard in self.rules:
            return self.rules[guard]
        return self.default_mode


def find_config_path(project_dir, env, explicit=None):
    """The settings file to use, or None.

    Order: explicit path, $SHELL_GUARDS_CONFIG, <project>/.claude/shell-guards.json,
    ~/.config/shell-guards/config.json. The first two win even when the file
    does not exist; the last two are used only when present.
    """
    home = env.get("HOME") or os.path.expanduser("~")
    # A path the user named on purpose is returned even if the file is missing,
    # so that load_config() reports it instead of silently using another file.
    for named in (explicit, env.get("SHELL_GUARDS_CONFIG")):
        if named:
            return named
    candidates = []
    if project_dir:
        candidates.append(os.path.join(project_dir, ".claude", "shell-guards.json"))
    candidates.append(os.path.join(home, ".config", "shell-guards", "config.json"))
    for path in candidates:
        if path and os.path.isfile(path):
            return path
    return None


def load_config(path):
    """Read a settings file. A missing or broken file gives defaults plus a note."""
    if not path:
        return Config()
    try:
        with open(path, encoding="utf-8") as fh:
            data = json.load(fh)
    except (OSError, ValueError) as exc:
        cfg = Config()
        cfg.problems.append("settings file %s could not be read (%s); defaults are in use" % (path, exc))
        return cfg
    if not isinstance(data, dict):
        cfg = Config()
        cfg.problems.append("settings file %s is not a JSON object; defaults are in use" % path)
        return cfg
    return Config(data, source=path)


class Context(object):
    """Everything a guard may look at for one command.

    command: the command string. segs / heredocs / pipes: parsed form.
    cwd: folder the command would run in ("" if unknown).
    project_dir: the project root, used for ${PROJECT_DIR}.
    home: the user's home folder. env: environment mapping (injectable in tests).
    options: merged settings options. scratchpad: session scratch folder, if any.
    """

    def __init__(self, command, config, cwd="", project_dir="", env=None, scratchpad=""):
        self.command = command
        self.config = config
        self.options = config.options
        self.env = dict(os.environ) if env is None else env
        self.home = self.env.get("HOME") or os.path.expanduser("~")
        self.cwd = cwd or ""
        self.project_dir = project_dir or self.env.get("CLAUDE_PROJECT_DIR") or self.cwd
        self.scratchpad = scratchpad or ""
        self.segs, self.heredocs = shparse.parse(command)
        self.pipes = shparse.pipelines(self.segs)
        self.changes_dir = any(s.name in ("cd", "pushd", "popd") for s in self.segs)

    def shell(self):
        """"zsh", "bash" or another name: the shell that runs the command."""
        choice = self.options.get("shell", "auto")
        if choice != "auto":
            return choice
        return os.path.basename(self.env.get("SHELL", "")) or "sh"

    def expand(self, text):
        """Expand a leading ~, $HOME, ${HOME} and ${PROJECT_DIR}. Nothing else."""
        text = text.replace("${PROJECT_DIR}", self.project_dir or "")
        text = re.sub(r"^\$(HOME\b|\{HOME\})", lambda m: self.home, text)
        if text == "~" or text.startswith("~/"):
            text = self.home + text[1:]
        return text

    def resolve(self, text, relative_ok=True):
        """Absolute, normalized path for a word of the command, or None.

        None means "cannot judge": the word still holds a variable, a command
        substitution or a wildcard in a folder part, or it is relative and the
        working directory is unknown or changed by the command itself.
        """
        text = self.expand(text)
        if not text:
            return None
        head = os.path.dirname(text)
        if re.search(r"[$`]", text) or re.search(r"[*?\[]", head):
            return None
        if not os.path.isabs(text):
            if not relative_ok or not self.cwd or self.changes_dir:
                return None
            text = os.path.join(self.cwd, text)
        return os.path.normpath(text)


def real(path):
    """Path with symlinks resolved, so that a link into another folder does not hide it."""
    return os.path.realpath(path)


def is_inside(path, root):
    """True if `path` is `root` or lies under it. Both should already be real paths."""
    root = root.rstrip(os.sep) or os.sep
    if root == os.sep:
        return True
    return path == root or path.startswith(root + os.sep)


def temp_roots(ctx):
    """Real paths of the system temp folders and the session scratchpad."""
    roots = {tempfile.gettempdir(), "/tmp", "/var/tmp", "/private/tmp", "/var/folders"}
    if ctx.env.get("TMPDIR"):
        roots.add(ctx.env["TMPDIR"])
    if ctx.scratchpad:
        roots.add(ctx.scratchpad)
    return sorted(set(real(r) for r in roots))


def matches_any(path, patterns, ctx):
    """True if `path` matches one of the fnmatch patterns (after ~ expansion)."""
    for pat in patterns:
        if fnmatch.fnmatch(path, ctx.expand(pat)):
            return True
    return False
