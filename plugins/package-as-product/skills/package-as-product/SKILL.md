---
name: package-as-product
description: "Package a tool, fix or script for strangers instead of shipping a snippet: README in a fixed nine-block order, self-explaining code with a built-in selftest, and a publish gate with two leak scanners and a post-push check. Use for 'publish this', 'make this a gist', 'package it properly', 'prepare this contribution'."
---

# Package as product

A snippet solves its author's problem. A product solves the problem of a stranger who sees it for the first time, does not know the context, and will not ask. Whatever you publish is judged as a sample of your work, so package it for that stranger.

## When to use

- An internal fix, script or tool is about to become a public gist or repository.
- A contribution is being prepared for a catalog, an awesome-list or another project.
- A pack is about to be released and nobody has asked "would a stranger understand and trust this?"

Not for: something only you will ever use. If the reader is "us", skip this skill.

## Steps

### 0. Name what, for whom, in what format

Write one line before anything else: the artifact, the stranger who will use it (who they are, what hurts), and the format: gist, repository, or a file posted into a thread. Format follows size: snippet-sized goes to a gist; something that will grow or invite contributions goes to a repository.

### 1. README is the product

The stranger reads the README, not the code. Use this order:

1. **One bold sentence:** what it is and which pain it removes.
2. **The pain with recognisable symptoms,** in the words a sufferer would search for ("my agent ignores its instructions file", "my history disappeared"), not your internal vocabulary.
3. **Numbers:** why the pain is real. Only numbers you measured; a table beats a paragraph. Mark anything unverified as such in the text.
4. **30-second self-diagnosis:** one command or one place to look, so the reader can tell it is their problem.
5. **How it fixes it:** the mechanism in plain words, plus a real example of its output.
6. **Design choices and safety contract:** why it is safe inside someone else's setup. Does it fail open or closed? Any dependencies? What does it never do?
7. **Install step by step,** per OS, with copy-paste blocks and a "how to tell it works" check.
8. **FAQ:** the three to five questions a skeptic will ask.
9. **License and attribution.**

### 2. Code is the product

- **Header docstring:** why this exists, what it does, safety contract, usage, config. A reader should understand the file without reading its body.
- **Comments explain why, not what.** Every non-obvious move gets its reason, ideally the failure that taught it ("PowerShell 5.1 pipes prepend U+FEFF; this exact byte broke two tools").
- **Built-in `--selftest`:** fixed cases, PASS or FAIL, exit 0 or 1, so the reader can check it before installing. Where it fits, add `--check <input>` for a dry run on one case.
- **Pure core function** with no I/O or environment access, so it is testable and portable.
- **Zero dependencies and one file** where possible; English; generic names.

### 3. Publish gate

Run every item; none may be skipped silently.

- `--selftest` run now and PASS, not "it passed earlier".
- A run from a clean slate: an empty folder, none of your local config. It must fail politely, not with a traceback.
- **Leak scan by tool, not by eye,** on exactly the files that will be published (filter by `git ls-files`, or scan the pushed tree), so local junk does not inflate or hide the count. Eyes do not read hundreds of files.
- **A second, independent scanner.** An empty result from one tool is not "clean". In one release the first scanner found 117 findings in 58 pushed files (hostnames, a LAN address, live chat ids, an internal server name), and a second scanner on the same tree found 58 more that the first could not see (handles, machine names, people's names in file slugs).
- **Fix the source, not the copy.** If the pack is generated from another tree, a fix made only in the published copy comes back on the next release.
- **Name false positives out loud, with a count:** public vendor variable names such as `ANTHROPIC_API_KEY`, documentation-only addresses from RFC 5737 or RFC 3849, your own published links, a detector's own fixtures. A hidden false positive costs more than a found leak: a gate that is always red stops being read.
- **Numbers in the README** each have a source; unverified ones are marked.
- **After the push, check what arrived:** file sizes and contents on the remote. Some update commands report success without changing an existing file.
- **Catalogs and awesome-lists:** read their CONTRIBUTING in full and submit in exactly their format.

### 4. Verdict

One line in the report, either

`packaged: <artifact> · README 9/9 blocks · selftest PASS · leak scan clean (2 tools) · format <gist|repo>`

or an honest `not ready: <what is missing>`. Half-finished work does not go out.

## Example

Input: a short shell hook that warns when an agent writes outside its working folder, currently pasted in a chat thread.

Output: a repository with a README in the nine-block order (pain: "my agent edited files in another project"; self-diagnosis: one `grep` over the agent's log), the hook rewritten with a header docstring, a pure `is_outside(path, root)` core and a `--selftest` with fixed cases; gate results listed; verdict line `packaged: workdir-guard · README 9/9 blocks · selftest PASS · leak scan clean (2 tools) · format repo`.

## Checks before you say done

- The one-line "what, for whom, format" exists, and the reader is not just you.
- README has all nine blocks in order, and the install section ends with a "how to tell it works" check.
- `--selftest` was run in this session and passed.
- A clean-slate run failed politely or succeeded.
- Two different leak scanners ran on exactly the published files; findings are fixed at the source; false positives are named with a count.
- Every number in the README has a source or is marked unverified.
- The remote copy was read back after the push.
- The verdict line is in the report.

## Failure modes

- **Snippet shipped as is:** code plus two lines of text, and nobody can tell what it is for.
- **Internal vocabulary in the pain section,** so the people who have the problem never find it.
- **Leak check by eye,** or by one scanner treated as proof of absence.
- **Scanning the working folder instead of the published files,** which counts local junk or misses what was actually pushed.
- **Fixing the generated copy** instead of its source, so the leak returns next release.
- **Invented or rounded-up numbers** in the README.
- **"Pushed" taken as "arrived":** the remote file was never read back.
- **Selftest that cannot fail:** cases that pass whatever the code does. Break the core once and confirm the selftest goes red.
