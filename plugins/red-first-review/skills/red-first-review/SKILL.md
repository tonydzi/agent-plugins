---
name: red-first-review
description: "Review a pull request by measuring which of its own guards its own test suite actually catches: break each guard in turn, rerun the suite, report survivors with a paste-ready test proven red for the right reason. Use for 'review this PR', 'is this change actually tested?', 'does this test do anything', 'mutation test this'."
---

# Red-first review

A test that has never been shown failing is a claim, not a check. This skill turns that claim into a measurement: break the thing the test is supposed to protect, and see whether anything goes red.

Applied to a pull request it answers one question a reviewer cannot answer by reading: **which of the guards this PR adds would survive being deleted?** Those are the ones that will regress next month without anyone noticing.

## When to use

- Reviewing a PR that adds a guard, a validation, a sanitiser, a redaction, a permission check: anything that says "no" on some paths.
- Someone claims a fix is covered by tests and you want that claim measured.
- You wrote a regression test yourself and want to prove it fails without the fix.
- Auditing a test file that has never failed in CI.

Not for pure refactors with no behavioural claim, docs, or dependency bumps.

## Steps

### 1. Read the whole files, not the diff

The diff shows what changed. The bug is usually in what did not. Open every touched source file end to end and look for **sibling call sites**: if the PR guards `delete`, does `rename` reach the same object? If it guards one endpoint, how many endpoints are there?

Write down the full list of places the PR's own reasoning applies to. That list, not the diff, is what you are about to measure.

### 2. Get the suite green before you touch anything

Check out the PR branch, install, run the tests it claims to affect. Turn off random test ordering (for pytest, `-p no:randomly`) so runs are comparable.

A red baseline makes everything after it unattributable. If the suite already fails, narrow the command until it is green, **and check the same failures on the base branch by name**. Reporting pre-existing failures as damage done by the PR is the fastest way to lose a maintainer's trust.

Confirm `git status` is clean before the first mutant, so every edit you make can be undone with `git checkout -- <file>`.

### 3. Prove your test command reaches the code

Break the file under review on purpose (for Python, append `raise RuntimeError("canary")` at module level) and rerun the same command. If the suite stays green, that command never imports the file, and every "covered" verdict you would produce is an artefact of some other test. Restore the file and stop until the command does reach it.

### 4. Neutralise each guard in turn, one at a time

For each site on your list:

1. Make one minimal edit that removes the guard and nothing else. For a call, rewrite `guard(x)` to `x`. For a branch, rewrite `if <condition>:` to `if False:` (or the equivalent that skips the refusal).
2. Check the mutant still parses or compiles (`python -m py_compile <file>`, `tsc --noEmit`, `go vet`, the project's build). A mutant that does not compile is `INVALID`, not covered.
3. Run the test command. For Python set `PYTHONDONTWRITEBYTECODE=1` or touch the file's mtime, so a cached bytecode file from the previous mutant is not replayed.
4. Record the row: mutant, `killed` or `SURVIVED`, and which test failed.
5. Restore with `git checkout -- <file>` and confirm `git diff` is empty before the next mutant.

Only `killed` and `SURVIVED` are results. A broken baseline, a canary that stayed green, or an invalid mutant means "undecidable": say so instead of scoring it.

### 5. Write the finding, one per survivor

A survivor is not "missing coverage" in the abstract. It is a specific sentence: *reverting this one line leaves the whole suite green.* Name the line and quote the row from your table.

Then supply the test. Not a description of a test: the code, using the project's existing fixtures and naming, so it can be pasted in.

### 6. Prove the new test is red for the right reason

Rerun the mutant series with your test added. Report all three parts:

1. The row for that mutant flips from `SURVIVED` to `killed`.
2. **Every other row stays exactly as it was.** A test that kills every mutant is not specific, it is just noisy.
3. The test passes on the PR as it stands.

### 7. Say what you did not check

Name the paths you never exercised: the UI, a live provider, an endpoint you skipped. Also list the hypotheses that came out clean: it tells the maintainer which doors are already closed.

### 8. Post it as a review, not a comment

```bash
gh pr review <N> -R <owner/repo> --comment --body-file review.md
```

`gh pr comment` writes to the issue thread and does not create a review object. Do not use `--approve` or `--request-changes` on a repository you do not maintain. If an agent produced the review, say so in the first line, and say whether a human read it before it was posted.

## Example

Input: a PR adds `redact_secrets()` at two endpoints and a root-path check in `store.py`; test command `pytest tests/unit -q -p no:randomly`.

Output table:

```
mutant                         verdict    killed by
redact at /run                 SURVIVED   nothing
redact at /run_stream          killed     test_run_stream_redacts_secret
root-path guard in store.py    killed     test_delete_refuses_root
```

Finding 1: removing the redaction at `/run` leaves the suite green. Proposed test `test_run_redacts_secret` (code attached). Rerun: the `/run` row flips to `killed`, the other two rows are unchanged, the new test passes on the PR branch.

## Checks before you say done

- The baseline was green, and any pre-existing failures were matched by name on the base branch.
- The canary edit turned the suite red.
- Every mutant compiled; none was scored from a syntax error.
- The working tree is clean after the last mutant (`git diff` empty).
- Each survivor has a pasted test, and the rerun shows its row flipped while every other row stayed the same.
- Findings are ranked, with one named as the one worth acting on.
- The review says what was not checked, and was posted with `gh pr review`.

## Failure modes

- **A syntactically broken mutant scored as covered.** Every test fails on a syntax error, which looks identical to perfect coverage.
- **Bytecode caching.** CPython validates a cached `.pyc` by source size and mtime in whole seconds; two mutants of the same length written in the same second can run identical bytecode, and a killed site gets scored as `SURVIVED`.
- **A mutant left behind.** Never mutate a file with uncommitted changes, and never move on without restoring it.
- **A test command that never imports the file,** so every verdict comes from some other test.
- **A test that kills everything.** It fails whenever anything changes and protects nothing in particular.
- **A known issue reported as a discovery.** Search the repository's open PRs and issues for the adjacent problem first and cite it if it exists.
- **Three findings with no order.** That is a list, not a review.
