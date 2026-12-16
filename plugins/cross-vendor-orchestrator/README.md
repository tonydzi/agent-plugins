# cross-vendor-orchestrator

One model writes the code, the same model writes the tests, the same model says "done", and they all share one set of blind spots. This skill makes a coding agent act as an orchestrator instead: it splits the work, hands each piece to a writer and a breaker from different model families, and accepts nothing without command output.

**The orchestrator checks. The executors build.**

## What the agent does

1. **Decides whether to orchestrate at all:** a one-file change is done directly; a change across modules gets a seam map first.
2. **Splits the task into packages:** one goal, its own files (no file shared between packages), and a pass/fail check command each.
3. **Assigns a writer and a breaker from different vendors** for every package, at least 2 families, preferably 3.
4. **Sends each executor a self-contained prompt file** and gets back full files in a fixed format.
5. **Runs the checks itself:** the breaker's test must fail on a broken version and pass on the clean one.
6. **Loops at most 3 rounds per package,** then gives the package to a writer from another family.
7. **When several models got the same task at once,** runs a short role auction so exactly one becomes the orchestrator.

## When it helps

- A task with 3 or more independent parts, or one that needs a check by a different model.
- You have access to more than one model family (for example through CLIs or an API router) and want them to catch each other's mistakes.
- Several agents received the same task in a shared channel and would otherwise all start coding.

Not for small edits: under about 10 changed lines, the orchestrator does the work itself and says so.

## Example output

```json
{"orchestrator_writes_code": false,
 "packages": [
  {"id": "core",  "goal": "parse the config file", "files": ["config.py"],
   "writer_vendor": "openai", "breaker_vendor": "google", "check_cmd": "python -m pytest test_config.py"},
  {"id": "tests", "goal": "edge cases for the parser", "files": ["test_config.py"],
   "writer_vendor": "google", "breaker_vendor": "openai", "check_cmd": "python -m pytest test_config.py"}
 ]}
```

## Install

Claude Code:

```
/plugin marketplace add tonydzi/agent-plugins
/plugin install cross-vendor-orchestrator@agent-plugins
```

Any other agent: copy `skills/cross-vendor-orchestrator/SKILL.md` into its skills or rules folder. Instructions only, no scripts.

## License

MIT
