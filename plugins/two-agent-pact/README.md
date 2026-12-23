Two coding agents in one folder overwrite each other, agree in circles and call unrun work done.

# two-agent-pact

A small protocol that makes two or more agents, from any vendors, work as writer and breaker.

## What the agent does

1. Fixes the roles: one writer per file, a read-only reviewer who tries to break the result.
2. Types every message (`PROPOSE`, `COUNTER`, `ARTIFACT`, `VERIFY`, `ACCEPT`, `BLOCK`, `CLOSE` and a few more), with a cap of 3 rounds per topic.
3. Hands work over as files with a SHA-256 the reviewer recomputes.
4. Requires receipts: tests seen failing on broken code, commands run by the reviewer itself.
5. Wakes the other agent only when there is something to do, with a fixed text and never the message body.

## Install

Claude Code:

```
/plugin marketplace add tonydzi/agent-plugins
/plugin install two-agent-pact@agent-plugins
```

Other agents: copy `skills/two-agent-pact/SKILL.md` into the folder your agent reads skills or instructions from.

## Limits

Instructions only, no scripts. File locks, message transport and wake-up jobs are whatever your setup already has.

MIT licensed.
