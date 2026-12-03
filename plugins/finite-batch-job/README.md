# finite-batch-job

Stops long list jobs from dying halfway through a heroic session: the agent turns hundreds or thousands of identical items into a small scheduled job that eats a few items per run and switches itself off when the list is empty.

The skill gives the agent a method, not a framework:

1. **Judge first: wide or deep.** A batch job only fits wide work (many interchangeable, mechanical items). Deep work (one hard design, a long article, a negotiation) is cut into nonsense by batching. Four signs for, four stop signs against, and an honest "not a batch job" counts as success.
2. **Name the consumer before building**: who reads the output, how you will see it is used, and where the final report goes.
3. **Collect the whole queue once** with a stable key per item, so reruns never chew the same items again.
4. **Four moves per run**: take N unclaimed items, do the work, mark each item ok / fail / skip, then record the run. The run record detects the end (switch the schedule off and report) and detects a stall (five empty runs in a row: report, but keep the schedule).
5. **Pitfalls with measured failures behind them**: progress journal in a synced folder, a green exit code that did no work, a batch that hands out the same items twice.

## Example

Input: "Pull transcripts for all 2,241 videos in my watch history, the platform bans bulk requests."

Output: verdict "batch job" (long list of identical items, mechanical, blocked by a platform limit), a queue of 2,241 rows keyed by `video_id`, a quota of 12 items per nightly run, an end date computed as `items / (quota x runs per night)`, a named consumer (the search index), and a schedule that disables itself when the queue reaches zero.

## Install

Claude Code:

```
/plugin marketplace add tonydzi/agent-plugins
/plugin install finite-batch-job@agent-plugins
```

Codex:

```
codex plugin marketplace add tonydzi/agent-plugins
codex plugin add finite-batch-job@agent-plugins
```

Other agents (Cursor, Gemini CLI and others): copy `skills/finite-batch-job/SKILL.md` into the agent's rules or skills folder.

## License

MIT
