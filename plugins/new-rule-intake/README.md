# new-rule-intake

You tell your coding agent "never do X again", it writes that into a note, and next week a scheduled job or a parallel session does X anyway. This skill makes the agent put the rule where it will load, give it a check that goes red, and lock bans at every place that can switch the thing back on.

## What the agent does

1. **Recall.** Searches every place rules live before writing, so it updates instead of duplicating.
2. **Route.** Picks homes by the form of the rule: always-loaded file, memory, hook, scheduled job, skill, human rulebook.
3. **Always-loaded trace.** Leaves one short line in the file that loads in every session.
4. **Lock bans at every starter.** For "turn X off", lists everything that can start X and puts a fail-closed hold check into each one.
5. **Door and liveness.** Names an executable check, what runs it, and who reads it; or states that the rule is unchecked and what that costs.
6. **Close the old rule.** Marks the rule it replaces as superseded.
7. **Report.** One row per home with a verdict.

## When it helps

- "From now on...", "always...", "never again..." instructions to an agent.
- Turning off or pausing an automated job, post, or submission.
- Turning an incident lesson into a rule that actually sticks.

It is not a tool for shortening an existing rules file.

## Install

Claude Code:

```text
/plugin marketplace add tonydzi/agent-plugins
/plugin install new-rule-intake@agent-plugins
```

Any other agent (Codex, Cursor, Gemini CLI): copy `skills/new-rule-intake/SKILL.md` into the directory your agent loads skills or rules from. The skill is plain markdown and uses only common tools (`grep`, `git`, your test runner).

## Use

Ask the agent: `add this as a rule`, `from now on never ...`, `stop the nightly job from posting until further notice`, or invoke the skill by name.

## Contents

- `skills/new-rule-intake/SKILL.md`: the method, an example, checks and failure modes.
- `.claude-plugin/plugin.json`: plugin manifest.

The plugin ships no scripts and no telemetry.

## License

MIT
