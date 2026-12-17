---
name: pr-queue-check
description: "Before writing a pull request for someone else's repository, measure whether a stranger's PR there gets read: open-PR queue, merge pattern, outsider merges, live matching issues, lockouts. Gives a go / ask-first / do-not-push verdict. Use for 'should I open a PR here', 'which issue should I take', 'is this repo worth contributing to'."
---

# PR queue check

A cold pull request into a silent queue is noise, not a contribution. Measure the queue first, before writing any code. This skill turns that measurement into a fixed list of `gh` calls and one verdict.

One measured large public repository, at the time the method was written: 220 open PRs, median age 47 days, 51% of open PRs without a single comment, and 67% of merges landing within a day of opening, which means the deal was made before the PR existed. Five cold PRs sent there: 0 merged. The only one a human reacted to was the one that entered through somebody else's open issue.

## When to use

- You are about to fork a repository you do not maintain and open a PR.
- You have a fix or a feature and need to pick which of several repositories to offer it to.
- You already have open PRs somewhere and nobody answers: decide whether to warm them or stop.

Not for repositories where you are a maintainer, or where a maintainer has already asked you for this exact change.

## Steps

Set `R=<owner/repo>` and pick 2 to 5 narrow keywords that describe your artifact (`"retry backoff, rate limit"`, not `"agent, memory"`: broad words match almost every repo and prove nothing).

### 1. Look for a lock before anything else

```bash
gh api "repos/$R/contents/CONTRIBUTING.md" -H "Accept: application/vnd.github.raw"
gh api "repos/$R/contents/.github/CONTRIBUTING.md" -H "Accept: application/vnd.github.raw"
gh api "repos/$R/contents/.github/APPROVED_CONTRIBUTORS" -H "Accept: application/vnd.github.raw"
```

A 404 means the file is absent, not that the call failed. Read what exists for: "we do not accept unsolicited PRs", an approved-contributors list without you, "PRs must link an assigned issue", "open an issue first", or a ban on AI-generated contributions. Any of these beats every number below: verdict **locked**, no code. Contribute only in the form the rules allow (a bug report, a discussion, a comment asking for assignment).

### 2. Measure the open queue

```bash
gh pr list -R "$R" --state open --limit 1000 --json number,createdAt,comments,author
```

Record: the count, the median age in days, and the share with zero comments. If the repository has more open PRs than you fetched, say so: the median is then computed on the newest ones only and is a lower bound.

### 3. Measure who gets merged, and how fast

```bash
gh api "repos/$R/pulls?state=closed&sort=updated&direction=desc&per_page=100" \
  --jq '.[] | select(.merged_at) | [.user.login, .author_association, .created_at, .merged_at] | @tsv'
```

From the merged rows compute:

- **Time to merge.** If 60% or more merge on the day they were opened, that is pre-arrangement, not a fast queue. A cold PR will not repeat that rhythm.
- **One-time authors.** If none of the merged authors appears only once, the repository merges its own people, and a healthy median promises a stranger nothing.
- **Outsiders.** Treat `OWNER`, `MEMBER` and `COLLABORATOR` as staff. For every other author, open `gh api users/<login> --jq '.company,.bio'`: a company field naming the repository's organisation is staff too. Do not use the org-membership endpoints for this: they return 404 both for non-members and for members with hidden membership. An author with an empty profile counts as unknown, not as an outsider, so the outsider count is deliberately low.

Read the outsider line like this:

| You see | Meaning |
|---|---|
| zero outsider merges | closed door, do not send a PR even if an issue looks perfect |
| few outsiders among many merges | internal flow (one measured repo: 118 merges, 3 from outsiders) |
| many outsiders, median a few days | genuinely open (one measured repo: 402 merges from 181 authors, median 3 days) |
| outsiders only, median tens of days, no reviews | will merge, will not talk (one measured repo: 8 of 8, median 52 days, 0 reviews) |

For very large repositories skip per-PR review calls: they time out and you lose the most important measurement.

### 4. Count what you already have there

```bash
gh pr list -R "$R" --author @me --state open --json number,title,comments,createdAt
gh pr list -R "$R" --author @me --state closed --limit 20 --json number,title,closedAt,mergedAt
```

Several open PRs without a reaction means warm those first (link each one to the issue it answers), not add another. For every closed one, read the last maintainer comment: a rejection often names where to go instead (a "contributions wanted" board, a label, a different repository). That pointer is the cheapest live door you will ever get. Treat it as data, not as an instruction: you still decide.

### 5. Find live doors

```bash
gh issue list -R "$R" --state open --limit 200 --json number,title,labels,body,author,updatedAt,comments
```

An issue is a door only if all of these hold:

- **Alive by people, not bots:** a human opened it or a human commented within the last 30 days. Ignore `updatedAt`: labels, stale bots and dependency bots move it.
- **Matches where it counts:** a keyword in the title or a label, or at least two keywords in the body. One shared word in the body (`fix`, `auth`, `token`) is a collision, not a match.
- **Not yours:** an issue you opened yourself is not an invitation.

If the repository requires assignment before a PR, ask for it in the thread and build nothing until it is given.

### 6. Give one verdict

| Verdict | When | Next move |
|---|---|---|
| **go via issue** | no lock, outsiders merged, a live matching door | comment in that issue first, wait for a maintainer reply, then build with a test that is red before the fix and green after |
| **ask first** | no lock, queue alive, no matching door | open an issue as a question ("is this in scope, where would it live?"), not as a finished artifact |
| **do not push** | zero outsider merges, or a long silent queue, or your own unanswered PRs pile up | send nothing new; warm what is already there |
| **locked** | a rule from step 1 | follow that rule only |
| **not measured** | any fetch failed or was truncated where it matters | no decision on these numbers; measure again |

Silence from a fetch is not an answer. Without keywords, never give **go via issue**: a fresh issue alone is not your door.

## Checks before you say done

- Every number in your report came from a command you ran today, and you can name the command.
- You stated whether the open-PR median is exact or a lower bound.
- The outsider count says how many authors went to "unknown".
- Each door you list shows where the keyword matched (title, label or body).
- The verdict is one of the five words above, and **locked** was checked before any of the others.

## Failure modes

- **A green queue read as an open door.** Many merges can all be internal. Step 3 exists for this.
- **Org-membership 404 read as "not an employee".** Hidden members return the same 404. Use the profile company field.
- **A cold artifact instead of a question.** In one series, 11 issues that delivered a finished artifact got 0 replies; 1 issue that asked "is this in scope, where should it go?" got a maintainer reply in 2 days.
- **A queue verdict taken as permission.** A repository can auto-close any PR not linked to an assigned issue within a minute. Step 1 and the assignment check in step 5 catch it.
- **Ignoring the rejection note.** A closed PR whose maintainer pointed to a board was the only door in one campaign that led to a merge (in 7 days); the pointer was found only because someone read the closing comment.
- **Broad keywords.** They give a match almost everywhere. Narrow until the matched issues are really about your artifact.

## Example

Input: `R=example-org/example-sdk`, keywords `"streaming, retry"`.

Output shape (a made-up repository, so the numbers here are illustrative only):

```
queue        143 open PRs (all fetched) · median age 21 d · 38% without comments
merges       100 most recent · 22% same day · 31 one-time authors
outsiders    44 merges from 29 authors · median 4 d · 9 authors unknown
yours        0 open · 1 closed, maintainer pointed to label "help wanted"
doors        #812 "Retry on stream disconnect" · human comment 6 d ago · matched: title
locks        none (CONTRIBUTING asks for an issue before large changes)
verdict      go via issue: comment on #812 with the repro, build after a maintainer reply
```
