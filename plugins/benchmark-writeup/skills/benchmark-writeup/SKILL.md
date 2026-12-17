---
name: benchmark-writeup
description: "Turn a finished benchmark, eval or X-versus-Y comparison into a public write-up that a reader can check: a method card built from the result files, every number traced back to a file by grep, the weakest point first, what was not tested, and raw files to rerun. Use for 'write up this benchmark', 'publish the eval', 'turn these results into a post'."
---

# Benchmark write-up

A comparison that lives only in a terminal or a chat is lost the day the session closes, and a comparison published without its method is an opinion. This skill turns a finished measurement into a write-up where every number can be traced to a file and every claim to a method.

The rule it enforces: **no number goes into the text unless it can be found in a results file.**

## When to use

- A session ends with a table "X versus Y" whose numbers came from a script: engines, models, embedders, prompts, library versions, your tool against someone else's.
- Someone else ran the measurement and you are asked to publish it.
- You are about to post "A is faster than B" and want it to survive a reader who checks.

Not for running the measurement itself (that is the benchmark script's job), and not for reformatting an already written article for different social networks.

## Steps

### 1. Build the method card from files, not memory

Open the measurement folder: the script, the `results-*` files (JSON, CSV, Markdown), the logs. Write a card with:

- the script and the exact command that produced the results;
- the dataset or corpus: size, source, seed, how it was split;
- the queries or tasks, and where the gold answers came from;
- the metrics and how each one is computed;
- host, OS, hardware, and versions of every engine or model compared (from the install logs or `pip show`, `npm ls`, `--version`);
- what was **not** tested.

Only numbers from result files go on the card. Mark every rounded number as rounded. The card becomes the "Method" section and the reviewer's checklist.

If there are no result files, only numbers remembered from a conversation: rerun the script, or label the text an estimate, not a measurement. If the script cannot be rerun, stop: there is no write-up without the instrument.

### 2. Write the text in this order

1. **The pain** in one or two sentences: why anyone would care about this comparison.
2. **The weakest point first:** the main limitation of the measurement, before the results, not in a footnote.
3. **Method:** the card from step 1.
4. **The table.**
5. **Three to five findings,** each with the number from the table that supports it.
6. **What was not tested, and what result would refute the findings.**
7. **Run it yourself:** links to the script, the raw results and the exact command.

One idea per paragraph. "A is better than B" without a number and a method next to it is not allowed.

### 3. Trace every number

Extract every number from the text and search for it in the result files:

```bash
grep -oE '[0-9]+([.,][0-9]+)?%?' article.md | sort -u > numbers.txt
while read -r n; do grep -rqF -- "$n" results/ || echo "NOT FOUND: $n"; done < numbers.txt
```

Every `NOT FOUND` is either a rounding you must label, a derived value you must show how to compute, or an error you must fix. Dates, version numbers and section numbers are allowed to fail this check; say which ones they are.

### 4. Leak check before publishing

Search the text and the attached raw files for secrets, API keys, tokens, private paths, personal names, e-mail addresses and internal host names. Use the repository's own secret scanner if it has one (for example `gitleaks detect` or `trufflehog filesystem`), plus a plain `grep` for the names you know are private. Raw logs leak more than prose does.

### 5. Publish the source first, mirrors second

Put the article, the script and the raw results in one public place first (a Git repository is a good default: the commit is the timestamp). Check that the published files are reachable (an HTTP 200 on the raw URL) and match the local copies. Only then post shorter versions elsewhere, each linking back to that source.

## Checks before you say done

- Every number in the text is found in a result file, or is labelled as rounded, derived (with the formula) or non-data (date, version).
- The method card names the command, the dataset, the versions and what was not tested.
- The weakest point appears before the results.
- The script and raw results are published and reachable at the links in the text.
- The leak check ran on the text and on every attached raw file, and you can name the command.

## Failure modes

- **Numbers from memory.** A figure quoted in chat drifts by the time it reaches the article. Step 3 catches it.
- **The limitation in a footnote.** Readers who find it themselves stop trusting the rest. Put it first.
- **Unpinned versions.** "Engine B" without a version is a different engine next month; the comparison cannot be rerun.
- **Raw logs published unread.** Logs carry paths, host names and sometimes tokens. Scan them, not only the article.
- **Mirrors before the source.** A short post pointing to a page that does not exist yet loses the reader for good.
- **"Better" without a metric.** Say which metric, on which data, by how much.

## Example

Input: a folder with `bench.py`, `results-2025-05-01.json` and `install.log`; a draft that says "Engine A answers 2.3x faster than Engine B, recall@10 0.81 versus 0.78".

Output of step 3 on that draft (illustrative):

```
NOT FOUND: 2.3    -> derived: median_ms B / median_ms A = 412 / 179; formula added to text
found:     0.81   (results-2025-05-01.json: engine_a.recall_at_10)
found:     0.78   (results-2025-05-01.json: engine_b.recall_at_10)
```

And the opening of the text after step 2:

```
Weakest point first: one corpus, one machine, warm cache only.
Method: bench.py, 10k documents, seed 7, Engine A 1.4.2, Engine B 0.9.0 (install.log).
```
