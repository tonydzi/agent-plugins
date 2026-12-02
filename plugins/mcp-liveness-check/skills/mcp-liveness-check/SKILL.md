---
name: mcp-liveness-check
description: "Decide whether an MCP connector is really alive before relying on it: classify evidence into transport, artifact, access and output layers, call green only on access or output, avoid the second-client logout trap, and keep stdio servers out of the always-loaded config. Use for 'tools disappeared', 'is the MCP working', 'check my connectors'."
---

# MCP Liveness Check

A connector that answers on its port is not a connector that works: this makes an agent prove an MCP server is usable before it says "alive", and say "unknown" when it cannot.

## When to use

- Tools from an MCP server are missing from the session, or calls to them fail.
- Before work that depends on a connector (messaging, calendar, drive, database), as a pre-flight.
- A monitor or dashboard says a connector is green and you are about to trust it.
- You are deciding whether to add or remove a server from the shared MCP config.

Do not use it to install or reconfigure servers on your own. Health checks are read-only; wiring a new server, editing the MCP config or reconnecting an account is the owner's decision.

## Steps

### 1. Classify every piece of evidence by layer

| Layer | What it shows | Examples | Strongest verdict it allows |
|---|---|---|---|
| `transport` | Something listens | port open, HTTP reply of any status (including 404, 405, 429), process running | `reachable` |
| `artifact` | Something is installed | binary on PATH, credentials file, cookie, config entry | `reachable` |
| `access` | The connector did its job once, now | a real read call returned meaningful data for the right account | `alive` |
| `output` | The consumer got a fresh result | the downstream file, message or record produced by the connector is recent | `alive` |

The one rule: **`alive` comes only from `access` or `output`.** `transport` and `artifact` alone never make green. Could not measure = `unknown`. Evidence older than the check window = `stale`, which counts as red, not as silence.

### 2. Check in-session tools first (zero risk)

If the server's tools are already loaded in your session, call **one cheap read tool** on the already-running server: a "who am I" or profile call, a list call on a drive or calendar, a list-databases call on a database. Confirm the answer names the expected account. This is an `access` check and opens no second client.

### 3. Only if tools are absent: diagnose loading

Tools missing from the session means the server did not load, not that the service is down. Check, in this order:

1. Is the server registered in the MCP config your client reads (user config, project `.mcp.json`, or your agent's own config file)?
2. Does the client itself report it as connected, and with how many tools? A CLI listing judges only the CLI, not a desktop app.
3. `needs auth` means the server is up and waiting for the owner to sign in. That is not "working" and not "installed".

### 4. Avoid the second-client trap

Some servers hold a single login session (for example a Telegram client built on a saved session string). Starting a second client on the same session, for instance by running a CLI command that spawns every configured server, or by launching the client by hand to "test" it, can be treated by the service as a duplicated key and log the account out (`AUTH_KEY_DUPLICATED` in Telegram's case). Prefer the in-session read call from step 2. Spawn a separate client only when the server clearly is not loaded.

### 5. Watch for orphans and cost

- A stdio server (one with a `command`) is started by the client in **every** session. One measured machine had 176 processes of a single stdio server using 6955 MB of RAM. Prefer servers with a `url` (one long-running process per machine). Keep stdio servers out of the always-loaded config; add them for the task and remove them after.
- Before removing a server, count real calls to it in session transcripts (tool-use blocks naming its tools), not plain text matches of its name: name matches overstated usage about 40 times in the source measurement. Live calls mean keep it and quote the number.
- Do not guess that a process is hung. Check facts: is it alive, did its progress file change, how long has it run, does it still have a live parent client.

### 6. Discovering a new connector

Use your client's MCP registry or connector search for the stated need. Rank candidates by: does it solve a real recurring need, does it run on an existing subscription or locally before a paid API, is it read-only where read is enough, is it a stdio server that will spawn per session. Propose a shortlist; do not install.

### 7. Report

One line per server:

```text
telegram   alive      access: get_me -> expected account, 2026-01-15 09:12 UTC
drive      reachable  transport: HTTP 405; tools not loaded in this session
calendar   needs-auth server up, waiting for owner sign-in
notes-sync stale      output: newest record 3 days old, window is 24 h
```

For every non-green server, add the next action (the exact reconnect or sign-in step) and who must do it.

## Example

Input: "My messaging tools vanished from the session. Is the connector dead?"

Output:

```text
messaging  unknown   tools not loaded in this session; transport: port answers (reachable only)
cause      server entry missing from the project MCP config this client reads
not done   no second client started (single-session login, logout risk)
next       owner adds the server entry and restarts the session; then one profile call to confirm access
```

## Checks before you say done

- Every `alive` cites an `access` or `output` fact with a timestamp. No `alive` rests on a port, a process, a binary or a credentials file.
- A probe that runs inside the same session it is judging cannot tell "the server is dead" from "my session did not load its tools". If your only evidence comes from such a probe, the verdict is `unknown`, not `alive`.
- `unknown`, `stale` and `needs-auth` are reported as not green.
- You opened no second client on a single-session server.
- You changed no config, account or install without the owner's go-ahead.

## Failure modes

- **Green on transport.** A 404 or 429 means the server is reachable, not that your account works.
- **Green on artifact.** A credentials file on disk survives long after the session behind it was revoked. In the source case a messaging connector stayed logged out for 26 days under a green monitor that only checked from inside its own session.
- **Self-check by the subject.** A monitor that asks the component about itself, through the same session, cannot see its own absence.
- **Logout by testing.** A casual "list all servers" spawned a second client and killed the only login.
- **Counting by name.** Grepping transcripts for a server name inflates usage and keeps dead weight in the config.
- **Silent stale.** Old evidence presented as current. Always print the timestamp of the fact.
