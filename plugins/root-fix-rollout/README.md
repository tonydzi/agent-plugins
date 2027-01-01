# root-fix-rollout

You fixed the bug on one machine, and a week later it is still broken on the others.

This skill makes an agent prove the root cause, write a test that fails without the fix, roll out through a canary, and read the result on every target. Targets without evidence are listed by name.

## What you get

- A root cause backed by a log or an experiment
- A staged rollout with a rollback written first
- A per-target table: applied, what was read, evidence
- An honest "partial" verdict when one target was not checked

Instructions only, no scripts. Works for laptops, servers, containers or environments.

## Install

Claude Code:

```
/plugin marketplace add tonydzi/agent-plugins
/plugin install root-fix-rollout@agent-plugins
```

Codex:

```
codex plugin marketplace add tonydzi/agent-plugins
codex plugin add root-fix-rollout@agent-plugins
```

## License

MIT
