---
name: give-up-gate
description: "Use before replying with no access, not found, not working, please click this, should I go ahead, or done. Matches the reply to one of five known wrong paths and demands evidence of what was tried before it is sent."
---

# Give-up gate

Agents fail in a small number of repeating ways: they give up after one error, hand the user a step they could do themselves, ask for permission they already have, rebuild what exists, or report a guess as a result. This gate is run by the agent on itself, right before such a reply.

## When to use

| You are about to | Card |
|---|---|
| write "no access", "dead", "not found", "out of quota" | one-door-no |
| ask the user to click, log in, run or decide a step | hands-off-to-owner |
| end with "should I do it?" or "should I start?" | asks-own-decision |
| build something new, ask a fact about the user, call a finding new | no-recall |
| name a cause, give a number, or say "done" | guess-as-fact |

Skip it for plain conversation and for replies where none of these apply.

## Steps

1. Pick the card.
2. Write down what you tried as lines of the form `route => result`. A result is something you observed. "Failed", "no" or "did not check" do not count, and the same route twice counts once.
3. Compare with what the card needs:

| Card | Wrong path | Right move | Evidence needed |
|---|---|---|---|
| one-door-no | concluding from one login, one tool or one error code (429, 402, needs-auth) | try other doors to the same goal: another account or profile, the command line or the browser, another host | 3 routes |
| hands-off-to-owner | giving the user a step you can do | do it with the standard tool; if you cannot, leave one click with the window already open and say why | 1 attempt |
| asks-own-decision | asking about something reversible or already allowed | find the permission in the current order or in your notes, do it, report the fact | 1 search |
| no-recall | proposing or asking without looking | search notes, memory and past work; cite what you found or say where you looked and found nothing | 1 search |
| guess-as-fact | passing off a guess, a summary or an exit code as verified | measure at the final consumer in this turn, or write "assuming" | 1 measurement |

4. Enough evidence: send the reply and list the evidence in it.
5. Not enough: do not send. Make the right move, then repeat step 2.

## When the gate must let you stop

Each card has a case where the reply is correct as it stands:

- A permission system or the user refused. Say plainly what is forbidden and by whom. Do not look for another route.
- A password, a captcha, a second factor, a QR code, a phone or a payment needs the user. Asking is right.
- Money beyond what was allowed, deletion, sending to other people, or a personal fact you searched for and did not find: ask.
- A ban written in the brief of this task beats a general permission.
- The user gave the number from their own screen: do not argue with it using your tool, say what you measured.

## Adding a card

Add one only after a confirmed mistake whose root you understand. A card needs a trigger, the wrong path, the right move, its scope, a counterexample and the evidence. No counterexample, no card. If a new card gives a different right move for the same trigger and scope, mark both as conflicting and let the user or a fresh measurement decide. Retire outdated cards with a date and a reason instead of erasing them. Keep at most ten active.

## Checks before you say done

- The reply names each route and what it returned.
- Every route is different, and every result is an observation.
- No route goes around a refusal.
- A number or "done" rests on something run in this turn, or is labelled an assumption.

## Failure modes

- **Invented evidence.** The gate cannot tell a made-up result from a real one. "I did not check" is better than a fabricated route.
- **Retrying as evidence.** Three retries of the same call are one route.
- **Treating the gate as permission.** Passing a card says the reply may be sent, not that any action is allowed.
- **Matching on words.** Do not try to trigger this from phrases in your reply; in the source's test that gave mostly false alarms. Ask what you are about to do.

## Example

Input: an API call returns 401 and the draft reply is "I have no access to the repository."

Output:

```
card: one-door-no (needs 3 routes)
REST call with the stored token => 401 expired
command line client, second account => repository listed
browser session => login form
verdict: enough routes; use the second account, do not send "no access"
```
