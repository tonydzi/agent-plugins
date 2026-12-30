# pr-send-gate

The pull request is ready, the agent presses send, and it turns out to be a duplicate, unrequested, or never run.

This skill is the last check between "the diff is done" and "it is public under your name".

## What the agent checks, in order

1. Is a person waiting for an answer on something you already sent? Answer that first.
2. Does the project allow this contribution, and from an agent?
3. Whose open request does it close? No link, no send.
4. Does the same work already exist there, or in your own branches?
5. Do you already have an open PR in that repository?
6. Is it an unrequested feature in a large repository?
7. Was the code actually run?
8. Does every number, date and claim about others have a source?
9. After sending: who watches for the reply?

Any failed step stops the send and says why.

It pairs with [`pr-queue-check`](../pr-queue-check/), another public plugin in this same repository, which runs earlier, before any code is written.

## Where the rules come from

Small observed counts, not a study. In one sample of 8 pull requests, a single one got a human reaction, and it was the only one matched to an open issue. In a count of 118, in repositories with 10k stars or more, fixes and documentation were merged 55% of the time and unrequested features 6%. In one series of 9 that differed only by a vendor name, 8 were closed.

## Example output

Illustrative:

```
replies   none waiting
rules     CONTRIBUTING allows agent contributions with disclosure
anchor    open issue, "retry on stream disconnect"
prior art none found in open or closed PRs
own PRs   1 open in this repository
verdict   STOP: finish the open one, or push this into it if the topic matches
```
