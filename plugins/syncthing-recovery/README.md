# syncthing-recovery

Your Syncthing devices stopped seeing each other, and the obvious fix (restore the old device ID, press Revert, re-pair everything) can make it much worse. This skill makes a coding agent recover sync from live evidence, in a safe order.

## What the agent does

1. **Rules out sleep** before touching the network or the config.
2. **Finds the disconnected devices** through the REST API.
3. **Verifies the hub identity** and folder paths on the live daemon, not from memory.
4. **Handles a destroyed home directory:** hunts for the old certificate first, and only then moves peers to the new ID.
5. **Re-pairs peers** and removes stale entries.
6. **Proves it** with connection state and folder status.

It also lists the traps: one-sided connection tuning, Revert and Override on history folders, and watchdogs that kill a busy daemon.

## When it helps

- Devices show as disconnected or report an unknown device.
- A cleanup or reinstall changed a device ID.
- Connections drop and reconnect in a loop.

The agent needs shell access to at least the hub device and its API key. It is the wrong tool for choosing what to sync or for first-time setup.

## Example

Ask: "My laptop and desktop stopped syncing." The agent reports the cause, the change it made, the proof that devices reconnected, and what it could not check.

## Install

Claude Code:

```text
/plugin marketplace add tonydzi/agent-plugins
/plugin install syncthing-recovery@agent-plugins
```

Any other agent (Codex, Cursor, Gemini CLI): copy `skills/syncthing-recovery/SKILL.md` into the directory your agent loads skills or rules from.

## Contents

- `skills/syncthing-recovery/SKILL.md`: the method, checks and failure modes.
- `.claude-plugin/plugin.json`: plugin manifest.

The plugin ships no scripts and no telemetry.

## License

MIT
