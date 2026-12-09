---
name: scheduled-agent-cost-cut
description: "Cut the token cost of scheduled LLM agent jobs without breaking them: measure cost per run, then apply levers in a fixed order (split into a code pre-gate and a short model step, run less often, narrow the carried prefix, cheaper model last, hard call cap) and prove savings with the same instrument."
---

# scheduled-agent-cost-cut

Scheduled agent jobs (cron, CI schedules, app automations) quietly eat token budgets, and the first reflex is "switch to a cheaper model". That divides the bill. The real cost of a run is **turns times the carried prefix**: every turn re-reads the whole session context, including every connected tool schema. The levers that remove turns or shrink the prefix subtract from the bill, so they come first and the model comes last.

Source measurement: one job took 155M tokens in a single run; the carried prefix of a session with the full connector set was 110k to 134k tokens on every turn.

## When to use

- "Our scheduled agents cost too much", "audit the routines", "make the cron agents cheaper".
- Before creating or changing any job that wakes a model on a schedule.
- Not for: one interactive session that is expensive; that is a context-size problem, not a schedule problem.

## Steps

### 1. Measure per run, with code (zero tokens)

Build a table from your provider usage logs or session transcripts: job, runs in the window, tokens per run, tool calls per run, tool-server calls per run.

- Read the **per run** column, not the per window column. A cheap job that runs often looks expensive per window; fix the one where a single run is expensive.
- Separate one-shot seeds from real recurring jobs. In the source, all 13 entries flagged "split this" in one week were one-shot seeds; the real daily jobs cost 4M to 9M per run. A seed is not thinned or split; its only lever is a narrow prefix and a call cap.
- The cost table says nothing about value. Ask for value separately; otherwise you will make cheaper something that should be turned off. If your value data covers only part of the jobs, say "value not measured", not "no value".
- Join cost and value by a normalized job id. Two tools often name the same job differently, and a bad join produces a table of "no row" that looks like "no value anywhere".

### 2. Apply the levers in this order

**1) Split: code pre-gate plus a short model step** (for expensive runs). If the job's steps read "collect, filter, count, decide", the first three are code. The pre-gate returns exactly three outcomes:

| exit code | meaning | what the launcher does |
|---|---|---|
| `0` | CLEAN, nothing to do | stops before starting the model; no model even for a report |
| `10` | WAKE, with a list | the model handles only the named items; details in a state file |
| anything else | the pre-gate broke: UNKNOWN, not CLEAN | record the failure, one bounded alert per new failure, repeats deduplicated |

Move into code: step order, retries on known refusals (rate limits, auth errors), patience thresholds kept in a state file between runs, and noise filtering. In the source, 38 of 40 inbox messages a daily job woke the model for were automated noise. Keep in the model: replies to people, tone, disputed decisions. The pre-gate only reads and sorts; it sends nothing.

Judge wake-ups by **message type, not by words**. In the source, an inbox job woke 563 times against 72 skips, because a keyword like "error" in a receipt overrode the "this is a receipt" signal and any unfamiliar form meant WAKE. Known machine forms (acknowledgement, receipt, status, retry of a finished task) are decided by code; unfamiliar ones go to a digest, not to the model. Turn the new filter on only after a shadow period with zero false skips.

**2) Run less often.** Two runs a day instead of one halves the bill without touching logic. Check for schedule storms: two or three runs where the schedule has one slot is the scheduler catching up, not work.

Exception for watchdogs: before stretching the interval of a safety check, name the head start it gives the main path and the time in which the consumer would notice a loss. The new interval must stay below both. In the source, a backstop stretched from 4 hours to 8 hours with a 10 minute head start lost a message while the instrument said OK. A watchdog that uses no model is the last candidate for savings, not the first.

**3) Narrow the carried prefix.** A job that writes a file and posts one line does not need mail, calendar, drive and chat connectors loaded on every turn. In the source, 366 sessions in one day made zero tool-server calls and re-read 304M tokens of prefix. Run such jobs headless with only the tools they use.

**4) Cheaper model.** Only here. Technical jobs (deploys, sync, digests, watchdogs, inbox sorting) can move to the cheaper model. Text written in a person's own voice stays on the stronger model; make the groundwork around it cheaper instead. Verify the model switch from the transcript's recorded model field, not from what the job says about itself.

**4b) Call cap as a gate, not a sentence.** A "use at most 60 calls" line in the prompt was ignored in 38 prompts: real runs made 76 to 190 calls. Only a hook that counts calls per scheduled session and blocks everything except closing steps after the cap works. Pick the cap from data: healthy runs made 40 to 70 calls, so 40 would cut healthy runs mid-work and 180 would let the whole tail through; 80 was set just above the healthy range, with named higher caps for known heavy jobs, then ratcheted down.

**5) Retire.** A job with no consumer and no output is not made cheaper, it is turned off: disable it with a review date rather than deleting it.

### 3. Change one job first

Change one job, then one job on a different kind of host, then the rest. Name the rollback before the change (back up the job definition). Changing the whole fleet at once leaves you unable to tell which change broke it.

### 4. Prove the savings

Write two dates: the change date and the harvest date about a week later. On harvest, run the same instrument with the same window and compare **per run** for that job. Down: record the number. Not down: roll back instead of explaining. A favorable result needs a stronger check, not a weaker one.

When a job moves to another host, disable the source copy in the same pass. A note saying "do not run here" still starts a model session just to exit.

## Checks before you say done

- The pre-gate has tests for CLEAN, WAKE, a failing step and a known refusal, and the test turns red when you remove the `rc != 0` check from the pre-gate.
- The pre-gate ran once on live data before the job prompt was changed.
- The rollback was named before the change.
- Before and after per-run numbers come from the same instrument and window.
- No watchdog interval was stretched past its head start or its consumer's notice time.

## Failure modes

- **Instrument returns a picture, not data.** A tool truncated sender addresses to console width and the pre-gate judged domains from the stub. Use the source tool's JSON flag; check its `--help` before parsing its output.
- **Classifying by the shape of a string.** "Not a no-reply address, so a person" labeled a jewelry shop and a newsletter as company decision makers. Check against real data instead.
- **No-reply means nobody can answer.** Give it its own bucket: interview or offer wakes the model, the rest is quiet noise.
- **Pre-gate swallowing a failure.** A failed step is WAKE with a named reason; otherwise partial success is recorded as full success.
- **Cheaper model first.** Without backpressure it gives cheap garbage instead of expensive garbage.

## Example

Input: "Our daily inbox-triage agent costs too much."

Output (shape of the report; `<n>` stands for measured values):

```
Measured (7 days, per run): inbox-triage <n> tokens/run, <n> tool calls/run, 0 tool-server calls. Recurring job, not a seed.
Lever 1 (split): pre-gate script collects and sorts messages; exit 0 = nothing new, 10 = list of items needing a reply, other = failure alert.
Tests: CLEAN / WAKE / failed fetch / rate limit; red when the rc check is removed, green on the fix.
Lever 3 (prefix): job runs headless with only the file and message tools.
Rollback: previous job definition saved next to the new one.
Harvest date set; per-run comparison pending. Model unchanged.
```
