Your agent session died mid-task, and the new one has no idea what was done, what is still running or what is safe to repeat.

# resume-after-crash

A short recovery routine for the first turn after a crash, a reboot or a closed window.

## What the agent does

1. Checks the clock against the last recorded activity before trusting any date.
2. Rebuilds "where we were" from durable records: session logs, transcripts, git.
3. Pings what the work depends on and marks each item green, warning or red.
4. Gathers the previous conversation into one file a fresh session can read.
5. Answers with one short card that ends in the next step.

## Install

Claude Code:

```
/plugin marketplace add tonydzi/agent-plugins
/plugin install resume-after-crash@agent-plugins
```

Other agents: copy `skills/resume-after-crash/SKILL.md` into the folder your agent reads skills or instructions from.

## Limits

Instructions only, no scripts. The agent can only recover what was written to disk before the crash. A clean end of a session is a different job: write a handoff then.

MIT licensed.
