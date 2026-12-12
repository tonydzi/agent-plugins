# package-as-product

A snippet that solved your problem goes public, and a stranger cannot tell what it is for, how to check it works, or whether it is safe to run. This skill makes a coding agent package a tool, fix or script so a first-time reader can trust it and use it without asking.

## What the agent does

1. **Names the reader and the format** in one line: what is being shipped, who will use it, gist or repository. If the only user is you, it stops: no packaging needed.
2. **Writes the README in a fixed order:** one-line purpose, the pain in the sufferer's own words, measured numbers, a 30-second self-diagnosis, how it works with real output, safety contract, step-by-step install with a "how to tell it works" check, a short skeptic's FAQ, license.
3. **Makes the code readable without reading the body:** a header docstring (why, what, safety contract, usage, config), comments that explain why rather than what, a built-in `--selftest`, a pure core function, zero dependencies where possible.
4. **Runs a publish gate:** selftest run now, a clean-slate run, a leak scan by tool on exactly the files that will be published, a second independent scanner, false positives named with a count, and a check after the push that what arrived is what was meant.
5. **Ends with a one-line verdict:** packaged, or not ready and what is missing.

## When it helps

- Turning an internal fix or script into a public gist or repository.
- Preparing a contribution for a catalog, an awesome-list or another project.
- Reviewing a pack before release for "would a stranger understand and trust this?"

## Example verdict

```
packaged: workdir-guard · README 9/9 blocks · selftest PASS · leak scan 0 findings (2 tools) · format: repo
```

## Install

Claude Code:

```
/plugin marketplace add tonydzi/agent-plugins
/plugin install package-as-product@agent-plugins
```

Codex:

```
codex plugin marketplace add tonydzi/agent-plugins
codex plugin add package-as-product@agent-plugins
```

Instructions only: the plugin ships one markdown skill and runs no code of its own. The agent uses `git`, `gh` and whatever secret scanners you already have.

## License

MIT
