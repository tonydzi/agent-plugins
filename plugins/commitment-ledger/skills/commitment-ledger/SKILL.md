---
name: commitment-ledger
description: Use when promises are made in calls, chats, comments or meeting notes and nobody tracks them. Captures each promise with a verbatim quote, a source link, whose promise it is and a review date, then runs an overdue sweep that nudges once or closes with evidence.
---

# Commitment ledger: every promise gets a quote, an owner and a date

A promise that is not written down is just politeness. Written down with a source and a date it becomes something you can collect: their promises get one polite reminder, your own promises get kept or honestly renegotiated instead of silently forgotten.

## When to use

- After a call, a meeting transcript, a chat thread or a comment thread where someone said "I will send", "let's talk next week", "I'll intro you".
- The user asks "who owes us what", "what did I promise", "which promises are overdue".
- You are writing a follow-up message and it should list what each side promised.
- A batch of screenshots or notes needs to be turned into a list of commitments.

Do not use it for ordinary task planning inside one project, or for contracts and money obligations (see Failure modes).

## Steps

### 1. Capture: one entry per promise, at the moment it is heard

Keep one plain store: a Markdown file, a folder of task files, or a table. Each entry has these fields:

| field | rule |
|---|---|
| `quote` | the exact words from the source, not a paraphrase |
| `source` | a link or path to the post, thread, transcript or screenshot |
| `side` | `ours` (the user or their agent promised) or `theirs` (with the other person's name) |
| `action` | what was promised, separate from the deadline |
| `due` | the deadline only if a person named one; otherwise empty |
| `review_after` | the date to look at it again |
| `state` | `open`, `done`, `renegotiated` or `dropped` |
| `evidence` | filled only when closing: the link or fact that proves it happened |

Default `review_after` when no deadline was named: **ours +1 day, theirs +3 days** from the date the promise was made. Short markers in the quote ("tomorrow", "in a week") override the default.

**Fail closed:** an item without a quote and a source is marked "unconfirmed" and does not enter the ledger.

### 2. Batch capture from many screenshots or notes

When the input is a batch (for example all screenshots from a week), build a reviewed list first, not a pile of tasks:

1. Count every input item and give each one an outcome: text read, empty, error, missing. The list is complete only when those four numbers add up to the total. Report empty, error and missing counts out loud; never turn them into a silent zero.
2. For each found promise write the exact quote, the side, the action, the due date (empty if not named), the source, and a proof status: `exact` or `needs-review`.
3. Do not copy amounts, bank details, phone numbers or the full raw text into the list.
4. Only after a human or an independent reviewer checks the list, create entries as in step 1. If that would create 10 or more entries at once, say the number first and get the user's confirmation.

### 3. Sweep: review open promises

Start with the overdue ones. For each open entry decide one next move:

- **Theirs, overdue:** one polite reminder in the same channel where the promise was made, in that channel's tone. Do not send a second nudge on your own; after one reminder the ball stays with them.
- **Ours, overdue:** keep it now, or honestly renegotiate the date with the other person. Silence is not an option.
- **Done:** set `state: done` and fill `evidence` with a link or a fact. "I think I did it" does not close an entry.

If the sweep has more than 3 open items, show them as a table or a small dashboard instead of a paragraph.

### 4. Extracting promises from transcripts with an LLM

If promises are pulled out of transcripts automatically, treat the model's guess of `side` as a hint, not a fact. Before reminding anyone, compare it with the verbatim quote.

## Example

Input (call transcript excerpt, call held on March 3):

> "I'll send you the pricing deck by Friday." ... "Sure, I can intro you to their platform team."

Output:

| quote | side | action | due | review_after | state |
|---|---|---|---|---|---|
| "I'll send you the pricing deck by Friday." | theirs (the vendor) | send pricing deck | Mar 7 | Mar 7 | open |
| "Sure, I can intro you to their platform team." | ours | intro to platform team | | Mar 4 | open |

Both rows carry `source: transcript of Mar 3 call`. On March 8 the sweep shows the deck as overdue: one reminder goes out in the same chat, nothing more.

## Checks before you say done

- [ ] Every entry has a verbatim quote and a working source link or path.
- [ ] `side` is set for every entry, and model-inferred sides were checked against the quote.
- [ ] `due` is empty where no person named a deadline; nothing was guessed.
- [ ] Every `done` entry has `evidence`.
- [ ] For a batch: read + empty + error + missing equals the total number of inputs, and the counts are reported.
- [ ] No reminder was sent twice for the same promise.

## Failure modes

- **Treating default dates as deadlines.** In the source data, 82% of promises had no deadline named by a person, so most review dates come from defaults. A default date means "time to look", not a legal deadline. Do not scold anyone with it.
- **A pile of overdue items.** Defaults produce many "overdue" items fast: one 90-day sweep in the source data found 301 overdue promises, 132 of them our own. Start every sweep with your own overdue items; that is where reputation leaks.
- **Wrong side.** An extractor model writes who promised what, and it gets the side wrong sometimes. Reminding someone about your own promise is worse than no reminder.
- **Paraphrased promises.** A paraphrase drifts ("I'll try to send" becomes "will send"). Keep the exact quote.
- **A silent zero in batch mode.** Unreadable screenshots counted as "no promises" hide real commitments. Report them as unknown.
- **Money, legal or contract promises.** Capture them, but do not send reminders or renegotiate on your own: hand them to the user.
- **Duplicate registries.** If promises already live in a CRM or a task tracker, add the fields there and link to it instead of starting a second list.
