# safe-app-restart

"Just restart it" kills the wrong process, loses open tabs and calls a launch exit code success. This skill makes a coding agent restart one hung app safely and prove the new instance actually answers.

## What the agent does

1. **Identify the instance.** PID, start time, executable, profile or project, windows, load, from live OS tools.
2. **Save what can be resumed.** Plain tab URLs to a private local file (token-bearing URLs excluded), open documents saved, agent session id and resume command recorded.
3. **Quit gracefully.** The app's own Quit or a normal signal, up to 30 seconds, no clicking through "unsaved changes".
4. **Force-stop only the proven-hung instance.** By PID, never by name across all instances.
5. **Relaunch the same thing.** Same product, profile and project.
6. **Prove it.** New PID and start time plus a UI answer or health check; restored context compared with what was saved.

It also covers the agent restarting its own host process: a handoff to an independent runner first, or no restart.

## When it helps

- A frozen browser, editor, desktop app or agent session.
- Machines that run several instances or profiles of the same app side by side.

It is the wrong tool for an OS reboot, a reinstall, or an app that crashes on start.

## Install

Claude Code:

```text
/plugin marketplace add tonydzi/agent-plugins
/plugin install safe-app-restart@agent-plugins
```

Any other agent (Codex, Cursor, Gemini CLI): copy `skills/safe-app-restart/SKILL.md` into the directory your agent loads skills or rules from. The skill is plain markdown and uses only the operating system's own process tools on macOS, Linux or Windows.

## Use

Ask the agent: `restart <app>, it is frozen`, or invoke the skill by name.

## Contents

- `skills/safe-app-restart/SKILL.md`: the method, checks and failure modes.
- `.claude-plugin/plugin.json`: plugin manifest.

The plugin ships no scripts, no telemetry and makes no network calls.

## License

MIT
