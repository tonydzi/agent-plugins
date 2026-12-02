# mcp-liveness-check

Your MCP connector says green while your account has been logged out for weeks. This skill makes a coding agent prove a connector works before it calls it alive.

## What the agent does

1. **Layers.** Sorts every piece of evidence into `transport` (port, HTTP reply, process), `artifact` (binary, credentials file, config entry), `access` (a real read call for the right account) or `output` (a fresh result at the consumer).
2. **One rule.** Calls a server `alive` only on `access` or `output`. Transport or artifact alone gives `reachable`. Not measured gives `unknown`. Old evidence gives `stale`, which is red.
3. **Zero-risk first.** Uses one cheap read call on the server already loaded in the session instead of starting a new client.
4. **Second-client trap.** Never spawns a second client on a single-login server (a duplicated session can log the account out).
5. **Cost.** Flags stdio servers that start in every session and counts real tool calls, not name matches, before suggesting removal.
6. **Report.** One line per server with verdict, layer, fact and timestamp, plus the next action for anything not green.

## When it helps

- Tools from a server disappeared from the session.
- A pre-flight before work that depends on messaging, calendar, drive or database connectors.
- A dashboard says everything is green and you want to know if that is true.

It does not install, reconnect or reconfigure anything; those stay the owner's decision.

## Install

Claude Code:

```text
/plugin marketplace add tonydzi/agent-plugins
/plugin install mcp-liveness-check@agent-plugins
```

Any other agent (Codex, Cursor, Gemini CLI): copy `skills/mcp-liveness-check/SKILL.md` into the directory your agent loads skills or rules from. The skill is plain markdown and needs no extra tools.

## Use

Ask the agent: `check my MCP connectors`, `are my tools alive`, or invoke the skill by name.

## Contents

- `skills/mcp-liveness-check/SKILL.md`: the method, checks and failure modes.
- `.claude-plugin/plugin.json`: plugin manifest.

The plugin ships no scripts and no telemetry.

## License

MIT
