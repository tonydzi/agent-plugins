---
name: pr-reviewer-replies
description: "Reply to reviewers on your pull request in someone else's repository without losing the thread: find who really spoke last (human, stale bot, intake bot, synthetic account), read inline comments, fix in code before replying, count your own unanswered comments, and verify what was posted. Use for 'answer the reviewers', 'review debt', 'the ball is in our court'."
---

# PR reviewer replies

A maintainer who left a review on your pull request has already spent their time on you. That thread closes from silence, not from disagreement, and it also closes from noise. This skill keeps an agent between the two: answer every real request quickly, with a fix rather than words, and stay quiet where a reply would only be a bump.

**Silence in a live thread is a failure. A fourth unanswered comment is also a failure.**

## When to use

- You (or your agent) have open pull requests or issues in other people's repositories and someone replied.
- A bot says the PR is stale and will be closed, or flags a missing linked issue, label or checklist item.
- A maintainer asked a question about what you tested.
- A PR was closed and you want to know what to do next.

Not for reviewing other people's PRs from scratch, and not for writing the PR in the first place.

## Steps

### 1. Build the queue from facts, not from a snapshot

List the threads where you are involved and were updated in the last day:

```bash
gh api -X GET search/issues -f q='involves:<your-login> is:open updated:>=<yesterday>' --jq '.items[].html_url'
gh api -X GET search/issues -f q='mentions:<your-login> updated:>=<yesterday>' --jq '.items[].html_url'
gh api -X GET search/issues -f q='user:<your-login> -author:<your-login> is:open updated:>=<yesterday>' --jq '.items[].html_url'
```

The third query catches other people's PRs in your own repositories. Any cached dashboard or nightly digest is a snapshot: a thread where you spoke last at night can have a fresh reply this morning. For every thread, read the actual last comment.

Two traps when reading the last comment:

- `GET /repos/{o}/{r}/issues/{N}/comments` ignores `sort` and `direction`, so `--jq '.[-1]'` returns the last comment of the **first page**, not of the thread. Compute the last page: `page=$(( (comments + 99) / 100 ))` and request `?per_page=100&page=$page`, or use GraphQL `comments(last:1)`.
- Discussions are not issues: REST `/issues/N` returns 404 for them. Use GraphQL `repository { discussion(number: N) { comments(last: 2) { ... } } }`. When batching many threads in one GraphQL query, `gh api graphql` exits non-zero on a partial error (one item is a discussion) while still printing `data`: parse the output, do not discard it on the exit code.

Work from the oldest debt to the freshest, so nothing crosses 24 hours while you answer something from an hour ago.

### 2. Decide who spoke last and what that means

| Last speaker | What to do |
|---|---|
| A human, addressing you | Work on it today. |
| A plain bot (coverage, notebook preview, welcome) | Fix if it is right; no text reply. |
| A blocking AI code-review bot (for example Greptile or CodeRabbit) with a real defect | Fix it in code with a test, push, wait for the check to turn green, then reply in the inline thread with `Fixed in <sha>: ...`. |
| A stale bot ("will be closed in N days") | A comment is required and is the cure: it removes the stale label. Make it substantive: what was addressed, how cheap the review is, an offer to rebase. Read the deadline from the workflow file (`days-before-pr-stale`, `days-before-pr-close` in `.github/workflows/stale*.y*ml`); no config means no such bot, do not invent a deadline. A bare "bump" is spam. |
| An intake bot with a mechanical flag (needs linked issue, label, checklist, template) | Fix the artifact, not the thread: `gh pr edit <N> --body-file` or `--add-label`. Confirm the flag label disappeared. Careful: `Fixes #N` closes that issue on merge; if your PR covers only part of it, say so next to the keyword and let the maintainer choose. |
| An account without the `[bot]` suffix that looks generated | Probe once: `gh api users/<login> --jq '[.created_at,.public_repos,.followers,(.bio//"-")]'`. A young account with `public_repos<=2`, `followers<=1` and an empty bio, a farm with `public_repos>=100` and `followers<=5`, or a bio that sells a product: treat it as synthetic. In someone else's thread, replying to it is noise for the maintainer; answer only the maintainer or the author. |

Then two more filters:

