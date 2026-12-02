# instruction-file-revision

Every cleanup of `CLAUDE.md` or `AGENTS.md` silently drops a rule someone paid for with an incident. This skill makes a coding agent prove the rewrite lost nothing before it replaces the live file.

## What the agent does

1. **Freeze.** Reads the full current file and records size and SHA-256.
2. **Requirement map.** One row per clause with its exceptions, limits, new location and a behavior probe.
3. **Byte-span inventory.** Splits the source into spans that concatenate back to the exact bytes; each span is kept, merged or dropped with a reason.
4. **Rewrite.** Folds repetition into principles; keeps numbers, exceptions, permission and irreversibility gates explicit.
5. **Behavior tests.** Cold-reader probes before and after, plus negative controls that must go red on a deliberately broken copy.
6. **Outside reviewer.** A model from another family reads the full candidate, bound by hash.
7. **Apply.** Hash-checked apply, rebase on drift, read-back before any retry after a timeout.

## When it helps

- Your instruction file grew too long and you want it shorter without losing behavior.
- You are moving procedures out into skills and leaving short triggers behind.
- You are merging several rules files into one.

It is overkill for a single obvious one-line edit.

## Install

Claude Code:

```text
/plugin marketplace add tonydzi/agent-plugins
/plugin install instruction-file-revision@agent-plugins
```

Any other agent (Codex, Cursor, Gemini CLI): copy `skills/instruction-file-revision/SKILL.md` into the directory your agent loads skills or rules from. The skill is plain markdown and uses only common tools (`sha256sum` or `shasum`, `diff`, `git`).

## Use

Ask the agent: `shorten AGENTS.md without losing rules`, `revise CLAUDE.md safely`, or invoke the skill by name.

## Contents

- `skills/instruction-file-revision/SKILL.md`: the method, checks and failure modes.
- `.claude-plugin/plugin.json`: plugin manifest.

The plugin ships no scripts and no telemetry.

## License

MIT
