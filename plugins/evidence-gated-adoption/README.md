# evidence-gated-adoption

Outside ideas get "adopted" as notes nobody reads or as quiet dead code; this skill makes an agent prove an idea works before it becomes a process, or drop it with a reason.

## What it does

It runs an idea through a gated state machine: intake, mapping with a no-op check (do you already have it?), a before/after test on real data with thresholds written down first, a time-boxed trial, promotion that requires a named consumer, and a separate verify stage at day 7, 30 and 90. A drop is allowed at every gate and is recorded with a "reconsider if" condition.

## Install

Claude Code:

```
/plugin marketplace add tonydzi/agent-plugins
/plugin install evidence-gated-adoption@agent-plugins
```

Other agents (Codex, Cursor, Gemini CLI): copy `skills/evidence-gated-adoption/SKILL.md` into the agent's skills or rules folder.

## Use

Ask: "Adopt this practice from the article, using evidence-gated adoption." The agent returns the stage reached, the evidence for it, and either the next gate or a DROP with its reason.

## Files

- `skills/evidence-gated-adoption/SKILL.md`: the method (When to use, Steps, Checks before you say done, Failure modes, an example).
- `.claude-plugin/plugin.json`: plugin manifest.

Instructions only. No scripts, no network calls.

License: MIT.
