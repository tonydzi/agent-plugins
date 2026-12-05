---
name: new-rule-intake
description: Use when someone gives a coding agent a new standing rule ("from now on...", "never again...", "turn X off"). Deduplicates it, routes it to the right homes, leaves a trace in the always-loaded layer, gives it an executable check, and locks bans at every place that can switch the thing back on.
---

# New rule intake: a rule is accepted only when something will notice it being broken

A rule written into one note is a wish. Agents, schedulers and parallel sessions only obey what is in their startup path, and nobody notices a rule that has no check. This skill turns "remember this rule" into a rule that loads, runs and goes red when violated.

## When to use

- The user states a standing rule: "from now on", "always", "never again", "every time X do Y".
- The user turns something off or puts it on hold: "stop posting to X", "no more submissions until March", "disable this job".
- A lesson from an incident should become a rule.
- You are about to add a line to `CLAUDE.md`, `AGENTS.md`, a rules folder, a memory file or a skill.

Not for shortening or restructuring an existing rules file; that needs a separate no-loss revision method.

## Steps

### 1. Recall before writing

Search the places rules already live: the always-loaded instruction file (`CLAUDE.md`, `AGENTS.md`, `.cursor/rules`, `GEMINI.md`), memory or notes folders, skills, hooks and scheduled jobs. Use `grep -ri` with two or three keywords of the rule.

- Found the same rule: update it, do not add a second copy.
- Found a conflicting rule: the newer instruction from the owner wins, but close the old one explicitly (step 6). Do not leave both alive.
- An empty search in one place is not proof the rule is new. Search every home before saying "not found".

### 2. Classify by form and pick the homes

| Form of the rule | Home |
|---|---|
| How the agent itself works (style, tooling, process) | always-loaded instruction file + a memory or notes entry |
| A durable fact or preference | memory or notes entry, with a one-line pointer in the always-loaded index |
| "Every time X happens, automatically do Y" | a hook or event handler, not "keep it in mind" |
| "Every Monday", "every morning" | a scheduled job |
| A procedure with several steps | a skill, with a short trigger line in the always-loaded file |
| Something a human assistant could also do | the shared human-readable rulebook, and the machine layers link to it |

Each layer points down to the canonical text instead of copying it. One rule, one canonical source.

### 3. Leave a trace in the always-loaded layer

Only what is in the startup path surfaces in a new or parallel session. Notes, wikis and skill bodies do not load by themselves. Every accepted rule needs at least one line in the always-loaded file or index: trigger, gist, pointer to the canonical text. Keep that line short; mechanics (commands, IDs, examples) live in the canonical home.

### 4. Bans and holds: lock every starter, not the note

"Turn X off" fails when the ban is written for a human while the automation reads only its own config. The source records three such cases: a routine submitted after "we do not submit", an order landed in a note while the spec the job reads stayed old, and a gate re-enabled five channels after "doors closed".

1. Name the object X. List everything that can start or re-enable X: scheduled jobs and their configs, hooks, watchdogs that auto-enable things, other sessions, direct script runs. An empty list means you did not look.
2. Put the ban into the start path of each one: a readable hold file (reason, who, since, when it lifts) checked right before the action, or an edit to that starter's own spec. A missing or unreadable hold file means "hold" (fail closed).
3. Prove it: with the hold in place, each starter refuses with a non-zero exit and makes no network call. Remove the check from one starter on a scratch copy; its test must go red.
4. Record the hold and the starter list in one line of memory. Only the owner lifts the hold.

### 5. Give the rule a door and a liveness check

A home makes the rule visible. A door makes a violation visible. The source measured 19 of 25 fresh rules with no executable door, and one rule that sat in the instructions for 42 days without being applied once.

For each rule decide three things:

- **Door:** a script, test, lint or hook step that can return "violated". A mention in prose is not a door. Name the door inside the rule text so the next reader can find it.
- **Schedule:** what runs the door (CI, a hook, a scheduled job). A door nobody runs dies quietly; the source counted 88 such doors.
- **Consumer:** who reads the red result.

If a rule cannot be checked, say so in the rule and name the cost of it dying silently. A near-zero cost means the rule is a candidate for deletion, not for automation. Do not build a watchdog just to get a green mark.

If the rule is addressed to scheduled jobs, apply it to every job's own spec in one pass and verify by reading each spec back. Writing it once in a shared doc leaves the jobs unchanged.

### 6. Close what the rule replaces

When the new rule overrides an old one, mark the old entry as superseded (a `superseded_by` field, a strikethrough with a date and a link to the new rule). A silent overwrite in one place leaves the old verdict alive in another folder.

### 7. Report the home matrix

Report after the fact, one row per home, each with a verdict: written, or not needed with the reason. Silently skipping a home is not allowed.

## Example

Input from the user: "Stop auto-posting release notes to the community forum until the migration is done."

Output report:

| Home | Verdict |
|---|---|
| Recall | found an older rule "post every release"; marked superseded with a link to this hold |
| Always-loaded file | one line: "Forum release posts are on hold until migration; hold file `state/forum_hold.json`" |
| Memory | entry with the reason and the date |
| Starters | 3 found: nightly release job, CI post step, manual `post_release` script. All three read the hold file before posting |
| Door | test runs each starter with the hold present, expects exit code 10 and no request; removing the check from the CI step turned its test red |
| Schedule | test runs in CI on every push |
| Hook / skill | not needed: no other trigger posts to the forum |

## Checks before you say done

- [ ] Searched every home before writing; no duplicate rule exists.
- [ ] The always-loaded file or index has a line for the rule.
- [ ] For a ban or hold: every starter is listed, and each one refuses with the hold present.
- [ ] The rule names its door, or says it is unchecked and states the cost.
- [ ] A deliberately broken copy turns the door red.
- [ ] Any rule this one overrides is marked superseded.
- [ ] The report lists every home with a verdict.

## Failure modes

- **Rule in a note only.** It never loads in a parallel session. Fix: step 3.
- **Ban written for a human.** The scheduler keeps running the old spec. Fix: step 4, lock each starter.
- **"Not found" from one place.** The rule existed in another home and is now duplicated. Fix: search all homes.
- **Prose door.** The rule mentions a script name but nothing runs it or reads its output. Fix: schedule and consumer.
- **Watchdog for its own sake.** Sixty green watchdogs nobody reads are the same disease one level up. Fix: admit unchecked rules and their cost.
- **Silent overwrite.** The old rule keeps living in another folder. Fix: mark it superseded.
- **Secrets in the always-loaded layer.** Passwords, tokens and private numbers never go into instruction or memory files; keep them in the secret store and point to it.
