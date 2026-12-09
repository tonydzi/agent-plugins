# scheduled-agent-cost-cut

Your scheduled agent jobs burn tokens, and switching to a cheaper model only divides a bill whose real driver is turns times the context carried on every turn.

This skill makes the agent:

1. **Measure cost per run with code**, not per window, and separate one-shot seeds from recurring jobs.
2. **Apply levers in a fixed order**:
   - split the job into a code pre-gate (exit `0` = nothing to do, `10` = wake with a list, anything else = failure, never treated as clean) and a short model step;
   - run less often, except watchdogs, whose interval must stay below their head start and the consumer's notice time;
   - narrow the carried prefix by running headless with only the tools the job uses;
   - only then move technical jobs to a cheaper model;
   - enforce a call cap with a hook, because a cap written in the prompt is ignored;
   - retire jobs with no consumer by disabling them with a review date.
3. **Change one job first**, with a rollback named before the change.
4. **Prove savings** with the same instrument and window a week later, and roll back if per-run cost did not drop.

Numbers in the skill come from real measurements, for example 366 sessions in one day that made zero tool-server calls and re-read 304M tokens of prefix.

## Install

Claude Code:

```
/plugin marketplace add tonydzi/agent-plugins
/plugin install scheduled-agent-cost-cut@agent-plugins
```

Codex:

```
codex plugin marketplace add tonydzi/agent-plugins
codex plugin add scheduled-agent-cost-cut@agent-plugins
```

Other agents (Cursor, Gemini CLI and others): copy `skills/scheduled-agent-cost-cut/SKILL.md` into the agent's rules or skills folder.

## License

MIT
