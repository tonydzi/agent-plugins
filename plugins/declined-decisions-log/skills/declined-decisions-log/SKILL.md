---
name: declined-decisions-log
description: "Keep and consult a register of declined or deferred proposals: what, why, and when to revisit. Use when asked 'did we already reject this?', before proposing a new tool or process change, and right after a person turns a proposal down or postpones it."
---

# Declined decisions log

Agents forget refusals. A new session proposes the same thing, the person explains the same reason, and trust drops. One short register, read before proposing and written after a "no", stops that.

## When to use

- Someone asks "did we already reject this?" or "what have we turned down?"
- You are about to propose a tool, a refactor, a process change or a new service in a project with history.
- A person has just declined or postponed a proposal, yours or anyone's.

Not for: decisions that were accepted (those belong in your decision records or docs).

## The register

One Markdown file in the project, for example `docs/declined-decisions.md`. Use one canonical copy; if copies exist, say which one you read. Each entry:

```
## 2026-03-14: Move the job queue to a hosted service
Why: adds a paid dependency for a queue that holds a few items a day
Revisit if: the queue stops fitting on one machine
Status: declined
```

`Status` is `declined` or `deferred`. Entries captured automatically (by a scheduled scan of session logs, for example) go under a separate heading `Auto-captured` and stay there until a person confirms them.

## Steps

**Before proposing or when asked:**

1. Find the register and read it. No register: say there is none, which is different from "never rejected".
2. For a specific topic, search it (`grep -i -n -A3 "<topic or synonym>" docs/declined-decisions.md`). Try more than one wording.
3. Without a topic, give a short summary: how many entries, the latest ones, and what waits under `Auto-captured`.
4. If the idea you are about to propose is there, say so first: "This was declined on <date>: <reason>. Come back if <condition>." Propose it only if the condition is now true, and show why.

**After a refusal:**

5. Add an entry with what, why in the person's own terms, and the revisit condition. If no reason or condition was given, write `not stated`; do not invent one.

**If a scheduled scan feeds the register:**

6. Check that the scan is still running: its last-success marker must be fresh (for a nightly scan, not older than 2 days). A scan switched off silently looks exactly like "nothing was rejected". Report a stale marker in one line.

Looking up is read-only. Only steps 5 and a scan run that the person asked for write anything.

## Example

Input: "Let's add a caching layer in front of the search, have we talked about this?"

Output:

```
Yes. Declined on 2026-02-02: "results must reflect edits immediately, a cache breaks that".
Revisit if: search latency becomes a complaint.
I have not seen such a complaint here, so I am not proposing it. Do you have one?
```

## Checks before you say done

- You opened the register in this session instead of answering from memory of the conversation.
- The date, reason and condition you quote match the entry word for word.
- "Not found" names the file searched and the words tried.
- A new entry has all four fields, with `not stated` where nothing was said.

## Failure modes

- **"Not in the register" read as "never discussed".** The register only holds what someone wrote down. Say which file you searched.
- **A silent scanner.** The automatic capture stops and nobody notices because an empty result looks normal.
- **An invented reason.** A plausible "why" written by the agent is worse than `not stated`, because later sessions will trust it.
- **Deferred treated as forbidden.** An entry is a condition, not a ban: when the condition comes true, raise it again and say what changed.
- **Two registers.** Copies drift apart; keep one and link to it.
