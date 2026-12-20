---
name: safe-disk-cleanup
description: Free disk space safely. Measure first, protect irreplaceable data, prove a restore path for each object, then delete only an approved and re-verified batch. Use when a disk or volume is full.
---

# Safe disk cleanup

A full disk pushes people to delete whatever looks big or old, and the "cache" they remove is sometimes the only copy of a document. This skill finds what takes space, keeps what matters and frees only a verified amount. It never grants permission to delete: approval comes from the owner, per batch.

## When to use

- The user says the disk is full, asks to free space, or a volume is nearly out of room.
- A migration left an old staging copy and nobody knows what is safe to drop.
- You are about to move or remove many files and want a recovery check first.

Do not use it for a single file the user named and approved.

## Steps

1. **Measure first.** Read the free space of the volume, then the top-level folders, then the largest branches inside them. Do not guess paths from another machine; take real roots from the environment and the mounted disks. Separate logical size, blocks actually used, shared blocks or snapshots, and cloud placeholders that take no local space. Do not count nested folders twice. Note every permission error: no access is not zero size.
2. **Stream big trees.** For millions of files write a manifest to disk with counters and per-file hashes, keep resumable checkpoints, and print only a summary, a bounded sample and the manifest path.
3. **Apply the protected list.** By default exclude wallets and their stores, seeds, keys, passwords, SSH keys, keychains, photos, backups, original-file archives, version-history folders, sync-conflict files and any folder the user marked. Read only safe metadata for these; never print or hash secrets. A stronger local rule or user exclusion wins.
4. **Do not trust names.** `cache`, `tmp`, `old` or a large size do not prove an object is disposable; it may hold the only document, an app state or a model. Removing an app and removing its data are separate decisions.
5. **Check repositories before touching them.** Look for uncommitted and untracked files, stashes, local branches, tags, commits not on any remote ref, commits reachable only through the reflog, extra worktrees, unfinished merges or rebases, submodule data and local large-file objects. A stale remote ref does not prove the server has a copy. Without a confirmed remote copy and saved unique state, a repo is not recoverable by cloning.
6. **Prove recovery per object.**
   - Name the restore source and check it is reachable. Another copy on the full volume can make things worse; use a verified copy or an approved other disk.
   - Ordinary files: compare the full listing, sizes and SHA-256. Archives: read them and test-extract into a separate folder.
   - SQLite: take a consistent snapshot with the backup API or stop the owner cleanly; do not copy only the `.db` while a WAL file has data. Record key table counts from the same snapshot, restore it elsewhere, run `integrity_check` and compare. A backup file existing is not proof.
   - Caches: show how the owning app rebuilds exactly this cache, quit the app normally, never delete a live database.
7. **Unfinished migration.** Compare the old staging copy with the live source and target using a file manifest; size and mtime help pick but do not prove equality. Copy only missing regular files, never follow symlinks, never overwrite, never use mirror or delete modes of rsync or robocopy, create the target as new-file-only, then compare SHA-256 and re-read. On mismatch keep the source and flag the conflict. Never delete a staging folder wholesale; decide each leftover separately.
8. **Present the batch.** Show a table: object, size and how measured, why it exists, proposed action, how to restore, approval status. List exact objects, the count of files including nested ones, expected effect and the rollback. Ask for approval of this concrete batch, not for general permission.
9. **Re-verify, then act.** Right before each batch re-check the manifest, the recovery coverage of every selected object, and that nothing active or foreign writes there. Repeat before every later batch of a long run. If the source, target, file set, owning process or recovery state changed, stop that operation, keep the remainder and rebuild the evidence. If the approved scope changed, get new approval for the new batch.
10. **Sync warning.** A delete inside a synced folder can propagate to every device. Check the sync link first. Do not empty the whole trash, run `rm -rf`, bypass guards or change schedules and retention during a one-off cleanup.
11. **Measure again.** Measure the same volume the same way. Moving to the trash on the same disk usually frees nothing. Report separately the size of what you deleted and the change in free space; do not credit your work for background cleanup, snapshots or new writes, and do not promise the two numbers match.

## Checks before you say done

- Free space was measured before and after with the same method and the numbers are in the report.
- Every deleted object had a named, verified restore path or was explicitly approved as unrecoverable.
- The approval named this exact batch, and the batch was re-verified right before it ran.
- Nothing on the protected list was touched; no secret was printed or hashed.
- Permission errors and skipped paths are listed, so incomplete coverage is visible.
- A check done on one OS is not called a check of another OS.

## Failure modes

- Unknown recovery: keep the object and say why.
- Copy error during a migration: the source stays intact, the conflict is flagged.
- Count of freed bytes does not match free space: report both, explain the likely cause (snapshots, trash on the same volume, background writes), do not hide the gap.
- Output too large: write a manifest file and print only the summary.
- No access to a branch: the audit is partial; say so instead of treating it as empty.

## Example

Input: "The laptop is 97% full. Free about 40 GB."

Output (short):

| Object | Size (method) | Why it exists | Action | Restore | Approval |
|---|---|---|---|---|---|
| Old build output folder | 18 GB (du, blocks) | rebuilt by the build tool from lockfile | delete | rebuild, lockfile present | pending |
| Old staging copy of a project | 12 GB (manifest) | partial migration | copy 3 missing files, keep rest | SHA-256 matched | pending |
| Photo library | 60 GB | personal | protected, skipped | n/a | n/a |

Then: "Approve deleting the first row only (4,120 files)?" After approval and a re-check: free space went from 3% to 8% on the same volume; 17.6 GB deleted; the gap to 18 GB is explained.
