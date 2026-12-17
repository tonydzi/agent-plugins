# benchmark-writeup

You ran a benchmark, got a table, and the post you write a day later quotes numbers nobody can find in the results. This skill makes a coding agent publish measurements that a reader can check.

**No number goes into the text unless it can be found in a results file.**

## What the agent does

1. **Builds a method card from the files:** command, dataset, seed, metrics, versions of everything compared, and what was not tested.
2. **Writes in a fixed order:** the pain, the weakest point first, method, table, findings with a number each, what would refute them, how to rerun.
3. **Traces every number** in the text back to a result file with `grep`, and labels rounded or derived values.
4. **Scans the text and the raw logs for leaks** before anything is published.
5. **Publishes the source first** (article, script, raw results), checks the links resolve, then posts shorter mirrors that link back.

## When it helps

- A session ends with an "X versus Y" table and you want it to outlive the session.
- You are about to claim "A is faster than B" in public.
- Someone else's measurement needs to be written up without drifting from their data.

## Example output

Step 3 on a draft (illustrative):

```
NOT FOUND: 2.3    -> derived: median_ms B / median_ms A = 412 / 179; formula added to text
found:     0.81   (results-2025-05-01.json: engine_a.recall_at_10)
found:     0.78   (results-2025-05-01.json: engine_b.recall_at_10)
```

## Install

Claude Code:

```
/plugin marketplace add tonydzi/agent-plugins
/plugin install benchmark-writeup@agent-plugins
```

Codex:

```
codex plugin marketplace add tonydzi/agent-plugins
codex plugin add benchmark-writeup@agent-plugins
```

Instructions only: the plugin ships one markdown skill and runs no code of its own. The agent uses `grep`, `git` and your existing secret scanner.

## License

MIT
