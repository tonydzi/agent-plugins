# agent-plugins

One catalog for my agent plugins. Add it once, then install any plugin from it by name.
The catalog includes plugins maintained here under `plugins/` and plugins
maintained in separate repositories.

## Install

Claude Code:

```
/plugin marketplace add tonydzi/agent-plugins
/plugin install break-it-first@agent-plugins
```

Codex:

```
codex plugin marketplace add tonydzi/agent-plugins
codex plugin add break-it-first@agent-plugins
```

Replace `break-it-first` with any name from the table.

## Plugins

| Plugin | What it does | Source |
| :- | :- | :- |
| `break-it-first` | After an agent builds something, it runs it live, breaks it on purpose and asks rival models to attack it before saying done. | [tonydzi/break-it-first](https://github.com/tonydzi/break-it-first) |
| `secondop-panel` | Second opinion from reviewer models of different labs, quorum counted by model family. | [tonydzi/secondop-panel](https://github.com/tonydzi/secondop-panel) |
| `agent-leash` | LEASH-8 scorecard: 24 statements across 8 control domains, a band and the three cheapest missing controls for an agent setup. | [tonydzi/agent-leash](https://github.com/tonydzi/agent-leash) |
| `rules-as-files` | Keep rules for people and agents as one markdown file per rule, with an index line in CLAUDE.md or AGENTS.md. | [tonydzi/claude-bible](https://github.com/tonydzi/claude-bible) |
| `claw-retro` | End-of-session retrospective: what was built, what to keep, where each rule lives, and a ready /compact block. | [tonydzi/claw-retro](https://github.com/tonydzi/claw-retro) |
| `compact-canon` | Prints a filled 7-header block to paste after /compact so decisions, paths and values survive. | [tonydzi/compact-canon](https://github.com/tonydzi/compact-canon) |
| `sqlite-graph-memory` | Recall workflow for linked markdown notes through a separately configured sqlite-graph-memory MCP server. | [tonydzi/sqlite-graph-memory](https://github.com/tonydzi/sqlite-graph-memory) |
| `charm-os` | Stop hook that records each turn in a local SQLite file, plus decision memo and trace eval skills. Needs python3. | [tonydzi/charm-os](https://github.com/tonydzi/charm-os) |
| `bay-area-ai-events` | Pulls Bay Area AI events from the Cerebral Valley sheet, 22 Luma calendars and 4 web feeds into one deduplicated ICS file with 14 and 7 day reminders. Needs Python 3.9+. | [tonydzi/bay-area-ai-events](https://github.com/tonydzi/bay-area-ai-events) |
| `pr-silence-gate` | Hook and CLI check that stop an agent from posting a third unanswered comment on someone else's PR or issue. Needs Python 3.9+ and gh. | [tonydzi/pr-silence-gate](https://github.com/tonydzi/pr-silence-gate) |
| `transcript-quote-check` | Checks every quote in a follow-up or recap against the call transcript and makes each 'you said' line be confirmed. Needs Python 3.9+. | [tonydzi/transcript-quote-check](https://github.com/tonydzi/transcript-quote-check) |
| `apple-photos-trips` | Read-only Apple Photos metadata reader for macOS: select photos by date, GPS radius or UUID and group them into trips. Needs Python 3.9+. | [tonydzi/apple-photos-trips](https://github.com/tonydzi/apple-photos-trips) |
| `argument-map` | Turns any hypothesis into an argument map, not a verdict: five lenses, evidence ratings, one HTML page. Needs Python 3.9+. | [tonydzi/argument-map](https://github.com/tonydzi/argument-map) |
| `fluff-scan` | Offline scanner that marks filler, bureaucratese, unsupported praise and AI-slop markers in English and Russian text. Needs Python 3.9+. | [tonydzi/fluff-scan](https://github.com/tonydzi/fluff-scan) |
| `skill-shelf-guard` | Zero-LLM linter for agent skill folders: broken frontmatter, duplicate keys, name collisions, sync-conflict copies, secret literals. Needs Python 3.9+. | [tonydzi/skill-shelf-guard](https://github.com/tonydzi/skill-shelf-guard) |
| `five-whys-root-cause` | Root-cause a defect that keeps coming back: five whys with evidence at every step. | [`plugins/five-whys-root-cause/`](plugins/five-whys-root-cause/) |
| `prove-build-works` | Prove a build works before saying done: live data, break it on purpose, rerun. | [`plugins/prove-build-works/`](plugins/prove-build-works/) |
| `session-handoff` | Hand a task to another agent session or machine without losing state. | [`plugins/session-handoff/`](plugins/session-handoff/) |
| `simplest-build-first` | Pick the smallest working implementation and define when to expand it. | [`plugins/simplest-build-first/`](plugins/simplest-build-first/) |
| `mcp-liveness-check` | Verify an MCP connector with evidence from transport through tool output. | [`plugins/mcp-liveness-check/`](plugins/mcp-liveness-check/) |
| `instruction-file-revision` | Shorten instruction files while checking that every requirement still holds. | [`plugins/instruction-file-revision/`](plugins/instruction-file-revision/) |
| `finite-batch-job` | Schedule a finite batch in small runs with retries, progress tracking and a stop condition. | [`plugins/finite-batch-job/`](plugins/finite-batch-job/) |
| `commitment-ledger` | Record who promised what, keep the source and follow up when commitments are due. | [`plugins/commitment-ledger/`](plugins/commitment-ledger/) |
| `new-rule-intake` | Deduplicate a new standing rule, route it to the right file and add a check that it loads. | [`plugins/new-rule-intake/`](plugins/new-rule-intake/) |
| `slow-machine-triage` | Measure and isolate what makes a developer machine slow, hot or memory-constrained. | [`plugins/slow-machine-triage/`](plugins/slow-machine-triage/) |
| `scheduled-agent-cost-cut` | Measure token costs for a scheduled agent and verify savings after changing one job. | [`plugins/scheduled-agent-cost-cut/`](plugins/scheduled-agent-cost-cut/) |
| `seams-first-spec` | Specify shared interfaces, ownership and rollback before a multi-file change. | [`plugins/seams-first-spec/`](plugins/seams-first-spec/) |
| `external-tool-verdict` | Trial a third-party tool in a sandbox and decide whether to adopt it. | [`plugins/external-tool-verdict/`](plugins/external-tool-verdict/) |
| `merged-branch-cleanup` | Verify branch tips are merged before cleaning up Git branches. | [`plugins/merged-branch-cleanup/`](plugins/merged-branch-cleanup/) |
| `safe-app-restart` | Restart a single unresponsive app while preserving resumable state. | [`plugins/safe-app-restart/`](plugins/safe-app-restart/) |
| `shell-guards` | PreToolUse hook and CLI with seven guards for risky shell commands: lost exit codes behind a pipe, zsh word splitting, bare `cd`, whole-disk searches, heredoc-mangled code, destructive commands, writes outside the workspace. Warns by default, blocks only what you switch on. Needs Python 3.9+. | [`plugins/shell-guards/`](plugins/shell-guards/) |

Nine plugins ship Python code that runs on your machine:

- `charm-os`: a Stop hook that runs locally and sends nothing over the network.
- `pr-silence-gate`: a PreToolUse hook that runs before every shell command and makes read-only GitHub calls through `gh`.
- `shell-guards`: a PreToolUse hook that runs locally before every shell command and sends nothing over the network.
- `bay-area-ai-events`: scripts that read public web pages.
- `transcript-quote-check`, `apple-photos-trips`, `argument-map`, `fluff-scan` and `skill-shelf-guard`: local scripts, no network.

All other plugins are instructions only: they ship markdown skills and no code.

## Coming next

- `claude-memory-tidy`: keeps an agent memory index short and closes outdated records by fields. Waiting for path cleanup in its tests and scripts.
- `lambda-cloud-mcp`: lets an agent check Lambda Cloud GPU prices and availability. Waiting for version 0.1.1 on PyPI.

## How it works

`.claude-plugin/marketplace.json` (Claude Code) and `.agents/plugins/marketplace.json` (Codex)
describe the same plugins for their respective clients. A source can point to:

- The `plugin/` folder of an external repository on its `main` branch.
- The root of an external repository, as with `charm-os` and `bay-area-ai-events`.
- A directory in this catalog under `plugins/<name>/`.

## License

[MIT](LICENSE.md) for this catalog. See each plugin's source for its license.