- **"Last comment is not mine" is not "a reply to me".** In a big issue with many participants, read the last 2-3 replies. No mention of you, no answer to your argument, no request to you: do not reply.
- **The other person closed the conversation.** "I'll let this rest", "leaving it for a maintainer", or a ping to a third person is an exit, not a question. A reply there only says "I need the last word". The test: after my reply, will they have new work or new knowledge? No: do not write.

### 3. Check whose PR it is

```bash
gh pr view <N> --repo <owner/repo> --json author --jq .author.login
```

If it is yours, you are the author: make the change they asked for (step 5). If it is someone else's PR in which you reviewed, you are the reviewer: they expect a verdict on their fix (step 6). Mixing up the roles means turning up with "fixed, please look" where a check was expected.

### 4. Count your own silence before any comment

When the ball is with them, count your comments and reviews after the last human from the repository (bots do not reset the count):

- **0**: replying with a fix is your normal first move.
- **1**: the next comment is the last one, and only with new value after at least 7 days of silence. New value is a fact that changed in the world (a release shipped, your own published claim went stale), not "just checking in".
- **2 or more**: only two moves. Close the PR yourself with one line of thanks if it blocks live work in the same repository, or stay silent and let it be.

The one exception is a stale bot with a deletion date: a substantive reply to it is the cure, not a bump.

Why this matters: maintainers close PRs because of noise in the queue, not only because of the code. In one author's history of 54 PRs, all 8 merges happened within 0-3 days of the last move; after that, never. A quiet PR older than three days is not resurrected by bumping.

One case where you should write even though the ball is with them: something you claimed in the thread is no longer true (a version shipped, a tag moved, a bug reached a release). Correct yourself in the first paragraph. Check it on the published artifact, not on your checkout.

### 5. Read exactly what was asked, then do it

```bash
gh pr view <N> --repo <owner/repo> --json reviews,comments
gh api repos/<owner/repo>/pulls/<N>/comments --jq '.[] | "\(.user.login) | \(.path):\(.line) | \(.body)"'
gh api repos/<owner/repo>/pulls/<N>/reviews
```

The second call is mandatory: inline comments on lines of code are not in the first one, and that is usually where the request is. A blocking review does not appear in the issue comments at all, only under `pulls/N/reviews`.

Read the request literally. "Remove this comment" means remove it, not shorten it.

Make the change, run what the repository asks you to run (tests, lint, doc generator), push to the same branch. If docs are generated, change both the source and the generated file.

**After pushing, wait for CI before replying.** Locally green is not CI green: CI merges your branch with a fresh main, and a push can dismiss a bot's approval. Watch `gh pr checks <N> -R <owner/repo> --watch`, sort out any red (yours or their infrastructure), and only then reply, naming the status. If CI is waiting for maintainer approval, say exactly that.

If you disagree, say so point by point and invite them to change your mind. Giving in without an argument is as bad as arguing without one.

**Before saying what was or was not tested, read your own PR body.** Another session or another machine may have run the reproduction. "I did not run it here" is not "nobody ran it".

### 6. When you are the reviewer: check the proof, not the behaviour

The author says everything is addressed. Running their tests and seeing green is not enough: a green test proves the test passes, not that the guard works.

1. Fetch the branch: `git fetch upstream pull/<N>/head:pr<N> && git checkout pr<N>`.
2. Run it the way the author describes and state the exact command in your reply, so the verdict is reproducible.
3. Break one guard at a time **in the working code, not in the tests**, and confirm a test turns red. Break behaviour (remove `return refused`), not names: a mutation that renames a string in both the check and the test passes every time.

Give the verdict as a fact with a number ("47 outcomes, exit 0, three mutations caught"), and end with "nothing further from me on this" so the author does not wait for another round.

### 7. Check every number before it goes into someone else's thread

- **When did the thing you are judging by appear?** If you judge past runs by the current contents of a file or a config field, make sure it existed at the time of those runs (git log, mtime). If not, the number does not go out.
- **Which layer did you measure?** Transcripts, API dumps and logs with JSON inside are escaped text. Measure after parsing the JSON, not on the raw line, or lengths come out inflated.
- Before a number goes out, get it two different ways. If they disagree, send a range and the reason.
- The more a number helps your argument, the stricter the check.

### 8. Reply short, then verify what was posted

The form that gets answers: what you did, as a fact; a commit link if the change is more than one line; no "thanks for the very valuable review".

