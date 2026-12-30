---
name: pr-send-gate
description: "Use when a pull request, patch or issue comment for a repository you do not maintain is finished and about to be sent. Checks the request it answers, project rules, duplicates, your open PRs, proof the code ran, and sourced facts."
---

# PR send gate

Returns in open source come from somebody else's live request, not from your volume. Run these steps in order right before sending. A failed step means stop, not "send with a note".

## When to use

- A diff, patch or review comment for someone else's repository is ready.
- You are asking "should I send this?" or "one more PR to this repo?".

Choosing where to contribute comes earlier and is a different task: do that before writing code.

## Steps

Set `R=<owner/repo>`.

1. **Replies first.** Look at your open PRs and threads (`gh pr list --author @me --state open` in each repository). A human reply is answered the same day, before anything new. A request for credit is granted at once. After your answer, one polite ping after about three days of silence, no more.
2. **Who wrote last.** Right before sending, reread the live thread. If another session, teammate or routine of yours is already on it, only the owner of that thread sends.
3. **Closed doors.** If the owner of the repository has blocked you, do not touch it at all, from any account. If you cannot tell, stop.
4. **Rules about agents.** Read CONTRIBUTING and templates for anything about AI or automated agents, assignment before a PR, or "issue first". A ban means no issue, PR or comment. If you could not read the files, you have not checked.
5. **Anchor.** Name the link this answers: an open issue, a proposal or a maintainer's discussion. No link, do not send; ask in an issue or drop it. Credit the author of the request in the description without being asked.
6. **Prior art there.** Run `gh pr list -R $R --search "<words>" --state all --limit 10` and `gh search issues --repo $R "<words>" --limit 10`, and look at recent commits of the files you changed. A match means join that thread instead.
7. **Prior work of your own.** Search your own PRs and fork branches for the same topic. A twin gets your work merged into it, not a second PR.
8. **One open PR per repository.** If you have one open, finish it, push into it if the topic matches, or close it yourself before opening another. A new PR whose title differs from an earlier unmerged one only by a vendor, language or model name is a fan-out: get one accepted first.
9. **Fix or feature.** In a large repository (about 1000 stars or more) a fix takes the fast lane. A feature needs an issue in which maintainers ask for it, or an invited format such as an examples folder. An issue you opened yourself does not count. Keep promotional links out of the signature there.
10. **The code ran.** At least one of: a test that fails on the base branch and passes on yours; the changed code slice copied verbatim and run before and after; the command from the bug report run before and after. Put the command, tool version and result in the PR body. A missing toolchain gets installed. If it cannot be, send no PR; write an issue comment marked "read from the code, not run" only when a maintainer asked for a diagnosis. Before several similar PRs, name how each one will be verified and check that you have the key or environment.
11. **Second reader.** Give the goal, the diff and the PR text to at least one model from a different vendor and ask it to break them. Fix real findings, disprove false ones with a test.
12. **Sourced facts.** For each number, date and statement about someone else, name who or what said it and when. "I remember" is not a source. No source, remove the fact.
13. **Bot threads and input fields.** Close every review bot thread with a commit or a reasoned reply. Put questions to maintainers as numbered options with your choice. If you paste into a form, read the field back before pressing send: other programs share the clipboard.
14. **Watch.** Record where you sent it and check for replies. A reply nobody reads is worse than no PR.

## Checks before you say done

- The report names the anchor link, or says there is none and nothing was sent.
- Every check you skipped or could not perform is listed as not done.
- The PR body shows the run that proves the change.
- Sent means you opened the public link after sending, not that the command exited with 0.

## Failure modes

- **A search that failed read as "no duplicate".** An error or a rate limit is not an empty result.
- **Honest "not run" in the PR body.** Maintainers read it as handing them the testing.
- **Denying your own run.** Before answering a maintainer, read your own PR body, especially from a new session.
- **Somebody took the issue while you built.** Check assignment again right before creating the PR.
- **Sending to fill a quiet week.** More volume does not answer a silent thread; change the target.

## Example

Input: a ready fix for `example-org/example-sdk`, keywords "stream retry".

Output (made-up repository):

```
replies: none · thread: nobody else on it · rules: agents allowed with disclosure
anchor: open issue "retry on stream disconnect"
prior art: none · own twin: none · own open PRs: 0
kind: fix · run: test red on main, green on branch · second reader: 1 finding fixed
facts: 2 numbers, both from the test output
verdict: SEND, then watch the thread
```
