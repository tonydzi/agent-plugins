---
name: memory-index-tidy
description: "Tidy an always-loaded agent memory index (MEMORY.md or similar) without losing recall: trim it, archive closed items, fold topics into hub notes, restore dropped pinned lines and give orphan notes a pointer. Use when the index is bloated, near its size limit, or notes on disk are never found."
---

# Memory index tidy

An always-loaded index is not just a file. It is rent paid on every turn. When it passes the loader's limit, the tail is cut without any error, so a bloated index is not "a bit worse": it loses memory. Tidying it is about safety, not neatness.

The limit depends on your harness; look it up. The setup this method comes from cuts at 25 KB and starts tidying at a soft line of 15 KB or 110 lines.

## When to use

- The index is near or over its size or line limit, or a size check has turned red.
- Notes exist in the memory folder that nothing links to.
- Someone asks to clean up, shrink or reorganise the agent's memory index.

Not for: rewriting rules files such as CLAUDE.md or AGENTS.md (those hold instructions, not pointers).

## Terms

- **Index**: the one file loaded into every session, one line per note.
- **Note**: a separate file with one topic, linked from the index. Its `description` field (or first line) says what it is.
- **Hub**: a note that gathers the pointers for one topic.
- **Archive index**: a second list of pointers that is not loaded. It costs no context but keeps notes reachable.
- **Pin**: a line that must stay in the live index.
- **Orphan**: a note that no index or hub links to. The data is not lost, it is unreachable, which for recall is the same thing.

## Steps

1. **Check ownership before any write.** Agent memory folders often mix your own indexes, synced copies owned by another machine, and throwaway worktree folders, and they look alike. Write only to indexes you can show are yours (a declared list, project config, or the user's answer). Writing to another writer's copy gives two writers on one file and someone's memory is lost. Unknown owner: stop and say so.
2. **Measure, change nothing yet.** Record `wc -c` and `wc -l` of the index, the notes that nothing links to, and links that point to missing files. Back up the index.
3. **Cover orphans mechanically.** For each orphan add one pointer to the archive index. Copy the hook from the note's own `description`; do not invent one. This costs nothing in the live budget.
4. **Bring home notes written elsewhere.** If sessions run in worktrees or other project folders, their notes are invisible to the home index. Copy them in (leave the originals) and add archive pointers. If a file with the same name and different content already exists, save the copy as `<slug>.from-<source>.md`, merge the two by hand, then remove the parked copy.
5. **Fold a topic into a hub.** A topic with three or more related live lines and no hub gets one. Decide which line goes where first, then move the lines byte for byte. Do not paraphrase while moving: rewriting a hook "while you are at it" is how the distinguishing detail disappears. Afterwards check that every moved note is still findable through the index or a hub; if any is not, write nothing.
6. **Judge what stays live.**
   - Live: only a standing rule that can matter in a session that did not open the hub.
   - Archive: closed one-off items, finished projects, retired tools.
   - Before archiving, search the note for `pending`, `BLOCKED`, `TODO` and warning marks. Unfinished work goes to the task board, not to the archive.
   - Unsure whether it is live: keep it. Cutting too much costs more than cutting too little.
   - A cut-off hook (a sentence that ends mid-phrase) is a defect, not compactness: rebuild it from the note's description.
7. **Verify, then say done.** Re-measure with the same commands as in step 2 and check the pins.

## Example

Input: "Clean up the memory index, it warns about size."

Output (illustrative numbers):

```
Index: MEMORY.md, owned by this machine
Before: 27 KB, 140 lines, 12 orphan notes
After: 13 KB, 88 lines, 0 orphan notes
Moved: 31 lines into 4 hubs (verbatim), 21 closed items to MEMORY-archive.md
Pins: all present
Broken links: 0
Left for you: 2 notes with the same name and different content, parked side by side
```

## Checks before you say done

- Size and line count are under your limit, measured by a command after the last write.
- Every pinned line that belongs to this index is present.
- Every note is reachable from the live index, a hub or the archive index; no link points to a missing file.
- No line was paraphrased while being moved (compare with the backup).
- The diff touches only indexes you own. Your own report about your own work is not proof.

## Failure modes

- **A pin from another machine.** A shared pin list may name notes that exist only elsewhere. The alarm never clears and "restoring" the line creates a dead link. A pin applies only if its note file sits next to this index.
- **A generated file counted as an orphan.** A file that a checker rewrites on every run becomes a task that can never be closed. Exclude it.
- **A red light that is always red** teaches everyone to ignore red. An alarm with no reachable green state is a bug in the alarm.
- **A long header comment.** A size check measures every line, so one long changelog comment at the top can turn the index red on its own.
- **CRLF line endings** add one character to every line in some checkers. Reading with universal newlines and writing plain `\n` silently rewrites the whole file and shows a fake diff on synced copies. Keep the original line endings.
- **A logged-out headless agent** may print an error and still exit 0. Check its output, not only the exit code.
- **Paths that start with `-`** are read as flags by many tools: write `./-name`.