Write the reply to a file and post it from that file (the GitHub CLI's PR comment command with `--body-file reply.md`, or paste it in the web UI), so the text you checked is the text that goes out.

- To answer a blocking review on your own PR, use `gh pr review <N> -R <owner/repo> --comment --body-file reply.md`: authors may not approve or request changes on their own PR, but a comment review is allowed and keeps the exchange in the review view.
- Chain any checks you run on the text to the send with `&&`, never `;`: a check that cannot stop the send has no veto.
- Re-read the thread timeline as the very last command before sending; someone (including another agent of yours) may have just replied.
- Read the posted body back from the server by its id and compare the content (string equality or a hash), not the length: `jq length` counts code points and `wc -c` counts bytes, so every non-ASCII character makes the lengths disagree even when the bodies are identical. If the body arrived broken, fix it once by editing that comment.

### 9. Special cases

- **The PR was closed without merge.** Maintainers usually say where to go instead (a board, a label, another PR). Record that pointer, thank them in one line if they gave one, and do not reopen or re-push what was rejected.
- **Your branch conflicts with main.** Before any force push, search the PR comments and CONTRIBUTING for a rule against rebasing (`grep -i "force.push\|rebase"`). Found one: merge main into the branch instead, and say "merged main instead of rebasing, to keep your review comments anchored". Not found: rebasing is allowed, but say what changed and that the approved content did not move.
- **A CLA check fails although you signed.** Look at the commit trailers first: `gh api repos/<o>/<r>/commits/<sha> --jq '.commit.message'`. A `Co-Authored-By` trailer naming an AI assistant counts as a second contributor without a CLA. Remove only that trailer (keep an `Assisted-by` line if your project uses one), and prove the content did not change: `git diff --stat <old>..<new>` must be empty.
- **REST says rate limit exceeded while the counter looks empty.** GraphQL has its own budget and can both read thread tails and post comments (`addComment` mutation). The first review on someone else's PR should still be a real review, not a comment.

## Example

Input: three open threads.

1. Your PR, maintainer's inline comment "let's remove this comment" on `server.go:42`, posted 20 hours ago.
2. Your PR, `github-actions[bot]`: "This PR is stale and will be closed in 7 days."
3. A large issue with 40 participants; the last comment, from someone else, discusses a different approach and does not mention you.

Output:

```
1. DEBT (20 h, human, inline): removed the comment, pushed abc1234, CI green after 6 min.
   Reply: "Done, removed in abc1234."
2. DEBT (stale bot, close in 7 days per stale.yml): reply listing the two addressed review points,
   noting that the tests run in CI without secrets, offering to rebase.
3. NOT A DEBT: last reply is not addressed to us; no new value to add. Silent.
Silence counter on 1 and 2 before posting: 0. Bodies read back from the server: identical.
```

## Checks before you say done

- Every thread's last comment was read from the live API (last page or `comments(last:...)`), not from a snapshot.
- Inline comments and `pulls/N/reviews` were read, not only the issue comments.
- Every reply to a request came after the fix was pushed and CI was green, or names the CI status honestly.
- The silence counter was 0, or 1 with new value after 7 days; nothing was posted at 2 or more.
- No text reply went to a plain bot or a synthetic account in someone else's thread.
- Every posted body was read back by id and compared by content.
- The oldest live debt is under 24 hours.

## Failure modes

- **Trusting a nightly digest.** A thread shows "you spoke last" while a human answered this morning.
- **`.[-1]` on the first page of a long thread.** The busiest threads, the ones you take first, are exactly where it lies.
- **Treating a stale bot as noise.** Silence there means the PR is deleted on the announced date.
- **Commenting where an edit is the fix.** An intake bot's flag clears when the body or label changes; a comment is just a bump.
- **Answering a generated account in a maintainer's thread.** It adds noise the maintainer will ask you to stop.
- **Bumping a quiet PR again and again.** Each "just checking" counts against you; past two, close or stay silent.
- **"Done" before CI.** The maintainer finds red checks hours later.
- **"I did not reproduce it" from the wrong machine,** while the reproduction sits in your own PR body.
- **Comparing posted text by length.** Non-ASCII characters make identical bodies look truncated.
- **Force-pushing over a live review** in a repository that asked you not to.
