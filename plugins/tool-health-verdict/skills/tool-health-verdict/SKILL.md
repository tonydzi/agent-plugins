---
name: tool-health-verdict
description: "Answer 'is X working?' with a measured GREEN, WARN or RED verdict instead of 'seems fine': two independent pieces of evidence, output age checked against the clock, numbers taken only from commands run now. Use for 'is the sync working', 'is this service alive', 'how often does it crash', 'which model is it running on'."
---

# Tool health verdict

"Is X working?" is the question an agent most often answers with a guess: the process is in the list, a file exists, the last run said exit 0. None of those prove that X is doing its job right now. This skill turns the question into a short measurement with a fixed answer format, so the person asking gets a verdict they can act on.

**A file on disk is not a working tool. A green exit code is not delivery.**

## When to use

- Someone asks "is X working?", "is it alive?", "how often does it crash?", "what is it connected through?", "which model or version is it on?" about one concrete tool: a sync service, a search index, a scheduled job, a background agent, a local server, a browser automation, an MCP server, a webhook.
- Before you write "it works" in any report about a tool you did not just build.

Not for:

- proving something you just built works (run its tests and a real end-to-end call instead);
- mapping a whole system and its dependencies before an infrastructure change;
- repairing something already known to be broken (go straight to the repair).

## Input and output

Input: the subject X, and the machine or environment if one is named.

Output: the answer block in "Answer format" below. Without that block the answer is not finished.

## Steps

1. **Name X and where it runs.** Write down the exact service, job or tool and the machine, container or environment. Take the list of machines or environments from the project's own inventory or config, not from memory.
2. **Look for an existing health check first.** Search the repository and its docs for a status command, health endpoint, monitoring script or dashboard for X (`grep -ri "health\|status" <dirs>`, the tool's own `status` subcommand, a `/health` route). If one exists, run it as documented. Do not copy its logic into your answer.
3. **No health check, or it failed or timed out: measure live.** Collect at least two pieces of evidence by different methods, for example "the process is alive" AND "its consumer received fresh output". See "Live measurement" below.
4. **Check every age against the clock.** Run `date -u` in the same session and compute how old each output, log line or heartbeat is. "The file exists" is not evidence; "the file was written 3 minutes ago" is.
5. **Give the verdict by rule, not by feel:**
   - **GREEN**: every piece of evidence is fresh and was seen at the consumer (where the output is actually used).
   - **WARN**: evidence is partial, stale, or covers less than 90% of what should be covered; or a check was cut off by a timeout.
   - **RED**: X is dead, returns an error, or its latest output is older than the deadline its consumer needs.
   - A machine you could not reach is **not checked**, which is neither GREEN nor RED.
6. **RED or WARN: name the next step.** Point to the repair procedure or command. If the fix is small, reversible and inside the current task, do it and report "before -> after" with numbers. If the same class of failure has come back for the third time, stop patching and look for the root cause.

## Live measurement

Goal: two independent pieces of evidence and at least one number. Pick what fits; you do not need all of them.

- **Process alive and for how long:** `pgrep -lf <name>`, `ps -o etime= -p <pid>`; on Windows `Get-Process <name>`.
- **Crash frequency:** count restarts or crash reports over N days from the system log or crash report folder (on macOS `log show --last 7d --predicate 'process == "<name>"' | grep -ci crash`, or the dated files in `~/Library/Logs/DiagnosticReports/`; on Linux `journalctl -u <unit> --since "7 days ago" | grep -ci "start\|fail"`). Report it as "N crashes in 7 days".
- **Output freshness:** `stat` or `ls -lt` on the latest artifact at the consumer, converted to an age in minutes.
- **Network or port:** `curl -sS -o /dev/null -w '%{http_code}' <url>`, `nc -z <host> <port>`.
- **Version and model:** `<tool> --version`, or the model field in the tool's most recent log or transcript.

If a live measurement worked and the same question keeps coming back, turn it into a reusable health check for the project.

## Answer format

```
X: <what was checked> · on <machine or environment>
Verdict: GREEN | WARN | RED
Numbers: <2-4 numbers from the commands: output age, crashes in 7 days, % coverage, error count>
Evidence: `<command>` -> exit <code>; `<command 2>` -> exit <code>
Not checked: <what and why> (empty means nothing was left out, not "forgot")
Next: <repair step, or "nothing">
```

## Example

Input: "Is the nightly export job working?"

Output:

```
X: nightly export job · on build server
Verdict: RED
Numbers: last export file 49 h old (deadline 24 h); scheduler shows 2 runs in 7 days, both exit 1
Evidence: `ls -lt exports/ | head -2` -> exit 0; `journalctl -u export.timer --since "7 days ago"` -> exit 0
Not checked: the downstream dashboard, no access from this machine
Next: read the job's last error log and fix the failing step, then confirm a fresh file appears
```

The job "exists" and its timer is enabled, and it is still RED: the consumer has not received anything in two days.

## Checks before you say done

- Every number in the answer came from a command run in this session, and ages were computed against `date -u`.
- There are at least two pieces of evidence gathered by different methods.
- The "Not checked" line is present.
- A check killed by a timeout is reported as WARN, never GREEN.
- An unreachable machine is reported as "not checked", not as RED or GREEN.
- RED and WARN each name a next step.

## Failure modes

- **"The process is running" reported as GREEN.** A live process can be stuck, idle or writing to nowhere. Always pair it with fresh output at the consumer.
- **"Exit 0" reported as delivery.** A job can exit 0 and deliver nothing for weeks. Look at what arrived, not at what the job said.
- **One evidence source that lies.** A single status flag or heartbeat can be stale or wrong. Two different methods catch that.
- **Ages read from a summary instead of the clock.** A timestamp you saw earlier in the conversation is not "now".
- **A timeout silently treated as "nothing found".** An empty result from a search that was cut off proves nothing.
- **Restarting things during a check.** This procedure only reads and measures; restarts and cleanups belong to the repair step, and deleting logs or caches is never part of a health check.
