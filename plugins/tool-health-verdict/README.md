# tool-health-verdict

Ask an agent "is X working?" and you usually get "seems fine" because a process is running or a file exists; this skill makes it measure instead.

**A file on disk is not a working tool. A green exit code is not delivery.**

## What the agent does

1. **Names X and where it runs,** taking machines and environments from the project's own config, not memory.
2. **Runs an existing health check first** if the project has one (status command, health endpoint, monitoring script).
3. **Otherwise measures live:** at least two pieces of evidence by different methods, for example "process alive" and "fresh output at the consumer".
4. **Checks every age against the clock** (`date -u`), so "the file exists" becomes "the file is 49 hours old".
5. **Gives the verdict by rule:** GREEN only when all evidence is fresh and seen at the consumer; WARN for partial, stale, under 90% coverage or timed out; RED for dead, erroring or older than the consumer's deadline. An unreachable machine is "not checked".
6. **Names the next step** for every RED or WARN.

## When it helps

- "Is the sync / index / scheduled job / local server / MCP server working?"
- "How often does it crash?", "Which version or model is it on?"
- Before anyone writes "it works" in a report about a tool they did not just build.

Not for proving something you just built works, and not for repairing something already known to be broken.

## Example output

```
X: nightly export job · on build server
Verdict: RED
Numbers: last export file 49 h old (deadline 24 h); 2 runs in 7 days, both exit 1
Evidence: `ls -lt exports/ | head -2` -> exit 0; `journalctl -u export.timer --since "7 days ago"` -> exit 0
Not checked: the downstream dashboard, no access from this machine
Next: read the job's last error log, fix the failing step, confirm a fresh file appears
```

The timer is enabled and the job "exists", and it is still RED: the consumer has received nothing in two days.

## Install

Claude Code:

```
/plugin marketplace add tonydzi/agent-plugins
/plugin install tool-health-verdict@agent-plugins
```

Codex:

```
codex plugin marketplace add tonydzi/agent-plugins
codex plugin add tool-health-verdict@agent-plugins
```

Instructions only: the plugin ships one markdown skill and runs no code of its own. The agent uses standard tools such as `ps`, `stat`, `curl`, the system log and the project's own status commands.

## License

MIT
