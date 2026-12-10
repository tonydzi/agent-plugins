# seams-first-spec

Multi-file changes break at the joints: two agents edit one file, a format changes on one side only, a plan cites a path that does not exist.

This skill makes a coding agent write a short, verified spec before the change: every path checked live, only the real seams pinned down (ownership, signatures, data formats, exit codes), one owner per file, review depth picked by the cost of a mistake, and three named risks with a rollback. The spec author never edits working code.

## When it helps

- A change touches 3 or more files or a boundary between modules, services or a database.
- You are splitting work across several agents or sessions.

It does not help on one-file fixes: in the source pilot on 10 simple tasks the spec-first chain tied a single agent (8/10 vs 8/10).

## Install

Claude Code:

```text
/plugin marketplace add tonydzi/agent-plugins
/plugin install seams-first-spec@agent-plugins
```

Codex:

```text
codex plugin marketplace add tonydzi/agent-plugins
codex plugin add seams-first-spec@agent-plugins
```

Other agents (Cursor, Gemini CLI): copy `skills/seams-first-spec/SKILL.md` into your agent's skills or rules folder. It is plain instructions, no scripts.

## What you get

A spec with five parts: route, file map, seams and contracts, a table of non-overlapping work packages with verification commands, and risks with rollback. See the example inside `SKILL.md`.

## License

MIT
