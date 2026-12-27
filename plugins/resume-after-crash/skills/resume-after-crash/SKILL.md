---
name: resume-after-crash
description: Recover after an agent session crashed, froze or was closed mid-task. Check the clock, rebuild where the work stopped from durable records, ping what it depends on, and report the next step. Use when the user says they are back, asks what was in progress, or asks whether everything is still alive.
---

# Resume after a crash

After a crash the new session is empty. There is nothing left in context to summarize, so this is not an end-of-session retrospective. It is reconstruction from what reached the disk.

## When to use

- The previous session ended without a handoff: crash, reboot, closed window, lost connection.
- The user asks "where were we" about the task that was just interrupted, or whether things still run.

Do not use it to search for older work on some topic. That is a memory or history search.

## Steps

0. **Check the clock first.** Run `date`. Compare it with the timestamp of the last recorded activity and with any date your environment gives you. If they disagree, do not trust `date` alone: one machine in the source setup returned a date two weeks in the past, and a whole session stamped its notes with it. If more than a day has passed since the work stopped, treat every "not done yet" as stale and measure it again before fixing anything.

1. **Rebuild the last state from durable records.** Read, in this order, whatever exists:
   - a per-turn log, if your harness keeps one;
   - the tail of the previous session transcript (the last one or two exchanges);
   - `git status --short`, `git log --oneline -10`, and files modified recently in the working folder.

   Extract four things: what was asked last, which files were touched, which decisions were made, what the next step was. An empty first source is not "no data": go to the next one. After a long break, widen from the last turn to the whole day or week: commits and decisions also happen between sessions.

   Check that you are in the project's usual folder. A session started elsewhere may load the wrong memory and rules.

2. **Ping what the work depends on.** One cheap read-only check per dependency: services, scheduled jobs, file sync, tool connections. Test tool connections from inside the current session. Starting a second client with the same credentials can log the account out.

   If a check comes back red and itself prints the command that fixes it, and that command is reversible (move to quarantine, reindex, restart a service), run it now and say so. Do not run it, and report instead, when it deletes permanently, spends money, touches another machine, or no command is given.

3. **Load the history.** Put the previous conversation into one file in the project, for example `recovery-seed.md`, so a fresh session can read all of it. If copying to the clipboard fails, give the file path.

4. **Report one card** in this shape:

```
Clock: matches the last record | DISAGREES: date=<X>, actual <Y>, premises rechecked
Folder: usual | DIFFERENT: <where> vs <expected>
Where we were: <task, last file or decision, next step>
Health: <dependency>: ok / warning / red (one line)
History: <path to the seed file>
Next: <the next step>
```

### Example

Input: `I'm back, the machine rebooted. Where were we?`

Output:

```
Clock: matches the last record
Folder: usual
Where we were: moving the export job to the new schema; last edit export/map.py; next step was running the tests
Health: database: ok; scheduler: red, job paused since the reboot (resume command not printed, left as is)
History: ./recovery-seed.md
Next: run the export tests, then re-enable the job
```

## Checks before you say done

- The clock was compared with a second source.
- Every claim about "where we were" points to a log line, a transcript tail or git output.
- Every health mark comes from a command run now, not from the old session's memory.
- If the interrupted step could have sent, posted or paid something, you looked at the destination before repeating it.

## Failure modes

- **Trusting `date`.** Notes and tasks get dated in the past.
- **Declaring "nothing was saved"** after looking in one place.
- **Fixing an expired problem.** The item was closed by someone else in the meantime; measure first.
- **Walking past a red check that names its own reversible fix.** Each session assumes another one will run it.
- **Turning recovery into repair.** Beyond those named reversible fixes, this routine only reads and writes the seed file.
