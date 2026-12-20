# safe-disk-cleanup

A full disk makes agents and people delete things that looked like junk and turned out to be the only copy. This plugin gives an agent a measure-first, prove-recovery-first routine for freeing space, so the only thing that shrinks is the clutter.

## What it does

- Measures the volume and the biggest branches before proposing anything, and reports what it could not read.
- Keeps a protected list by default: wallets, keys, passwords, photos, backups, version history, sync-conflict files.
- Requires a named, verified recovery source for every object before it is touched.
- Deletes only a batch the owner approved, re-checks it right before acting, and reports before and after on the same volume.

## Install

```
/plugin marketplace add tonydzi/agent-plugins
/plugin install safe-disk-cleanup@agent-plugins
```

Then ask: "the disk is full, find what takes space and free some safely".

## Example

Input: "Mac is at 98% full, free 50 GB."

Output: a table of the top branches with size, how it was measured, why it exists, proposed action, how to restore and approval status; a recovery check for each candidate; a request to approve one concrete batch; after approval, the same volume measured again with the real freed amount.

## Notes

Instructions only: no scripts, no network access, nothing is deleted without an explicit approval for the exact batch. Works with any agent that can read a SKILL.md and run shell commands.

License: MIT.
