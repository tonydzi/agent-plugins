# slow-machine-triage

Your machine is slow or hot while coding agents run, and the agent is about to kill whatever sits on top of `top` without proving anything.

This skill makes the agent:

1. **Write down the complaint first**: machine, symptom, normal task and a success criterion.
2. **Take one grouped measurement**: CPU and RAM summed per process group, memory pressure instead of free bytes, CPU from time deltas instead of a single `ps %CPU`, and copies of each local tool server per session.
3. **Pick the cause class from the data**: RAM pressure, heat and power limits, tool servers multiplied per session, wrapper commands like `npx -y` with a floating latest version as the server command, or an indexer on a short tick.
4. **Make one reversible change** with a named rollback, matching PID, start time and parent tree before stopping anything.
5. **Prove it with the same measurement** on the same machine and task, and report the cause, the component result, the complaint result and what is left, separately.

It also warns about a trap specific to agent machines: diagnosis with many parallel agents heats the machine it is diagnosing.

## Install

Claude Code:

```
/plugin marketplace add tonydzi/agent-plugins
/plugin install slow-machine-triage@agent-plugins
```

Codex:

```
codex plugin marketplace add tonydzi/agent-plugins
codex plugin add slow-machine-triage@agent-plugins
```

Other agents (Cursor, Gemini CLI and others): copy `skills/slow-machine-triage/SKILL.md` into the agent's rules or skills folder.

## License

MIT
