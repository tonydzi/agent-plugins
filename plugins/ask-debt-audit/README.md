# ask-debt-audit

Your agent keeps stopping to ask you things, the questions expire unanswered, and you have no number for how bad it is.

This skill makes the agent audit its own approval requests: how many, how many expired, which class fills the queue, and which questions described work it should simply have done. It reads a record of requests (database, queue, chat export or transcripts) and changes nothing in it.

## What you get

- Expiry rate, per class and by week
- A named list of false questions
- A next step per class: do it, fix the component that asks, or repackage the request
- Guards against a debt that "falls" only because old items left the window

Instructions only, no scripts. Approvals for money and other irreversible actions stay with you.

## Install

Claude Code:

```
/plugin marketplace add tonydzi/agent-plugins
/plugin install ask-debt-audit@agent-plugins
```

Codex:

```
codex plugin marketplace add tonydzi/agent-plugins
codex plugin add ask-debt-audit@agent-plugins
```

## License

MIT
