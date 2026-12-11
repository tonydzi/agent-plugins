---
name: merged-branch-cleanup
description: "Clean up leftover git branches after commits and merged PRs without losing work: audit first, delete only branches whose tip SHA is provably in the default branch, write a restore file before deleting, and turn on delete_branch_on_merge so the mess stops. Use for 'clean up branches', 'remove merged branches', 'clean up after yourself'."
---

# Merged Branch Cleanup

Stop drowning in dead branches without deleting someone's unmerged work: audit every branch, delete only what is provably merged, keep a restore file, and fix the repository setting that created the mess.

## When to use

- After a PR is merged or after a series of commits, when temporary branches are left behind.
- The owner says "clean up branches", "clean up after yourself", "audit branches".
- Before a repository is shown to outsiders (a paper submission, a job application, a maintainer you are contacting).
- As a weekly routine across all repositories of one account.

Do not use it for disk space, for cleaning chat threads, or for repositories you do not own. Archived repositories are read-only: skip them.

## Root cause first

Most branch litter is not laziness. It comes from one switched-off repository setting: `delete_branch_on_merge`. With it on, GitHub deletes the head branch when a PR is merged. In the audit that produced this method the setting was off in 77 of 77 repositories. Turning it on is the real fix; the cleanup below only removes the backlog.

## Steps

### 1. List what exists (read only)

1. Repositories: `gh repo list <owner> --limit 1000 --json nameWithOwner,isArchived,defaultBranchRef`. Drop archived ones.
2. Branches per repository: `gh api repos/<owner>/<repo>/branches --paginate -q '.[] | [.name, .commit.sha] | @tsv'`.
3. Never consider the default branch or protected names: `main`, `master`, `gh-pages`, `release*`, `production`, `develop`, and any branch with branch protection. `gh-pages` often serves a live site.

### 2. Give every other branch one verdict

For each branch, collect:

- `ahead_by`: `gh api repos/<owner>/<repo>/compare/<default>...<branch> -q .ahead_by`
- open PRs: `gh pr list --repo <owner>/<repo> --head <branch> --state open --json number`
- merged PRs: `gh pr list --repo <owner>/<repo> --head <branch> --state merged --json number,headRefOid,baseRefName,mergedAt`

Verdicts:

| Verdict | Rule | Action |
|---|---|---|
| `SAFE-MERGED` | `ahead_by` is 0: no commit beyond the default branch | may delete |
| `SAFE-PR-MERGED` | a PR from this branch was merged into the default branch AND the branch tip SHA equals that PR's `headRefOid` | may delete |
| `KEEP-OPEN-PR` | an open PR uses the branch | keep |
| `KEEP-UNMERGED` | anything else, including a merged PR whose `headRefOid` differs from the current tip | keep, report |

The squash-merge trap: with squash or rebase merges, the branch commits never enter the default branch as they are, so `ahead_by` stays above zero forever. The tempting rule "it has a merged PR, so delete it" then destroys commits pushed to the branch after the merge. In the source audit 60 of 69 deletion candidates had `ahead_by > 0`; only the tip SHA comparison proved that no work would be lost. Decide by SHA equality, never by commit counts.

### 3. Write the restore file before deleting

One line per branch you intend to delete: `<owner>/<repo> <branch> <tip-sha>`. Save it outside the repositories, for example `branch-cleanup-<date>-restore.txt`. Write it before the first deletion, not after.

Restore one branch: `gh api repos/<owner>/<repo>/git/refs -f ref=refs/heads/<branch> -f sha=<tip-sha>`.

### 4. Get the go-ahead

Deleting is destructive. Show the owner the counts per verdict and the restore file path, and get an explicit yes unless the owner already asked for exactly this cleanup. For 10 or more branches always send one confirmation line: "Deleting N branches in M repositories, restore file: <path>. Confirm?"

### 5. Delete only `SAFE-*`

`gh api -X DELETE repos/<owner>/<repo>/git/refs/heads/<branch>`

Re-read the tip SHA right before each delete; if it changed since the audit, skip the branch and mark it `KEEP-UNMERGED`.

### 6. Fix the root

For every non-archived repository: `gh api -X PATCH repos/<owner>/<repo> -F delete_branch_on_merge=true`. Do the same for every new repository on the day it is created.

### 7. Local clones

In each clone you work in:

- `git fetch --prune`
- `git branch --merged <default>` lists local branches already in the default branch. Delete them with `git branch -d <branch>` (lowercase `-d` refuses unmerged work; never use `-D` here).
- `git worktree list`: report extra worktrees; do not remove one that has uncommitted changes.

### 8. Your own litter from this session

Temporary branches made for one check, draft workflow files, scratch files: remove them in the same session, after the check is done. A branch created for one check dies with that check.

## Example

Input: "clean up the branches in my account".

Output:

```text
Non-default branches: 88 in 13 repositories
SAFE-* (deletable): 69, of which 60 have ahead_by > 0 and were proven safe by tip SHA
KEEP-* (kept): 19, listed below with age and commits not in the default branch
Restore file: branch-cleanup-<date>-restore.txt (69 lines, written before deleting)
After confirmation: deleted 69. Second audit: SAFE-* = 0.
delete_branch_on_merge: now true in every non-archived repository.
```

These counts come from the audit that produced this method; your run reports its own.

## Checks before you say done

- A second audit after deletion shows `SAFE-*: 0`.
- The restore file exists and has exactly one line per deleted branch.
- No branch with a `KEEP-*` verdict disappeared.
- `gh api repos/<owner>/<repo> -q .delete_branch_on_merge` prints `true` for every non-archived repository.
- The report shows the commands and their output, not the word "cleaned".

## Failure modes

- Treating a merged PR as proof of a safe delete after a squash merge. Only tip SHA equality is proof.
- Deleting first and writing the restore file later, or not at all.
- Deleting `gh-pages` or another protected name and taking a live site down.
- Using `git branch -D` locally, which deletes unmerged work without a warning.
- Silently deleting `KEEP-UNMERGED` branches because they "look old". Age is not a verdict; report them and let the owner decide.
- Cleaning the backlog but leaving `delete_branch_on_merge` off, so the litter returns next week.
- Touching repositories you do not own.
