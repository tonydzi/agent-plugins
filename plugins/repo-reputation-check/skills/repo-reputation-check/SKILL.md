---
name: repo-reputation-check
description: Desk-check a third-party GitHub repo against your own use case before you depend on it. Read pulse, issues, README claims, security record and terms-of-service risk, then end with a verdict tied to that use case, not to the project in general.
---

# Repo reputation check

Stars and a confident README say little about whether a repo is safe to depend on. This skill makes a coding agent produce a dated, sourced dossier and a verdict for one concrete use case.

## When to use

- Someone drops a repo link and asks "is it worth taking?", "what do people say about it?" or "is it safe?".
- Before adding a dependency, a CLI, a proxy or an agent tool that will touch your code, keys or accounts.
- Not for a live trial in a sandbox (do that after this check passes) and not for choosing where to publish your own repo.

## Steps

0. **Ask for the use case.** Input is a repo URL plus one sentence: why you are considering it. If the sentence is missing, ask once. Every verdict below is relative to that sentence.
1. **Check the past.** Search your notes, decision log or issue tracker for the repo name. Already judged? Quote that verdict and its date, and only re-check what changed.
2. **Pulse from the API (no model needed).** Use the GitHub CLI or REST API:
   - `gh api repos/<owner>/<repo>` for stars, forks, open issues, created date, last push, license, archived flag, topics;
   - `gh api 'repos/<owner>/<repo>/issues?state=all&per_page=50'` for titles, authors, comment counts, dates.
   Read it as a skeptic: stars gained in weeks on a young repo suggest a hype wave; a last push many months ago suggests a stall; bug reports about the core are red; issues opened only by the maintainer mean few real users; a handful of contributors usually means a bus factor of one.
3. **README as a claim list.** Fetch the README. Copy every loud number or promise into a list and mark each "unverified". A marketing number is not a measurement.
4. **Hear the crowd.** Run 3 or 4 searches: `<name> review experience`, `<name> security vulnerability OR CVE`, `<name> terms of service ban` (mandatory for proxies and tools that touch other accounts), `<name> vs <closest competitor>`. Prefer posts with the author's own measurements over blog rewrites of the README. Read the best one or two in full.
5. **Security record.** Look for published CVEs, package advisories and past supply-chain incidents. How the maintainer reacted to reports matters more than the existence of a hole.
6. **Account and terms risk (only if the tool touches accounts, quotas or tokens).** Whose accounts will pass through it? What do those providers' terms say about proxies and automation harnesses? Evasion features such as fingerprint spoofing or traffic interception mean providers already ban that class. Never risk an account you cannot replace.
7. **Verdict.** One of: TAKE, TAKE WITH FENCES (name the fences), or DO NOT TOUCH, each for the stated use case. Add a small table of alternatives and a confidence tag per claim: established, emerging or speculative. If the bet is large or hard to undo, ask a second independent source or model before acting.
8. **Save the dossier** where your team keeps notes, with the date and every link.

### Example

Input: `https://github.com/example/fast-proxy` and "we want to route our coding agent traffic through it to cut cost".

Output (short form):

```text
Use case: route agent traffic through fast-proxy.
Pulse: created 5 weeks ago, 4.1k stars, 3 contributors, last push 2 days ago.
Claims: "60% cheaper" (unverified), "zero logging" (unverified).
Crowd: 2 posts with own numbers, one reports 8% saving, none confirm 60%.
Security: no CVE; an issue about key leakage open 3 weeks, maintainer silent.
Terms: provider terms forbid third-party proxies for subscription accounts.
Verdict: DO NOT TOUCH for this use case. Revisit if the key issue is fixed
and the provider allows proxies.
```

## Checks before you say done

- The use case sentence is at the top and the verdict names it.
- Every number in the dossier has a link or an API command behind it; every README claim is still marked unverified unless you saw a measurement.
- At least one search targeted problems (security, bans), not praise.
- The terms question was answered or explicitly marked "not applicable, tool does not touch accounts".
- The dossier carries today's date, because this evidence goes stale.

## Failure modes

- **Judging the project, not the use case.** A fine tool can still be wrong for you. Re-read the use case sentence before the verdict.
- **Trusting stars.** Listings and giveaways inflate them. Compare against issue tone and contributor spread.
- **Counting drive-by contributors.** "40 contributors" is often typo fixes. Look at who owns the core files.
- **Rewrite blogs as evidence.** Most reviews restate the README. Look for the author with their own measurement.
- **Silence read as safety.** Search engines lag on scandals younger than about two weeks. Read the repo's latest issues and discussions directly.
- **Skipping the terms check on account-touching tools.** This is the costly miss.
