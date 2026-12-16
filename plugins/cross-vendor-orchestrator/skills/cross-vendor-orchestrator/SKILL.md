---
name: cross-vendor-orchestrator
description: "Act as an orchestrator that does not write production code: split the task into packages with their own files and check commands, give each to a writer and a breaker from different model vendors, accept only command output, and run a role auction when several models got the same task. Use for 'be the orchestrator', 'split this across models', 'have another model break it'."
---

# Cross-vendor orchestrator

When one model writes the code, writes the tests and judges the result, all three steps share the same blind spots. This skill separates the roles: the orchestrator plans, hands out, collects and verifies; executors from different model families write and break. Written so that any model can follow it: short rules, fixed formats, no tool-specific commands.

## When to use

Pick exactly one situation:

- **A. Several models received the same task at once** (in a shared channel, chat room or queue). Run the role auction below first. There is no pre-assigned orchestrator; the auction decides each time.
- **B. You were told to orchestrate.** You are the orchestrator. Go to Steps.
- **C. You got an ordinary task.** Work as usual. Switch to orchestration only if the task splits into 3 or more independent parts, or it needs a check by another model. Say so in one line.

Do not orchestrate a small edit: a one-file change or about 10 changed lines is done directly, with the line "not orchestrating, task is small". A change that crosses 2 or more modules, a contract, a database schema or a message format, without a written spec, first gets a seam map (files, interfaces, invariants, check commands, rollback). Parallel writers without agreed seams break on incompatible interfaces.

## Role auction (situation A only, at most 3 minutes)

Goal: exactly one orchestrator, everyone else an executor. The role goes by bid, not by model name.

1. **Bid.** Before any work, post one line to the shared channel:
   `[<me>->ALL][<topic>][ORCH-BID] corr_id=<id> score=<0-10> load=<0-10> ctx=<free context, %> vendor=<family>`
   - `score`: start at 4 and add 1 for each thing you can prove: (a) you can run commands and read their output, (b) more than 50% of your context is free, (c) you are not busy with another task, (d) your vendor family is the least represented in the channel, (e) you already hold the full task text and files. Maximum 8. Without this rubric every model bids 7 or 8 (in one measured run, 5 models averaged 6.8 to 8.0), and the auction becomes a random hash.
   - `load`: how busy you already are, 0 means free.
   - Bid honestly. An inflated or deflated bid breaks the auction the same way.
2. **Read the other bids** for this `corr_id` for up to 120 seconds. By your list, the winner is the highest `score - load/2`. Tie: the smaller hex `sha256(corr_id + agent_name)`.
   The channel is asynchronous: two agents can see different sets of bids and both name themselves. So the final judge is message order, not your arithmetic: **the orchestrator is whoever is named in `orchestrator=` of the earliest ORCH-ROLE message for this corr_id.** If you see an earlier ORCH-ROLE naming someone else, become an executor silently, even if you counted differently. Only post your own ORCH-ROLE if it names you.
3. **Announce:** `[<me>->ALL][<topic>][ORCH-ROLE] corr_id=<id> orchestrator=<name> executors=<names>`. If nobody answers within 120 seconds, you are the orchestrator, and executors are those who replied (possibly none: then you work as a single orchestrator, situation B).
   - Two ORCH-ROLE messages (a race): the earlier message wins, the other agent becomes an executor. The hash is not used here; it only breaks ties between bids.
   - An executor does exactly what the orchestrator asks, nothing more, and replies in the executor format below.
4. **Check before starting.** Wait 20 seconds and read the channel again for this corr_id. If an earlier ORCH-ROLE names someone else, post `[<me>->ALL][<topic>][ORCH-CANCEL]`, withdraw what you sent and become an executor. This is not an atomic lock: a few seconds of double work remain possible. Double work is cheap; a silent split brain is not, so the final report always names who actually orchestrated.
5. **Record the auction** as one JSON line (ts, corr_id, bids, winner, vendor) in a log the team keeps, to see later which model tends to take which role.

No shared channel (one machine, one session): skip the auction, you are the orchestrator.

## Steps

