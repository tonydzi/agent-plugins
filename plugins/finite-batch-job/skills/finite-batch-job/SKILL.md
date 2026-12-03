---
name: finite-batch-job
description: Use when a task is a long list of identical, mechanical items (hundreds or thousands) that hits rate limits, bans or needs a human only rarely. Judges wide vs deep work, then builds a scheduled job that processes a quota per run, logs every run and switches itself off when the queue is empty.
---

# Finite batch job: eat a long list a few items per run, then stop

A long list of identical items done in one heroic session usually dies halfway: the session runs out of context, the platform bans the burst, or the person has to babysit it for weeks. The same work done a dozen items per night needs nobody and does not get banned. Most schedulers only know jobs that run forever; this skill builds a job that has an end.

## When to use

- The user has a long list of interchangeable items: videos, chats, files, pages, records.
- The work keeps tripping over a live obstacle: rate limits, platform bans, a vendor quota, a night-only window, or the user's own time.
- The user says things like "do all of them", "retroactively for everything", "about ten a day".
- You notice yourself repeating the same mechanical step again and again in one session.

Do not use it for one hard thing (architecture, a long article, a negotiation). Size alone decides nothing.

## Steps

### 1. Judge: is this a batch job at all

Two kinds of "big" work:

| | what it is | sign | right tool |
|---|---|---|---|
| **Wide** | N identical pieces, N is large | "a list of 2,241 videos" | finite batch job |
| **Deep** | one hard thing | "design the architecture", "write the long read" | a normal session, or split into parallel sessions |

Signs for (need at least 2, the first is required):

1. A long list of same-shaped pieces (tens, hundreds, thousands). Piece 700 is processed exactly like piece 3.
2. Each piece is mechanical: code or a narrow call does it, not judgment or conversation.
3. The list does not end by itself: it keeps growing, or it is simply huge.
4. The work stumbles over a live obstacle: a person's attention, vendor limits, platform bans, night windows. This is the strongest sign, stronger than size.

Stop signs (any one means no batch job):

- **There is a deadline.** A batch job is slow on purpose (it sleeps between pieces to avoid bans). Deadline means a normal session.
- **Pieces depend on each other.** If piece 50 needs piece 49 in your head, it is deep work.
- **Each piece needs taste, judgment or talking to a person.** That is parallel human-reviewed sessions, not a drip.
- **The list is shorter than about 20.** One session finishes it; a pipeline for three nails is over-building.

Write the verdict in one explicit line:

- **batch job**, plus which signs matched;
- **endless job**, when the work has no end by nature (syncing, collecting new inbox items): a schedule without a quota and without self-shutdown;
- **not a batch job**, naming the stop sign and the right alternative. An honest "no" is a success of this skill, not a refusal.

### 2. Name the consumer before building

Answer in writing before the first command:

- who consumes the result (a search index, a dashboard, a database field, a named reader);
- how you will know it is consumed (a metric, not a hope);
- what happens when the job finishes and where the final report goes.

No answer means do not build it. A job whose output nobody reads is months of work into the bin.

### 3. Build the queue once

Collect every piece into a queue, one row per piece, with a **stable key** (`video_id`, `chat_id`, file path). The key must not change between rebuilds: a row number or anything recomputed on rebuild makes the job chew the same pieces forever.

Collect the whole backlog at once. It is the cheap part, and it gives an honest count and an honest end date. Picking up new items daily is a separate endless half (step 6).

A minimal store is one SQLite file with two tables:

```sql
CREATE TABLE items (key TEXT PRIMARY KEY, payload TEXT,
                    state TEXT DEFAULT 'todo',   -- todo | claimed | ok | fail | skip
                    attempts INTEGER DEFAULT 0);
CREATE TABLE runs  (ts TEXT, ok INTEGER, fail INTEGER, todo_left INTEGER);
```

### 4. Run the process by hand first

Before scheduling anything, run several full cycles by hand all the way to the consumer and show the result to the user. Until the user decides, the job exists only switched off.

### 5. Schedule it with a quota and an end date

Pick a quota per run and compute out loud: `pieces / (quota x runs per night) = days`. If that is more than a couple of months, raise the quota or tell the user the honest finish date and let them decide.

Record the scheduler task name with the job, so the job can switch that exact task off when it finishes. Without it the job cannot end and silently becomes endless.

### 6. Every run does exactly four moves

```
take N unclaimed pieces  ->  do the work  ->  mark each piece ok | fail | skip  ->  record the run
```

- **Take** returns N *different* pieces that are not claimed by anyone, and claims them in the same transaction.
- **Mark** bumps `attempts` on failure. A piece that failed 3 times leaves the queue as `fail`. Without this cap one broken link keeps the job alive forever.
- **Record the run** is the heart: it writes a row to `runs`, and
  - when `todo_left == 0`: mark the job done, disable the scheduler task, send the final report;
  - when 5 runs in a row processed zero pieces: mark the job blocked and report, but do **not** disable the task, because that is trouble, not a finish.
- The run script must fail honestly: if "take" returns something unexpected, exit non-zero and propagate the code through every wrapper.

If the list keeps growing, one run can do two halves: harvest only new items (endless half), then process a quota of the backlog (finite half). The finite half ends and switches itself off, the endless half stays. Tell the user this up front, so "the job finished but the task is still scheduled" does not look like a bug.

## Checks before you say done

- [ ] The verdict line exists and names the signs or the stop sign.
- [ ] The consumer, the consumption metric and the final-report destination are written down.
- [ ] Every queue row has a stable key; rebuilding the queue does not change keys.
- [ ] A test asks "take N" twice and gets 2N distinct, previously unclaimed keys. It fails on a build that hands out the same piece twice.
- [ ] One full cycle (take, work, mark, record) was run by hand and the `runs` table shows it.
- [ ] Progress is judged from the `runs` table and the consumer, not from the scheduler's exit code.
- [ ] The finish date was computed and told to the user.
- [ ] Any older job doing the same work is switched off.

## Failure modes

These come from real runs:

- **Progress journal inside a synced folder.** A predecessor job kept its journal in a folder under file sync: 453 runs over 19 days produced 39 rows. Sync kept overwriting the file, the job chewed the same first pieces for 19 days, and the logs cheerfully said "RUN DONE +3 ok". Keep the queue and the run log on local disk only.
- **Green exit code, no work.** The job's registry row disappeared, the worker swallowed its own error code and the wrapper did not propagate it: the scheduler reported success for three days while nothing was done. Check the `runs` table, not the exit code.
- **The batch hands out repeated pieces.** The first run took 12, every next run 1, and the run totals reached 21 while only 14 pieces were done: some hand-outs were repeats. That is the same signature that killed the predecessor job. Guard it with the distinct-keys test above.
- **Judging the job by its first night.** Look at the status after a day and compare the real pace with the promised one. A gap is a bug, not "it is just slow".
- **The old job is still alive.** Before starting a new job, check whether an earlier routine for the same work is still scheduled, and switch it off.
- **Irreversible pieces.** Batching does not remove approval gates. If each piece sends something outward, spends money or deletes data, the number of pieces does not make it safe: get the user's explicit approval for that action first.
