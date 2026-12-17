# pr-queue-check

You write a careful pull request for someone else's repository, and it sits for months without a single comment. This skill makes a coding agent measure the queue before any code is written.

**A cold pull request into a silent queue is noise, not a contribution.**

## What the agent does

1. **Looks for a lock first:** CONTRIBUTING rules, an approved-contributors list, "issue first" or "no unsolicited PRs".
2. **Measures the open queue:** count, median age, share of PRs with no comment.
3. **Measures who gets merged:** same-day merges (pre-arrangement), one-time authors, and merges from people outside the project.
4. **Counts your own PRs there** and reads the closing comments of rejected ones for pointers to the right door.
5. **Finds live doors:** open issues with recent human activity that match your artifact in the title, a label, or at least two words of the body.
6. **Gives one verdict:** go via issue, ask first, do not push, locked, or not measured.

## When it helps

- Before forking a repository you do not maintain.
- Choosing which of several repositories to offer a fix to.
- Deciding whether to warm your unanswered PRs or stop sending new ones.

## Example output

Made-up repository, illustrative numbers:

```
queue        143 open PRs (all fetched) · median age 21 d · 38% without comments
outsiders    44 merges from 29 authors · median 4 d · 9 authors unknown
doors        #812 "Retry on stream disconnect" · human comment 6 d ago · matched: title
verdict      go via issue: comment on #812 with the repro, build after a maintainer reply
```

## Install

Claude Code:

```
/plugin marketplace add tonydzi/agent-plugins
/plugin install pr-queue-check@agent-plugins
```

Codex:

```
codex plugin marketplace add tonydzi/agent-plugins
codex plugin add pr-queue-check@agent-plugins
```

Instructions only: the plugin ships one markdown skill and runs no code of its own. The agent uses `gh`.

## License

MIT
