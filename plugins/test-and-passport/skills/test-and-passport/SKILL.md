---
name: test-and-passport
description: "Give every script, hook or routine you create or repair two companions: a regression test that the test suite really runs, and a short repair passport the weakest fixer can follow. Use for 'cover this with tests', 'document this script', 'we fixed this twice already', 'how will we notice when it breaks'."
---

# Test and passport

The script worked the day it was written. Months later it stops silently, and nobody remembers what it does, who calls it or how to fix it. This skill closes that gap before the part is released into daily use: **will we notice when it breaks, and can someone else repair it?**

It is not a check that the thing works right now. Do that first.

## When to use

Any of these: a new part was created; an old one was fixed; the same one is being fixed a second time; its behavior, a flag or an exit code changed.

## Steps

### 1. Find the boundaries of the part

Name the file and what it belongs to. Search for an existing test and passport and **update them** instead of writing a second copy.

If the part is dead (nothing references it and nobody has touched it for 30 days) and it is not being revived, do not cover it. Propose removing it and let the owner decide: deletion is not yours to do. A new part is always covered.

### 2. For a fix, write the failing check first

Reproduce the bug **on the current broken code**: the check must fail. If it does not fail, you have not understood the bug. Then fix the root cause and rerun until it passes. The check stays as a regression test.

Fixing the same part a second time means the first fix treated a symptom. Add a line to the passport under "what breaks most often" and ask which class of failure you are closing; neighbors probably have it too.

### 3. Write the test against ten classes

Put it where it travels with the part (a built-in `--selftest` flag) or in a separate test file when it needs heavy fixtures. Use fake data in a temporary folder, stub every outward send, and patch long timeouts instead of waiting for them.

Skipping a class is a decision you state, not an oversight:

1. **Happy path:** it does what it was written for.
2. **Second actor:** a parallel process loses nothing. Race with real processes.
3. **Repeat:** the same call twice creates no duplicate, verified on what was actually written.
4. **Garbage input:** empty, missing header, bad path, missing dependency.
5. **Loud refusal:** on refusal the exit code is non-zero and state did not change (compare size or hash).
6. **Exit codes:** every documented code is reproduced by a test.
7. **Encodings and paths:** BOM, CRLF, UTF-16, Windows and Unix paths, environment variables instead of one machine's paths.
8. **Visibility:** there is proof it ran: a log line or a counter.
9. **Zero result is not health:** an empty folder or no data raises an alarm, not a quiet green zero.
10. **Silent degradation:** a failed dependency or an undelivered message never ends in exit code 0.

### 4. Prove the suite runs it

List the tests the suite or CI collects and find yours in the list. A test nobody runs does not exist. If it is missing, fix the collection rule (folder not scanned, file name excluded, self-test not detected), not your memory.

### 5. Break the part on purpose

Remove a guard or restore the old line, run the test, confirm that the expected check turns red, then restore. If everything was green from the first attempt, you are probably testing the wrong thing.

### 6. Write the passport for the weakest fixer

Short, next to the project's other docs:

- **What it does:** one sentence, no jargon.
- **Input and output:** arguments, and what appears on disk or screen.
- **Who calls it:** jobs, prompts, other parts.
- **Depends on.**
- **What breaks most often:** from real failures, not imagined ones.
- **How to tell it broke:** exit codes, log lines, a missing heartbeat.
- **How to fix by hand:** exact commands, starting with the self-test.
- **Test:** path, number of checks, what they guard.
- **Limits:** what it does not do.

Update the passport in the same change as the behavior. Add each new failure and its cure. Start a repeat fix by reading it: if it describes old behavior, you are fixing from a lie. Append to shared indexes instead of regenerating them. Keep secrets out.

### 7. Report a number

Run the suite and report how many passed, how many failed and which ones.

- **PASS:** the test is in the suite, green, has been red at least once, and the passport is written.
- **PARTIAL:** name exactly what is missing.
- **FAIL:** the suite does not run the test, or the passport describes the wrong behavior.

## Example

Input: "The nightly export script produced an empty file again. Fix it."

Output:

```
reproduced: test_empty_source_is_an_error FAILED on current code (exit 0, 0 rows)
fixed: empty source now exits 2 and keeps yesterday's file; test passes
suite: 41 passed, 0 failed; the new test is in the collected list
red proof: removed the guard, the test failed; restored, it passed
passport: updated "what breaks most often" (second fix of this class) and exit code 2
verdict: PASS
```

## Checks before you say done

- The test appears in the suite's own list of collected tests.
- It failed at least once for the expected reason.
- The passport names who calls the part and how to fix it by hand.
- The report has counts, not "tests written".

## Failure modes

- **A test outside the suite:** nobody runs it.
- **Green from birth:** it may check nothing.
- **A second passport or test file:** copies drift apart.
- **A passport for the author:** if it needs the author to be understood, it failed.
- **One shared report file written by several machines or jobs:** they overwrite each other's results. Keep one report per writer and build the summary from them.
