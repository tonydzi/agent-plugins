# merged-branch-cleanup

Dead git branches pile up after every merged PR, and the usual cleanup rule silently deletes work after squash merges. This skill makes a coding agent clean up branches safely and switch off the source of the mess.

## What the agent does

1. **Audit, read only.** Lists repositories and branches with the GitHub CLI and skips archived repositories, the default branch and protected names such as `gh-pages`.
2. **One verdict per branch.** `SAFE-MERGED` (nothing beyond the default branch), `SAFE-PR-MERGED` (merged PR and the branch tip SHA equals the merged head SHA), `KEEP-OPEN-PR`, `KEEP-UNMERGED`.
3. **Restore file first.** One line per branch to delete, with its tip SHA, written before any deletion.
4. **Confirmation.** Shows counts and the restore file; 10 or more deletions always get one explicit confirmation line.
5. **Delete only `SAFE-*`.** Re-reads the tip right before each delete.
6. **Root fix.** Turns on `delete_branch_on_merge` in every non-archived repository.
7. **Local clones.** `git fetch --prune`, `git branch -d` for merged branches, worktrees reported, never force-deleted.

## Why the SHA check matters

With squash or rebase merges the branch commits never land in the default branch as they are, so `ahead_by` stays above zero forever. "It has a merged PR, delete it" then destroys commits pushed after the merge. In the audit behind this method, 60 of 69 deletion candidates had `ahead_by > 0`, and `delete_branch_on_merge` was off in 77 of 77 repositories.

## When it helps

- After merged PRs leave temporary branches behind.
- Before showing a repository to outsiders.
- A weekly cleanup across one account's repositories.

It is the wrong tool for disk space or for repositories you do not own.

## Install

Claude Code:

```text
/plugin marketplace add tonydzi/agent-plugins
/plugin install merged-branch-cleanup@agent-plugins
```

Any other agent (Codex, Cursor, Gemini CLI): copy `skills/merged-branch-cleanup/SKILL.md` into the directory your agent loads skills or rules from. The skill is plain markdown and uses only `git` and the GitHub CLI `gh`.

## Use

Ask the agent: `clean up merged branches in <owner>`, or invoke the skill by name.

## Contents

- `skills/merged-branch-cleanup/SKILL.md`: the method, checks and failure modes.
- `.claude-plugin/plugin.json`: plugin manifest.

The plugin ships no scripts and no telemetry. Network use is limited to the `gh` calls against your own repositories.

## License

MIT
