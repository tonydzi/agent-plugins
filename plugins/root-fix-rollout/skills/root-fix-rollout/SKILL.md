---
name: root-fix-rollout
description: "Use when something that runs on several machines or environments broke and the fix has to reach all of them: prove the root cause, add a test that fails without the fix, roll out in stages and verify each target."
---

# Root fix with proven rollout

A fix applied on one machine, plus the hope that sync will carry it to the rest, is not a fix. The job is done when the root cause is proven and every target has evidence of the fix or is listed by name as behind.

## When to use

- A hook, scheduled job, sync, watcher, service or shared config stopped working or misbehaves.
- The same code or setup runs on more than one machine, container or environment.
- Someone says "fix the cause, everywhere, so it does not come back".

Not for: a freshly built thing that has never run, or a bug in someone else's project. If this is the third or later dated failure of the same class, or it involves data loss, security, money or a check that reports false results, do a full root-cause analysis first and come back at step 5.

## Steps

1. Look back. Search notes, logs and history for the same failure. Count how many times this class happened. Reuse what was already found.
2. Map the mechanism and claim it. Find what feeds it and what consumes it. If others may edit the same files, say which area you are changing.
3. Find the root, not the symptom. Name the assumption that broke and prove it with a log line or an experiment. Check visibility first (a silent log, a swallowed exception). Ask whether the thing ever worked: a counter with no successes means it was never passing. Look up a non-zero exit code in the source.
4. Fix it and write a test that fails on the broken version and passes on the fixed one. Run it both ways. Then try the fix on live data on your own machine and break it on purpose once. No pass, no rollout.
5. List the targets from the real inventory, not from memory. Mark each "needs it" or "not for me" with a reason (wrong OS, mechanism absent). An offline target is "not checked", not "fine".
6. Write the rollback before you start. Roll out in stages: one canary, then a machine with a different OS, then the rest. Use stages always for hooks, message paths, sync, watchers, autostart, authentication and system settings.
7. On every target, verify by reading the fact at the consumer: a marker, a hash, a value. "The script ran" is not verification. Silence from a machine is not success.
8. Report a table with target, applied, what was read, evidence. List the ones behind by name. Record the root cause in one line where the next search will find it.

## Forks

- Step 4 fails: one more attempt by a different method. If that fails too, stop, report what was checked, do not roll out.
- The canary fails: roll back by the written plan, stop and report. A new root cause means starting over.
- A target is unreachable: put the checked patch in the shared source and mark the target not verified.
- The fix would delete data, spend money or expose secrets: ask a human first.

## Example

Made-up case, for the shape only.

Input: "The nightly sync job is silent again. Fix the cause on all three machines."

Output:

```
Root: the job reads the config path from a shell variable that the scheduler
does not set. Proven by the scheduler log: "config: (empty)", exit 0.
Test: run with an empty environment. Old version exits 0 and copies nothing
(test fails). Fixed version exits 1 with a message, or copies (test passes).
Rollback: restore the previous job file.

target     applied  read at consumer                 evidence
laptop     yes      new file present at destination  hash matches (canary)
server     yes      new file present at destination  hash matches
old-box    no       not checked: offline             -

Verdict: partial. Behind: old-box.
```

## Checks before you say done

- The root cause is named and backed by a log or an experiment.
- The test was seen failing without the fix and passing with it.
- The canary was verified by a fact before anyone else got the change.
- Each target has one of: verified, not for me (reason), not checked (reason).
- You state what was checked, what was not and why. One target without evidence means the verdict is "partial".

## Failure modes

- Patching the symptom on the machine where it was noticed.
- Fixing a copy that nothing reads instead of the source of truth.
- Stopping at an explanation of the cause without changing anything.
- Counting exit code 0 as proof that the consumer got the result.
- Hardcoding the machine list, so a new machine is never updated.
- Reporting "all done" while one target was offline.
