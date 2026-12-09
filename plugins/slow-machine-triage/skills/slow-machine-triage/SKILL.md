---
name: slow-machine-triage
description: "Find out why a developer machine running coding agents is slow, hot or swapping, change one reversible thing, and prove the complaint got better with the same measurement. Use when someone says the machine lags, overheats, swaps or the fans scream."
---

# slow-machine-triage

A machine that runs several coding agents gets slow or hot, and the usual reaction is to kill whatever is on top of `top`, restart the app, or blame "orphans". That guesses at the cause and rarely proves the fix. This skill makes the agent measure first, group the load, change one reversible thing and measure again the same way.

## When to use

- "The machine is slow", "it is very hot", "it is swapping", "the fans are loud", "typing lags".
- Before you stop processes, remove tool servers or move scheduled jobs for speed.
- Not for: a desktop app that does not start at all, a full disk, or a hung browser. Those have their own fixes.

## Steps

### 0. Write down the complaint before measuring

Record four things, using what the person already said and asking only for what is missing:

- which machine and OS (laptop or desktop, plugged in or on battery);
- the symptom: hot or noisy, input lag, slow start, slow answers;
- the normal task when it happens;
- the success criterion, for example "fans quiet during a build" or "no typing lag with three agent sessions open".

"The laptop is very hot" is a thermal question, not "make the script faster".

### 1. One short measurement, grouped

Take one snapshot and save it to a file, because the same snapshot is your "after":

- load average, free RAM, swap or page file, memory pressure;
- CPU and RAM **summed per process group** (all `node`, all agent CLI processes, all browser helpers), not per single process;
- process count of each agent;
- copies of each local tool server (stdio MCP servers and similar) and who owns them.

Rules for reading it:

- Current CPU comes from the **delta of CPU time over a known interval** or a second `top` sample. A single `ps %CPU` is an average over the process lifetime. Say whether 100% means one core or the whole machine.
- Empty output, a provider error or a missing field is UNKNOWN, not zero.
- "Plenty of free RAM" does not mean "fast". Look at memory pressure and the latency of the real task.
- Swap used at some point in the past is not a diagnosis. Look at current pressure (macOS `memory_pressure` and two `vm_stat` samples, Linux PSI or `vmstat 1 3` si/so, Windows commit charge and current paging).
- Summed RSS counts shared pages more than once. Do not promise that much RAM back.
- Diagnosis itself heats the machine: every extra agent session or sub-agent is another CLI process with its own set of tool servers. Do the triage in one thread and include your own processes in the before and after counts.

A second measurement must answer a named question about the next action. Two rounds without a new reason: stop probing, keep the case open and name the gap.

### 2. Pick the class from the data, most expensive first

Each class is a hypothesis to confirm with the snapshot, not a list of things to do.

1. **RAM pressure.** Go down the RAM groups from the top: first count by group, then assign blame. Example from the source: a 128 GB workstation with 2417 processes, where 135 agent CLI processes held 45 GB; the "orphans" hypothesis (313 orphans, 2.7 GB) was disproved by that same snapshot.
2. **Heat, power and CPU limits.** Throttle flags (macOS `pmset -g therm` CPU_Speed_Limit, Windows performance limit flags) are signals, not measured clock speed and not a cause. Confirm the power source by readback: a dock or display cable can power a laptop. Change one safe factor at a time. A limit returning to 100% for a few minutes is not sustained cooling.
3. **Local tool servers multiplied per session.** A stdio server in the config can start one copy per agent session or per thread. Before removing one, count **real calls** from the tool-use records (namespace plus tool name). A plain text search for the server name overcounts, because tool names also appear in deferred tool lists; the source measured it at about 40 times too high. Unknown usage is not zero usage. Prefer servers reached by URL in always-on configs.
4. **A wrapper as the server command.** `npx -y` with a floating latest version, `uv run` or a shell as the `command` can leave orphans when the wrapper dies and the child lives, and the floating latest version does a network check and unpack on every start. Sign in the snapshot: wrapper plus child pairs, about 87 MB per wrapper. Fix: install the package and point the config at the interpreter or binary directly.
5. **Indexer or embedder on a short tick.** Compare what the schedule promises with the log: a job described as a sub-second idle run was measured at 34 to 49 seconds, and one real run took 4906 seconds. A night window is a temporary containment that costs freshness; the root fix is to skip rewriting when the content did not change (a changed file date alone should not trigger a full rewrite).
6. **Slow answers with no local load.** The machine is fine; measure the latency of the model API or service instead.

### 3. One reversible change

- Choose the smallest intervention with a named rollback.
- Before stopping a process, match PID, start time, command line, parent tree and active work. Do not use `pkill -f`. Keep the backend and child servers of a session that is working.
- Do not delete files, clean by mask or archive. Do not change OS security settings (antivirus, Gatekeeper, SIP); tell the person.
- If a laptop chokes while another machine is idle, move heavy recurring work there, but compare both machines with the same instrument first.
- A changed agent config takes effect only when the owning process restarts: acceptance is a new PID and start time. In the source, an unapplied config change sat for 9 days.

### 4. Prove it with the same measurement

Repeat the relevant fields on the same machine, with a comparable task and the same power state, in the same session. For lag, repeat the same pre-chosen action. For heat, watch a bounded window with temperature, fans, power and CPU limit where available; one sample or a fixed five minutes does not prove a trend.

Report four things separately: the cause fixed, the component result, the person's complaint result, and what is left.

## Checks before you say done

- The before and after came from the same instrument, machine and task.
- The complaint itself improved, not only a proxy (fewer processes, a passing audit, a faster collector).
- You did not credit the result to one change when two changes happened together.
- The rollback for your change is written down.
- Unknown fields are reported as UNKNOWN.

## Failure modes

- **Killing the top of `top`.** The lifetime average of `ps` points at the wrong process; group and use deltas.
- **"Free RAM is high, so memory is fine."** Pressure and task latency decide, not free bytes.
- **Many parallel diagnostic agents.** In the source, a triage run grew one machine from 79 to 182 processes in 6 minutes and caused thermal throttling.
- **Mixed experiment.** Pausing an agent and moving a schedule at the same time cannot tell you which one helped.
- **Night window called a fix.** It is containment with lost freshness; the root still needs a test that reproduces it before and passes after.
- **"Done" declared for the person.** Their confirmation adds to the measurement; do not claim it for them.

## Example

Input: "Laptop is burning hot and typing lags with three agent sessions open."

Output (shape of the report; `<n>` stands for your measured values):

```
Complaint: laptop, on dock power, heat + input lag, 3 agent sessions, success = typing lag gone and fans down during normal work.
Before (snapshot saved): memory pressure high, swap growing; top RAM group = node, <n> processes, one copy of each stdio tool server per session.
Class: local tool servers multiplied per session. Real calls of server X in the tool-use records for the last week: <n>. Owner: global agent config.
Change: removed server X from the always-on config. Rollback: re-add the one config line. Sessions restarted; new PIDs confirmed.
After (same snapshot, same task): node <n> processes, pressure normal, typing lag not reproduced with the same action.
Heat: UNKNOWN beyond the observed window.
Open: confirm heat with a longer window under normal work.
```
