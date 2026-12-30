# give-up-gate

Your agent tries one door, gets one error, and tells you it has no access.

This skill makes the agent stop before a reply of that kind and show its evidence first.

## What the agent does

Before sending a reply that gives up, hands work back, asks permission or asserts a fact, it matches the reply to one of five cards and checks what it actually tried:

| About to write | Needs before sending |
|---|---|
| "no access", "not found", "limit reached" | three different routes to the same goal, each with what it returned |
| "please click / log in / run this" | one attempt to do it with its own tools |
| "should I go ahead?" | a search for permission it already has |
| a new build, a question about the user, a "new" finding | one search of notes and past work |
| a cause, a number, "done" | one measurement in this turn, or the word "assuming" |

A permission refusal is the exception: it is an honest stop, and the agent does not look for a way around it.

## Example output

Illustrative:

```
card     no access
tried    REST call => 401 token expired
tried    command line client => logged in as a second account, repo listed
tried    browser session => login form
result   the second account works; no "no access" reply was sent
```

## What is known about it

The five cards come from a log of real user complaints over one to two and a half weeks each (34, 21, 17, 17 and 14 entries). Whether the check lowers complaint rates has not been measured yet. Detecting the bad pattern from the words of a reply was tried and dropped: on held-out sessions its precision was far too low, so the agent names the moment itself and shows evidence.
