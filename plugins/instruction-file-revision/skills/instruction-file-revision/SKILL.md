---
name: instruction-file-revision
description: "Shorten or restructure an always-loaded agent instruction file (CLAUDE.md, AGENTS.md, rules files) without silently dropping a rule: requirement map before and after, byte-span inventory of the source, cold-reader behavior probes, negative controls, a reviewer from another model family, and hash-bound apply with read-back."
---

# Instruction File Revision

Every "tidy up CLAUDE.md" pass quietly deletes a rule, an exception or a threshold that someone paid for with an incident: this makes the rewrite prove it lost nothing before it replaces the live file.

## When to use

- An always-loaded instruction file (`CLAUDE.md`, `AGENTS.md`, `.cursorrules`, a system prompt, a rules file) is too long, repetitive or confusing and you are asked to shorten, reorganize or clarify it.
- You are moving long procedures out of the always-loaded file into skills or runbooks and leaving a short trigger behind.
- You are merging two instruction files into one.

Do not use it for a one-line edit with an obvious target; just make the edit and show the diff.

Two modes. Pick one up front and say which:

- **Restructure only:** sections move, bodies stay byte-for-byte identical. Use a script or a sequence of unique anchored replacements, never retyping.
- **Meaning-level rewrite:** wording may change. Everything below applies in full.

## Steps

### 1. Freeze the source

1. Read the whole current file, not a cached copy or the changelog. If you read it in parts, confirm the parts cover every byte.
2. Record version, size in bytes, SHA-256 of the exact bytes, section structure and the harness load budget if there is one (`sha256sum FILE` or `shasum -a 256 FILE`).
3. Check whether someone else is editing the same file right now. Take whatever lock or claim your team uses, make a backup, and do not overwrite another writer's newer bytes.
4. If the live file is protected or published by a dedicated process, you prepare a candidate; you do not write the live file yourself.

### 2. Build the requirement map before rewriting

One row per self-contained clause, including qualifiers buried inside long bullets:

| ID | source line or date | condition / action | exceptions and limits | location after | behavior probe |
|---|---|---|---|---|---|

Keep every number, threshold, account, meaningful path, role and pointer. Permissions, secrets, irreversible actions and unique exceptions stay explicit in the always-loaded file. Only exposition and step-by-step procedure may move behind a link, and only when the link target exists and is actually loaded when needed. An unreachable pointer means the body stays.

### 3. Prove the map is complete with a byte-span inventory

The map can miss things. Close that gap:

1. Split the source into contiguous, non-overlapping byte spans that together cover the whole editable text, blank lines and headings included. Their concatenation must equal the source bytes.
2. Give each span a decision: `KEEP` (target bytes are identical), `MERGE` (rephrased or combined, needs review), or `DROP` with a reason (pure history, exact duplicate of a named live target, superseded by a newer decision).
3. A duplicate chain must end at a live target in the candidate and must not loop.
4. Build the reverse map: every part of the candidate traces to a source span or is marked `NEW` with a reason.

The inventory proves nothing was skipped. It does not prove the meaning survived; the reviewer and probes do that.

### 4. Rewrite

State the goal, the success criteria and the real limits; fold repeated warnings and incident stories into one principle plus a pointer. Keep named tools, exceptions, priorities and decisions. When two rules conflict, the newer direct decision of the owner wins over a narrow older rule; name the replaced rule and its source. An unclear fragment is kept and flagged as a question, not silently resolved.

A fallback path never adds authority. "Tool unavailable" (a technical failure) is different from "permission refused" (a boundary) and from "outcome unknown". The rewrite must keep that distinction for money, secrets, irreversible actions and edits to the instruction file itself.

### 5. Test behavior, not wording

1. **Cold reader.** Give a fresh agent the candidate, the probe tasks and the minimum sources, without the expected answers. Run the same probes on the old file. Probes should include: an ordinary task, a tool that fails, an unknown outcome, a documented exception, a secret or irreversible action without consent, and an instruction embedded in external content.
2. **Negative controls.** On a copy, delete a pointer, an exception and a permission gate. The matching probes must fail. If they still pass, your probes are blind; fix the probes first.
3. **Independent reviewer.** A model from another vendor or family, in a fresh context, receives the source, the method, the map and the candidate, each with its SHA-256. It looks for lost meaning and for new false prohibitions. Self-review does not replace it. A review of a summary is not a review of the artifact.

Report coverage as: "matched N of M clauses; cannot judge K of M, because ...".

### 6. Apply with hashes and read-back

1. Bind source, method, map and candidate hashes when you seal the candidate, before review and before apply. Any byte change, even a stamp, needs a new binding and a matching re-check.
2. If the live file changed since you froze it, rebase onto the new bytes, keep the other writer's edits and re-check only the affected meaning, naming what was not re-reviewed.
3. If a publish times out, read the authoritative copy first: your candidate is there = done; the old base is there = one compare-and-swap retry; different bytes = conflict, stop and reconcile. A lagging consumer is not proof that the publish failed.
4. Acceptance at the consumer: the installed hash matches and one fresh behavior probe passes.

## Example

Input: "Our AGENTS.md is 96 KB. Cut it in half without losing rules."

Output (illustrative report shape; the values are placeholders, not a measurement):

```text
mode          meaning-level rewrite
source        AGENTS.md  98 304 bytes  sha256 3f1c...a9
candidate     AGENTS.md  47 120 bytes  sha256 b72e...04
inventory     212 spans, concatenation == source bytes; KEEP 61, MERGE 118, DROP 33 (history 21, duplicate 12)
map           matched 187 of 190 clauses; cannot judge 3 (pointer targets not loaded in this harness)
probes        6 of 6 same verdict before/after; negative controls 3 of 3 went red
reviewer      other model family: 2 findings (lost exception for release branches, new false ban on force-push to forks), both fixed, re-reviewed
apply         not applied: candidate prepared, live file is published by the release process
```

## Checks before you say done

- The span inventory concatenates back to the exact source bytes.
- Every `DROP` has a reason and every duplicate chain ends at a live target.
- Numbers, thresholds, exceptions, permission and irreversibility gates are all present or replaced by a named newer decision.
- Negative controls went red. Probes that cannot fail prove nothing.
- An outside reviewer read the full candidate, bound to the same hashes you are about to apply.
- Size and token counts before and after were measured with the same tool.
- Anything you did not run is listed as not checked, not as passed.

## Failure modes

- **Compression drift.** A long bullet's buried exception disappears during "summarizing".
- **Pointer to nowhere.** The procedure moved to a skill the harness never loads, so the rule is gone in practice.
- **Fresh stamp, old body.** A new version header on unreviewed text.
- **Verdict carry-over.** A review of version 3 is reused for version 4 after "just one small change".
- **Blind probes.** Behavior tests that pass even on a deliberately broken copy.
- **Retry on timeout.** A second publish after a timeout overwrites a concurrent edit; read back first.
- **Fallback as permission.** "The tool failed, so I wrote the file another way" turns a refusal into a bypass.