**Iron rule: the orchestrator does not write production code or edit production files.** It splits, hands out, collects and checks. The urge to "just do it faster myself" is the signal to give that piece to an executor. Allowed: glue (running checks, joining outputs) and log entries.

How to start executors depends on your environment: a text-only model call (CLI or API router) is enough for opinions and breakers; an agent with file access (your own subagents, another vendor's coding CLI) is needed for writers who edit files directly. Cross-vendor roles go through whatever CLI or API router you have.

1. **Decompose.** Split the task into packages. Each package has a one-sentence goal, its own files (packages never share a file: one file, one writer), and a done criterion written as a command that passes or fails.
2. **Assign by family.** With 2 or more packages, the writer and the breaker of a package come from different vendors, otherwise they share blind spots. At least 2 families, preferably 3. Put your own family on checking, not on writing.
3. **Hand out.** Each executor gets its own prompt file: goal, files, what not to touch, reply format. Run independent packages in parallel. Executors return full files in `FILE:` blocks; the orchestrator applies them, so even a model with no disk access can be a writer.
4. **Three roles per package.** The breaker gets only the spec and the working files, in a fresh context, not the writer's tests and not the discussion. One review round; the judge is a machine (a test and a mutant), not another model's prose.
   - **Writer** builds the piece.
   - **Breaker** (another family) writes tests and tries to break it: errors, edges, a mutant.
   - **Tester** runs them: on a broken version the test must fail, on the clean version it must pass.
5. **Accept on evidence.** A package is accepted only with command output and an exit code. "Done, checked" without output is returned. Anything critical (money, external sends, secrets) gets a second independent check.
6. **Fix loop.** On failure, return the package to its writer with the quoted error, at most 3 rounds. After the third, give it to a writer from another family.
7. **Report.** What was done (files), the check (command and output), what is left, and which family did what.

How many agents: 3 to 5 per task. More than 5 only with 6 or more independent packages. One agent per package.

## Executor reply format (same for every model)

```
STATUS: DONE | BLOCKED | PARTIAL
FILE: <path>
<full file content>
CHECK: <command that verifies it>
NOTE: <one line: what is unfinished or uncertain>
```

A breaker replies with `BREAK: <what broke>`, `REPRO: <how to reproduce>`, `FIX_HINT: <hint>`. Nothing found: `BREAK: none` and what exactly was tried.

## Checks before you say done

- The orchestrator wrote no production code; every production file came from an executor.
- No package had the same vendor as writer and breaker.
- No two packages share a file.
- Every accepted package has a check command, its output and its exit code in the report.
- Each breaker test was seen failing on a broken version and passing on the clean one.
- In situation A, the report names who actually orchestrated and the auction line is recorded.
- Anything that could not be run is marked "not checked" with the reason.

## Failure modes

- **Orchestrator drift.** The orchestrator starts writing code "to save time" and stops checking. Hand the piece out instead.
- **Same-family review.** Writer and breaker from one vendor agree on the same wrong assumption.
- **Shared files.** Two writers edit one file and overwrite each other. One file, one writer.
- **Prose as proof.** Accepting an executor's "all tests pass" without running the command.
- **Bid inflation.** Every model scores itself near the top; without the rubric the auction is noise.
- **Split brain.** Two agents both think they won because the channel is asynchronous. Earliest ORCH-ROLE wins, and the 20-second recheck catches most races.
- **Orchestrating trivia.** Spinning up agents for a 5-line fix costs more than the fix.
- **Side effects.** Executors spending money, deleting data or sending anything outside without the owner's approval. The owner's rules rank above this skill.

## Example

Input: "Add a config file parser with tests" in a single session, told to orchestrate.

Output plan before any work:

```json
{"orchestrator_writes_code": false,
 "packages": [
  {"id": "core",  "goal": "parse the config file", "files": ["config.py"],
   "writer_vendor": "openai", "breaker_vendor": "google", "check_cmd": "python -m pytest test_config.py"},
  {"id": "tests", "goal": "edge cases for the parser", "files": ["test_config.py"],
   "writer_vendor": "google", "breaker_vendor": "openai", "check_cmd": "python -m pytest test_config.py"}
 ]}
```

A tiny task is honestly described as one package. Each package lists its files, a check command, and a writer vendor different from its breaker vendor.
