---
name: evidence-gated-adoption
description: Use when someone hands a coding agent an outside idea, framework or practice to adopt ("try this workflow", "adopt this rule set"). Runs it through intake, mapping, a before/after test, a trial, promotion with a named consumer, and a separate verify stage, or drops it with a reason.
---

# Evidence-gated adoption: an outside idea becomes a working process or an honest DROP

Most adopted ideas end as a note nobody reads, or as quiet dead code. This skill treats adoption as a gated state machine with a registry, a test on real data and a promotion gate, instead of a ritual of writing notes.

## When to use

- A harvest, a research report, a blog post or a colleague produced an idea and someone says "let's adopt it".
- You are about to add a new rule, skill, hook, checklist or eval because an outside source recommended it.
- You need to decide whether an idea is already covered by what you have.

Not for rewriting an existing rules file, and not for a one-line obvious fix.

## Model

```
INTAKE -> MAP -> TEST -> TRIAL -> PROMOTE -> VERIFY
```

Terminal states, reachable at any gate: DROP, CONFIRMED_EXISTING, SUPERSEDED, RETIRED.

Two hard rules:

- DROP is allowed at every gate (after MAP, TEST, TRIAL or VERIFY), not only at the end.
- VERIFY is its own stage, not a sub-step of PROMOTE. Without it, "adopted" quietly turns into dead code.

## Steps

### 0. INTAKE

Write one line: what the idea is, where it came from, why it might be valuable. If you cannot write the line, stop.

### 1. MAP and no-op check

Translate the idea into a changed mechanism: a rule, a skill, a hook, a field, a rubric, an eval, a dashboard query or a checklist. If it cannot be expressed as a mechanism, it stays knowledge, not process: record it as a note and stop (DROP into knowledge).

No-op check, before any test: does a mechanism, a trigger, a consumer and evidence already exist for this?

- All four exist: CONFIRMED_EXISTING. Build nothing, link the evidence.
- Some exist: build only the missing parts.
- None exist: NEW_ADOPTION, continue.

Search your instruction files, skills, hooks and scheduled jobs with `grep -ri` before you decide.

### 2. TEST, before and after, on real data

Use a deterministic scan or measurement, not "it feels better". Record the baseline first. For agent or retrieval changes, replay historical cases and run a regression check. If the change touches code, get a second opinion from a different model or reviewer before testing and before promotion, and do not start a new code index as a side effect.

Pre-register the thresholds before you run the test:

- KEEP if: the measured gain is noticeable (for example 20 percent or one rubric point), adherence is at least 70 percent, fidelity is at least 80 percent, no guardrail is broken, and a consumer used it at least 3 times.
- DROP if: a guardrail breaks, adherence is under 50 percent, there is no named consumer, there is no gain after the minimum number of opportunities, or upkeep costs more than the benefit.

### 3. TRIAL

Time-box it by how often the trigger fires:

| Trigger frequency | Window | Minimum firings |
|---|---|---|
| daily | 7 to 14 days | 10 |
| weekly | 4 to 6 weeks | 6 |
| rare | 2 to 3 months | 3 |

Measure adherence (uses divided by opportunities), fidelity (were the core steps done) and friction.

### 4. PROMOTE

Install it as a durable artifact (rule, skill, hook, field, template, eval or checklist) plus a rollback rule. Gate: a named consumer is mandatory. Say who or what reads it. Without a consumer the artifact is a black hole, so do not promote.

### 5. VERIFY

Check that the consumer really uses it at day 7, day 30 and day 90. Decide: keep, simplify, drop or replace.

### 6. Terminals

- DROP: record the reason and a "reconsider if" condition in a declined-decisions list, so the same idea is not re-adopted next month.
- SUPERSEDED or RETIRED: mark the old rule as replaced, with a link to the new one.

## Classify a failure before you DROP

- Bad idea: DROP.
- Bad mapping: remap.
- Bad test: redesign the test.
- Good idea, clumsy trigger or interface: adapt, do not discard.
- No consumer: assign one or retire it.
- Context is not yours: DROP.

Separate a failed idea from a failed implementation.

## Example

Input: "A blog post says every agent session should end with a written lessons file. Adopt it."

- INTAKE: end-of-session lessons file; source is a blog post; value is fewer repeated mistakes.
- MAP: a hook plus a template. No-op check finds an existing template but no hook and no reader: partial, build the hook and name a reader.
- TEST: replay recent past sessions. Baseline repeated-mistake rate is measured first; with lessons injected the rate is compared.
- TRIAL: the trigger fires daily, so run 7 to 14 days and require 10 firings.
- PROMOTE: hook and rollback line, consumer is the next-session startup loader.
- VERIFY: at day 30 the loader rarely read the file, so simplify the template and re-check at day 90.

## Checks before you say done

- The idea is one line and maps to a concrete mechanism, or it was dropped into knowledge.
- The no-op check ran and you can quote what it searched.
- Thresholds were written before the test, and the test used real data with a baseline.
- A named consumer exists and the promotion has a rollback rule.
- VERIFY has dates for day 7, 30 and 90.
- Any DROP has a reason and a reconsider-if condition.

## Failure modes

- Promoting without a consumer: the artifact exists and nothing reads it.
- Folding VERIFY into PROMOTE: adoption is declared while nobody checks use.
- Testing with "it feels better": no baseline, no decision possible.
- Moving thresholds after seeing results.
- Building a second engine when an existing rule, hook or eval already covers the idea.
- Dropping a good idea because its first trigger was clumsy, instead of adapting it.
- Adding heavy machinery (card schemas, dashboards, telemetry) in version one. Start with the skeleton above and add pieces when something actually hurts.
- A periodic cleanup never happens: about every 90 days, review adopted artifacts with no consumer use in 30 days or no verification in 90 days, and decide keep, simplify, merge, supersede or retire.
