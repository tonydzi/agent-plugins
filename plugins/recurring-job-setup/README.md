# recurring-job-setup

Your scheduled job says "succeeded" every night and has delivered nothing for a week. This skill makes a coding agent set up recurring automation that reaches a real reader and gets noticed when it stops.

## What the agent does

1. **Looks for an existing job** before building a new one.
2. **Picks the simplest mechanism** that fits: hook, OS scheduler, workflow tool, or a scheduled agent task.
3. **Names the consumer and output** up front. No reader, no job.
4. **Proves a run by hand**, then puts the schedule on probation.
5. **Checks the first unattended run**, including permission prompts and time limits.
6. **Watches the age of the output** from outside the job.

## When it helps

- "Make this happen automatically" requests.
- Jobs that run on an event or schedule with no natural end.

It is the wrong tool for a finite batch or a one-time chore.

## Example

Ask: "Collect replies to our applications every day." The agent reports the mechanism, the consumer, what the manual run delivered, whether an unattended run has happened yet, and how a silent failure would be caught.

## Install

Claude Code:

```text
/plugin marketplace add tonydzi/agent-plugins
/plugin install recurring-job-setup@agent-plugins
```

Any other agent (Codex, Cursor, Gemini CLI): copy `skills/recurring-job-setup/SKILL.md` into the directory your agent loads skills or rules from.

## Contents

- `skills/recurring-job-setup/SKILL.md`: the method, checks and failure modes.
- `.claude-plugin/plugin.json`: plugin manifest.

The plugin ships no scripts and no telemetry.

## License

MIT
