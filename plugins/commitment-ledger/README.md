# commitment-ledger

Stops promises from calls, chats and meetings from evaporating: the agent records each one with the exact quote, the source, whose promise it is and a review date, then sweeps the overdue ones.

The skill gives the agent a method, not a tool:

1. **Capture at the moment it is heard**: verbatim quote, source link, side (ours or theirs), action, a deadline only if a person named one. No quote and no source means the item does not enter the ledger.
2. **Default review dates**: our promises are looked at after 1 day, theirs after 3 days, unless the quote says otherwise.
3. **Batch mode for screenshots and notes**: every input gets an outcome (read, empty, error, missing), and the counts must add up to the total, so unreadable inputs never hide as "no promises".
4. **Overdue sweep**: their promise gets one polite reminder in the original channel; our own promise gets kept or honestly renegotiated; closing requires evidence.
5. **Failure modes** from real data, such as default dates treated as deadlines and an extractor model getting the side wrong.

## Example

Input: a call transcript with "I'll send you the pricing deck by Friday" and "Sure, I can intro you to their platform team."

Output: two ledger rows, one `theirs` with a Friday deadline and one `ours` with a next-day review date, both linked to the transcript. When the deck is late, one reminder goes out in the same chat, and no second one.

## Install

Claude Code:

```
/plugin marketplace add tonydzi/agent-plugins
/plugin install commitment-ledger@agent-plugins
```

Codex:

```
codex plugin marketplace add tonydzi/agent-plugins
codex plugin add commitment-ledger@agent-plugins
```

Other agents (Cursor, Gemini CLI and others): copy `skills/commitment-ledger/SKILL.md` into the agent's rules or skills folder.

## License

MIT
