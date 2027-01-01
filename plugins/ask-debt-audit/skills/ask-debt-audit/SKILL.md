---
name: ask-debt-audit
description: "Use when an agent keeps asking for permission and you want a number for it: counts approval requests, the share that expired unanswered, groups them by class, and lists the ones the agent should have just done."
---

# Ask debt audit

An approval request that expired unanswered is not always "the human was busy". Often it means the agent asked where it did not need to. This skill counts that share, splits it by class and names the false questions one by one.

The audit only reads. It never changes the status of a request, never sends anything and never loosens an approval rule.

## When to use

- The human says "you ask me too much" and you need a number, not a feeling.
- Approval requests pile up and expire.
- You changed how the agent decides what to ask and want to see whether it helped.

## Steps

1. Find the record of requests: an approval database, a ticket queue, a chat export or session transcripts. Open it read-only. If there is no record, say so and stop. Start logging each request with date, text and status, and audit later.
2. Pick a window (30 days is a good default). Write the window and the measurement date on top of the report.
3. Count requests in the window, how many expired, and the percentage.
4. Give every request exactly one class, first match wins:
   - machine noise: a watchdog or job asks permission for its own work
   - money
   - login or two-factor code
   - physical action (a click on a system prompt, plugging something in)
   - publishing approval
   - decision
   - other
   Requests with a broken or empty date go into their own "no date" bucket. Do not drop them.
5. For each class show two numbers: its share of all requests, and its own expiry rate. The first shows what fills the queue, the second shows where the debt is.
6. Show the trend by week.
7. Flag false questions by name. Strong flag: the answer the agent offers describes its own work ("reply yes and I will look into it", "should I investigate?"). Soft flag: it asks leave for its own next step ("reply yes and I will run it").
8. Act on the result:
   - Re-test each flagged request: is this the human's decision, or my unfinished step? If mine, do it and do not ask again.
   - Noisy class: fix it in the code of the component that asks, not in the wording.
   - Money, login and physical actions stay with the human. Improve the packaging: ask for the action, not for permission, with the exact click path.
   - Changes to the approval mechanism itself need the human's explicit yes with the diff shown.
9. Save the totals with their window so the next audit has something to compare to.

## Reading the numbers

- A class that expires 70% of the time or more is broken by itself.
- Machine noise near the top of the share column means a component is generating questions about its own job.
- Zero flags is the only state you can call clean.

## Keeping the comparison honest

- A rolling window forgets. An old expired request drops out and the debt "falls" by itself. Report how many requests left the window since the last audit, and how many of them had expired.
- Do not compare different windows (7 days against 30). Mark the delta as not comparable.
- Pattern matching sorts by form. A request with two blockers lands in one class. Treat the counts as an estimate, not a verdict on a single request.

## Example

Made-up input, for the shape only:

```
date        status    text
03-02       expired   "Disk watchdog: reply yes to let me check the disk"
03-03       approved  "Pay the invoice? It cannot be reversed"
03-05       expired   "The build is red. Should I investigate?"
03-09       expired   "Type the two-factor code so the sync can log in"
```

Output:

```
Window: 30 days, measured 03-31. Requests: 4. Expired: 3 (75%).

class          share   expired
machine noise  25%     100%
money          25%       0%
login / 2FA    25%     100%
decision       25%     100%

By week (days of month): 1-7: 3 requests, 2 expired. 8-14: 1 request, 1 expired.

False questions (strong flag):
- 03-02 disk watchdog asks to do its own check
- 03-05 "should I investigate?" is the agent's own work

Next: do both without asking. Keep the code request with the human,
reword it as an action with the click path.
```

## Checks before you say done

- The report states the window, the date and the source it read.
- Class counts add up to the total, including "no date".
- Every flagged request is quoted, not summarized.
- The source record is unchanged.
- If there was an earlier audit, the delta says whether the windows match and what left the window.

## Failure modes

- No record of requests: do not reconstruct numbers from memory.
- Record schema changed: check the columns before counting. A silent zero looks like success.
- Saved totals are unreadable: keep the broken file aside and start a new one. Do not overwrite it.
- Debt fell but only because old items aged out: say that, not "autonomy improved".
- Using the audit to justify skipping approvals for money or other irreversible actions: the audit does not grant that.
