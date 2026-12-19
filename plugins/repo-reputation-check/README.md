# repo-reputation-check

A repo with 5k stars and a bold README can still leak your keys or get your accounts banned. This skill makes a coding agent check before you depend on it.

Give the agent a repo URL and one sentence about why you want it. It reads the pulse and issues through the GitHub API, turns every README promise into an unverified claim, searches for real measurements and security reports, checks terms-of-service risk when the tool touches accounts, and ends with a verdict tied to your use case: take it, take it with named fences, or do not touch.

## Install

Claude Code:

```text
/plugin marketplace add tonydzi/agent-plugins
/plugin install repo-reputation-check@agent-plugins
```

Codex:

```text
codex plugin marketplace add tonydzi/agent-plugins
codex plugin add repo-reputation-check@agent-plugins
```

Other agents (Cursor, Gemini CLI): copy `skills/repo-reputation-check/SKILL.md` into your agent's skills or rules folder. It is plain instructions, no scripts. It needs the GitHub CLI (`gh`) or any way to call the GitHub REST API.
