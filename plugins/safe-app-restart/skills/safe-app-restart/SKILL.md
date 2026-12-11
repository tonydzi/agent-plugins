---
name: safe-app-restart
description: "Restart one hung desktop app, browser or agent session without losing context: identify the exact instance, save what can be resumed, quit gracefully, force-stop only the proven-hung instance, relaunch the same profile, and prove the new instance answers. Use for 'the editor is frozen', 'restart the browser', 'the window hangs'."
---

# Safe App Restart

Restart a frozen app without killing the wrong process or losing open work: one exact instance in, the same app, profile and project back out, with proof that the new instance answers.

## When to use

- The user names a hung or frozen app: a browser, an editor, a desktop app, a coding agent session, a local service.
- The user explicitly asks to restart it.

Do not use it for a full OS reboot, for reinstalling or updating the app, or for an app that crashes on start (that is a repair task). Do not schedule periodic restarts unless asked separately.

A bare "restart" with no target gets one short question: which app? "Claude", "the browser" or "the editor" can match several products or instances; if two are running and the context does not tell them apart, ask.

## Steps

### 1. Identify the instance

Record, with live tools of the current OS (`ps`, `pgrep -fl`, Activity Monitor or Task Manager, `Get-Process`, `systemctl status`):

- PID, start time, executable or bundle path, process tree;
- profile or working folder, visible windows, current CPU and memory load.

Notes and memory give hypotheses; the live process list is the fact. The number of processes is not the number of tabs.

For a browser, list open tabs only through a door you are already allowed to use (an approved browser tool or the visible UI). Do not switch on remote debugging, and do not read session files, cookies or profile contents to get the list. No allowed door: write "tabs not listed" and name the risk of losing them.

App not running: skip steps 3 and 4, launch it in step 5, and report the outcome `already-stopped`.

### 2. Save what can be resumed

- Browser: save the list of plain tab URLs to a local file readable only by the user (mode 600 on Unix), outside any synced folder. A URL with a token, signature or auth parameter is not saved, even there: keep only its title and domain and mark it "cannot restore automatically". Do not put the list in the report.
- Warn that links do not keep drafts, scroll position or half-filled forms.
- Editor: save open documents the normal way.
- Agent or CLI session: record the session id, the exact project path and the supported resume command.

### 3. Quit gracefully

Use the app's own Quit or Exit, a normal termination signal, or the service manager for that one service. Wait up to 30 seconds. Do not click through an "unsaved changes" dialog.

Do not close automation profiles or sessions that belong to another user or another agent.

### 4. If it did not exit

Re-read PID, start time, executable and windows. Force-stop only the selected instance, and only if it is proven hung and the user asked for the restart:

- macOS and Linux: `kill <pid>`, then `kill -9 <pid>` if it is still there.
- Windows: `Stop-Process -Id <pid>`, then `-Force` if needed.

Never `killall <name>` or `taskkill /IM <name>` across all processes of that name: sibling instances stay alive. Background work with no window does not by itself prove a hang. If force-stopping could lose unsaved work, say so and ask.

### 5. Relaunch the same thing

Prove the old instance is gone first. Then start the same product with the same profile and project; do not substitute an app with a similar name. A normal restart lets the product restore its own session; a clean start that drops tabs happens only on explicit request.

### 6. Prove it works

- A new PID and start time, plus an answer from the UI or the service health check. A zero exit code from the launch command alone is not proof.
- Compare restored context with what you saved; reopen only the missing plain URLs, after checking against the tabs already open. Never auto-reopen URLs with one-time tokens.
- If the complaint was slowness, compare CPU and memory before and after.
- A non-zero cookie count does not prove a live login.
- UI not checked: say so.

## Restarting yourself

If the target includes the process you are running in, first write a handoff outside your own memory and pass the exact plan to an independent runner. Close only after that runner confirms it took the task and can reopen the right chat or project. No independent runner: save the handoff, name the block, do not kill your own session and do not report a successful restart.

## Example

Input: "the code editor is frozen, restart it".

Output:

```text
Target: code editor, project ~/work/api (one instance; a second instance on ~/work/web left alone)
Saved: open files saved through the editor; session resume command noted
Quit: graceful quit timed out after 30 s; window not responding; force-stopped PID <old-pid> only
Relaunched: same editor, same project; new PID <new-pid>, new start time <hh:mm>
Check: window responds, project tree loaded, the saved files reopened
Not checked: extension host health
Outcome: restarted
```

## Checks before you say done

- The old PID is gone and a new PID with a new start time exists.
- The new instance answers (UI responds or the health check passes), not just "launch exited 0".
- Same app, same profile, same project as before.
- Sibling instances of the same app are still running.
- The report names what context was saved, what was restored, and what was not checked.
- Outcome is one of `restarted`, `already-stopped`, `blocked`, `failed`.

## Failure modes

- Killing every process with the same name and taking down a second profile or another agent's session.
- Calling a launch command's exit code a successful restart.
- Reading browser session files or cookies to list tabs.
- Saving or re-opening URLs that carry tokens.
- Clicking through "unsaved changes" to get the app closed.
- Relaunching a different product or a default profile instead of the one that hung.
- Crediting the restart for a speed-up when tabs were also closed at the same time.
- Killing your own session before a handoff was accepted.
- Quietly changing autostart, extensions, settings or cache "while at it". A restart changes none of these; name any needed change separately.
