---
name: seams-first-spec
description: Write a short, verified spec before a multi-file change. Check every real path, fix only the seams where two workers could diverge, give each file one owner, pick review depth by cost of error, and hand off without touching code.
---

# Seams-first spec

Parallel agents and multi-file changes fail at the joints: two workers write the same file, a JSON field gets renamed on one side only, a plan cites a path that does not exist. This skill produces a small spec that pins down exactly those joints before anyone writes code. It never edits working code itself.

## When to use

- The change touches 3 or more files, or changes a boundary between modules, services, a database or a message format.
- There is a risk of two writers on one file or of breaking backward compatibility.
- You are about to split work across several agents or sessions.

Do not use it for a typo, a local bug in one file, or when an approved spec already exists: go straight to the fix and a failing test. In the source pilot on 10 simple one-or-two-file tasks, the spec-first chain scored the same as a single agent (8/10 vs 8/10, N=10), so without a real seam or 3+ files it only adds cost.

## Input and output

- Input: the task statement and read access to the current repository.
- Output: a spec, in the reply or in the task file, with five parts:
  1. route (review depth, see step 2);
  2. map of existing files involved and any second writer to them;
  3. seams and contracts: file names, function or CLI signatures, JSON or SQL shapes, exit codes, invariants;
  4. a table of non-overlapping work packages, each with its own verification command;
  5. three ways this could fail, and the rollback.

## Steps

1. **Read the real code first.** Open the actual entry points, callers, configs and existing tests. Do not trust file names. Search for an existing script that already does the job, and for any other process that writes to the same files (`grep -rn`, `git log -- <path>`).
   - Check that every path in the plan exists (`ls`, `test -e`). For a new module, check that the parent directory exists and mark it `[new file]`.
   - A made-up path or a verification command that does not run is a hard BLOCK on the plan.
2. **Pick review depth by the cost of a mistake**, using the files you just checked:
   - **Direct** (one author, no review): interface is clear and risk is low. Five lines of verified seams, done.
   - **Reviewed** (author plus one model from another vendor): there is a disputed seam or a migration. Write the plan and send it to a different model family for review.
   - **Council** (2 or 3 model families): high cost of error or an architecture chosen from scratch. Collect 2 or 3 independent proposals, compare them on evidence, reject the weak ones with a stated reason.
3. **Pin down only the real seams.** Describe the places where two parallel workers could diverge: file ownership (one file, one owner), signatures, data formats, return codes, invariants. Leave internals of a single module to whoever implements it.
4. **Review the plan through three lenses before handing it over:**
   - Feasibility: do all paths, dependencies and verification commands really exist?
   - Completeness: are edge cases, errors, tests and rollback covered?
   - Scope: does the plan stay inside the request, and is it the simplest thing that works?
5. **Hand off without writing code.** The output is the spec and its work packages, for one implementer or for several.

## Example

Input: "Add a CSV export next to the existing JSON export in the report tool."

Output (Direct route):

```text
Route: Direct (one seam, low risk)
Files: src/report/export.py (exists, owner: worker A)
       src/report/cli.py (exists, owner: worker A)
       tests/test_export_csv.py [new file], parent tests/ exists
Seam: export(rows, fmt) -> str; fmt in {"json","csv"}; unknown fmt raises ValueError
       CLI flag --format csv|json, default json (backward compatible)
Package A: export.py + cli.py + test, verify: pytest tests/test_export_csv.py
Risks: 1) commas inside fields -> use the csv module, not string join
       2) default changes and breaks old callers -> default stays json
       3) a second writer to export.py -> git log shows none in 90 days
Rollback: revert one commit
```

## Checks before you say done

- Every existing path and verification command in the plan was checked live in this workspace; every new module has a checked parent and the `[new file]` mark.
- No file is assigned to two writers in the package table.
- For the Reviewed and Council routes, the other model family's review is attached verbatim.
- Anything you could not verify is marked `unverified`, not silently included.

## Failure modes

- **Trusting names.** Planning from file names instead of opening the files produces seams that do not exist.
- **Spec as a novel.** Describing module internals instead of only the joints wastes the implementer's time and goes stale.
- **Two owners per file.** Two parallel workers on one file overwrite each other; split the file or serialize the work.
- **Council for everything.** Running several models on a one-file fix costs more and, per the pilot above, did not improve results.
- **Architect writes code.** Once the spec author starts editing working files, nobody reviews the plan. Keep this step read-only.
