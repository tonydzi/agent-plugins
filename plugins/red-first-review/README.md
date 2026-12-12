# red-first-review

A pull request adds guards and tests, everything is green, and nobody knows which guard the tests would miss if it were deleted. This skill makes a coding agent measure that instead of guessing.

**A test that has never been shown failing is a claim, not a check.**

## What the agent does

1. **Reads the whole touched files, not the diff,** and lists every place the PR's own reasoning applies to, including sibling call sites the PR did not touch.
2. **Gets the suite green on the PR branch** and checks any pre-existing failures on the base branch by name.
3. **Proves the test command reaches the file** with a canary edit that must turn the suite red.
4. **Neutralises each guard, one at a time,** runs the suite, restores the file, and records `killed` or `SURVIVED` per guard.
5. **Writes one finding per survivor** with a paste-ready test in the project's own style.
6. **Proves the new test is red for the right reason:** its mutant flips to `killed`, every other row stays the same, and the test passes on the PR as is.
7. **Says what it did not check** and posts the result as a review, not a comment.

## When it helps

- Reviewing a PR that adds a validation, a sanitiser, a redaction or a permission check.
- Someone says "this fix is covered by tests" and you want that measured.
- You wrote a regression test and want proof it fails without the fix.

Not for pure refactors, docs or dependency bumps.

## Example output

```
mutant                         verdict    killed by
redact at /run                 SURVIVED   nothing
redact at /run_stream          killed     test_run_stream_redacts_secret
root-path guard in store.py    killed     test_delete_refuses_root
```

The first row is the finding: removing that one line leaves the whole suite green.

## Install

Claude Code:

```
/plugin marketplace add tonydzi/agent-plugins
/plugin install red-first-review@agent-plugins
```

Codex:

```
codex plugin marketplace add tonydzi/agent-plugins
codex plugin add red-first-review@agent-plugins
```

Instructions only: the plugin ships one markdown skill and runs no code of its own. The agent uses `git`, your test runner and `gh`.

## License

MIT
