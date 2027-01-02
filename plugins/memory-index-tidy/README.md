# memory-index-tidy

A memory index that is loaded into every session grows until the harness silently cuts off its tail, and the agent forgets things without any error message.

This skill makes the agent tidy that index without losing the way back to any note.

## What the agent does

1. **Confirms it owns the index.** Synced copies and temporary session folders look the same as your own; writing to another writer's copy loses memory.
2. **Measures first:** size, line count, orphan notes, broken links.
3. **Does the mechanical part without judgement:** orphan notes get a pointer in an archive file that is not loaded, with the hook taken from the note's own description.
4. **Folds a topic into a hub** when three or more related lines have none, moving the lines word for word.
5. **Decides what stays live:** standing rules that can matter in a session that never opens the hub. When in doubt, the line stays.
6. **Checks the result with commands,** not with its own report.

## When it helps

- "The memory index is bloated, clean it up."
- A size warning from your harness about an always-loaded memory file.
- Notes exist on disk that no session ever finds.

## Install

Claude Code:

```
/plugin marketplace add tonydzi/agent-plugins
/plugin install memory-index-tidy@agent-plugins
```

Codex:

```
codex plugin marketplace add tonydzi/agent-plugins
codex plugin add memory-index-tidy@agent-plugins
```

Instructions only: no scripts, no network calls.

License: MIT
