# pr-reviewer-replies

Your pull request in someone else's repository dies from silence or from noise, and an agent left alone usually does one of the two; this skill keeps it between them.

**Silence in a live thread is a failure. A fourth unanswered comment is also a failure.**

## What the agent does

1. **Builds the queue from the live API,** not a cached digest, and reads the real last comment (the issue comments endpoint ignores `sort`, so `.[-1]` lies on long threads).
2. **Classifies the last speaker:** a human, a plain bot, a blocking AI review bot, a stale bot (a substantive reply is the cure), an intake bot (fix the PR body or label, not the thread), or a generated account (do not answer it in a maintainer's thread).
3. **Skips threads that are not addressed to you** and conversations the other person already closed.
4. **Checks whose PR it is:** author (make the change) or reviewer (verify the proof).
5. **Counts your own unanswered comments:** 0 reply with the fix; 1 only with new value after 7 days; 2 or more close with thanks or stay silent.
6. **Reads inline comments and `pulls/N/reviews`,** does exactly what was asked, pushes, waits for CI, then replies.
7. **Checks every number** before it goes into someone else's thread, and **reads each posted reply back** by id, comparing content rather than length.
8. **Handles the special cases:** a closed PR (take the pointer, do not reopen), a rebase ban (merge main instead), a CLA failure caused by an AI co-author trailer, a REST rate limit (GraphQL has its own budget).

## When it helps

- You or your agent contribute to open source and lose track of review threads.
- A stale bot threatens to close a PR in N days.
- A maintainer asks what you tested and the answer is in your own PR body.

## Example output

```
1. DEBT (20 h, human, inline): removed the comment, pushed abc1234, CI green after 6 min.
   Reply: "Done, removed in abc1234."
2. DEBT (stale bot, close in 7 days per stale.yml): reply listing the two addressed review points,
   noting that the tests run in CI without secrets, offering to rebase.
3. NOT A DEBT: last reply is not addressed to us; no new value to add. Silent.
Silence counter on 1 and 2 before posting: 0. Bodies read back from the server: identical.
```

## Install

Claude Code:

```
/plugin marketplace add tonydzi/agent-plugins
/plugin install pr-reviewer-replies@agent-plugins
```

Codex:

```
codex plugin marketplace add tonydzi/agent-plugins
codex plugin add pr-reviewer-replies@agent-plugins
```

Instructions only: the plugin ships one markdown skill and runs no code of its own. The agent uses `git` and `gh`.

## License

MIT
