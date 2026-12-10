# external-tool-verdict

"Is this new tool useful for us?" usually gets a retelling of the tool's own README. This skill makes a coding agent answer with evidence instead.

The agent checks whether you already decided on it, builds a card from the primary source, runs the tool once in a sandbox on your own input, compares it feature by feature with the part you already have, looks for a simpler option, and ends with exactly one verdict:

- **ADOPT**: take it, after a green canary;
- **CANARY**: try it in one place, with a harvest date and a named rollback;
- **STEAL-IDEA**: skip the tool, port one technique;
- **PARK**: not worth it, logged with a "revisit if" condition.

Paid plans, new accounts and secrets always wait for a human yes.

## Install

Claude Code:

```text
/plugin marketplace add tonydzi/agent-plugins
/plugin install external-tool-verdict@agent-plugins
```

Codex:

```text
codex plugin marketplace add tonydzi/agent-plugins
codex plugin add external-tool-verdict@agent-plugins
```

Other agents (Cursor, Gemini CLI): copy `skills/external-tool-verdict/SKILL.md` into your agent's skills or rules folder. It is plain instructions, no scripts.

## What you get

A verdict word, evidence of a live trial (command and exit code), a comparison table against your own part, and the verdict's follow-up done in the same pass. See the example inside `SKILL.md`.

## License

MIT
