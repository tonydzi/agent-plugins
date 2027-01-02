# declined-decisions-log

Your agent keeps proposing the idea you turned down last week, because a new session does not remember that you said no, or why.

This skill keeps one short register of declined and deferred proposals and makes the agent read it before proposing.

## What the agent does

1. **Records every rejection or deferral:** what was proposed, why it was turned down, and the condition under which it is worth another look.
2. **Looks before proposing:** searches the register for the topic.
3. **Warns instead of repeating:** "this was declined on <date> because X, come back if Y".
4. **Keeps automatically captured entries apart** until a person confirms them.

## When it helps

- "Did we already reject this?"
- "What have we said no to, and why?"
- Before suggesting a new tool, refactor or process change in a long-running project.

## Install

Claude Code:

```
/plugin marketplace add tonydzi/agent-plugins
/plugin install declined-decisions-log@agent-plugins
```

Codex:

```
codex plugin marketplace add tonydzi/agent-plugins
codex plugin add declined-decisions-log@agent-plugins
```

Instructions only: no scripts, no network calls.

License: MIT
