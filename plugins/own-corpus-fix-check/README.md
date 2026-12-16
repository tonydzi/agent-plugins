# own-corpus-fix-check

Someone's pull request fixes a parser for logs, transcripts or data files, its tests are green, and nobody has run it on the thousands of real files you already have on disk. This skill makes a coding agent measure the fix on your own corpus before anyone says "looks good".

**The author tested on their samples. You have the corpus. Use it.**

## What the agent does

1. **Pins the target:** repository, base commit, pull request head commit, install command, one metric and which direction is better.
2. **Writes one small evaluate function** that takes a checked-out tree and a list of your files and returns counters only (parsed, failed, skipped), never file contents.
3. **Runs both trees on the same files,** first on a small sample to check the evaluate function, then on the full corpus, each tree in a fresh process.
4. **Builds a table:** metric per tree, ratio, and how many files improved, stayed the same or got worse.
5. **Proves the measurement is not vacuous:** the metric must actually move between the trees, and a deliberate break of the fix must move it back.
6. **Posts counters only** in the review, after a scan for secrets and private content.
7. **Pins the commit** so a later check can tell whether the fix survived in the main branch.

## When it helps

- A pull request changes how a library reads session transcripts, agent memory files, JSONL logs or any format you hold a large real sample of.
- The author shows a handful of fixtures and you hold the long tail.
- You want to know whether a release made reading your data worse.

Not for changes with no data input, or when your corpus does not contain the format the change touches.

## Example output

Illustrative values:

```
metric: files_parsed_ok (higher is better)   files: 1000
tree       value   ratio
base         941   0.941
pr           996   0.996
delta: improved 57 · same 941 · WORSE 2
negative control: fix reverted in pr tree -> 941 (moved back, measurement is live)
```

The two `WORSE` files are the review: their counters and line offsets, not their contents.

## Install

Claude Code:

```
/plugin marketplace add tonydzi/agent-plugins
/plugin install own-corpus-fix-check@agent-plugins
```

Any other agent: copy `skills/own-corpus-fix-check/SKILL.md` into its skills or rules folder. Instructions only, no scripts.

## License

MIT
