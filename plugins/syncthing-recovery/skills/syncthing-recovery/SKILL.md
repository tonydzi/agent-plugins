---
name: syncthing-recovery
description: Recover a Syncthing setup where devices stopped seeing each other. Use it to rule out sleep, verify the hub identity against the live REST API, and re-pair peers without losing data.
---

# Syncthing recovery

Core rule: establish the truth from the live REST API of the hub, not from memory, notes or the word of one peer. A peer can hold a stale device entry and confidently tell you to restore an ID that would break a working setup.

In this runbook, "hub" means the device that holds the full data and that the other devices pair with.

## When to use

- Devices show each other as disconnected, or sync stopped.
- "Unknown device" errors or connections that close right after the handshake.
- A machine was cleaned, reinstalled or restored and now has a different device ID.
- Connections keep dropping and reconnecting, or the ETA jumps around.

Not for: a healthy connection where you only want a status report.

## Steps

### 0. Rule out sleep before touching the network

Dropped connections, a hanging REST API and a jumping ETA often mean the machine was asleep.

- macOS: run `pmset -g stats | grep -i 'sleep count'`, run it again in 15 to 30 minutes, and compare. A rising count means the device is going to sleep. Then check who put it to sleep:

```sh
log show --last 3h --predicate 'subsystem == "com.apple.powerd" AND category == "sleepWake"' \
  | grep -aE 'Entering (Sleep|DarkWake)'
```

- Windows: look for Kernel-Power event 42 in the System log. Linux: look for suspend messages in the system journal. These two are the usual places to look; they are less battle-tested here than the macOS commands.

If sleep explains it, this is not a sync problem. Tell the owner; whether the machine stays awake is their decision. Do not change the network or Syncthing config.

### 1. Find where it hurts

Get the API key from the Syncthing GUI or from `config.xml` (`syncthing paths` prints where it is). Keep the key in a variable and do not print it.

```sh
curl -s -H "X-API-Key: $APIKEY" http://127.0.0.1:8384/rest/system/connections
```

Every device with `"connected": false` is a suspect.

### 2. Verify the hub itself

```sh
curl -s -H "X-API-Key: $APIKEY" http://127.0.0.1:8384/rest/system/status    # myID
curl -s -H "X-API-Key: $APIKEY" http://127.0.0.1:8384/rest/config/folders   # ids and paths
```

Compare `myID` with the device ID you have on record, and check that the folder paths point at real data.

- ID differs or folders are empty: the daemon was probably started with the wrong home directory. Fix the home (the one with the original `cert.pem` and folders). Do not re-pair peers to a temporary ID.
- ID matches and folders are real: the hub identity is fine. The problem is on the peer side, usually a stale hub entry.

### 3. If the home directory was destroyed

A cleanup tool can remove the whole home (`config.xml`, `cert.pem`, `key.pem`, the index database). A watchdog then restarts the daemon, and it generates a new identity. That ID is not temporary; it is the only one the daemon has now.

Before declaring the old identity lost, check every place a copy can hide:

- every `cert.pem` on the machine; `syncthing device-id --home=<folder-with-the-copy>` shows which ID it gives (Syncthing 2.x syntax);
- sandboxed or virtualized application data folders, if the shell you use sees its own copy of them;
- backups, snapshots and restore points. If you lack the rights to read them, report that as an unchecked blind spot, not as proof that nothing is there.

Found the original certificate and key: put them back and leave the peers alone.

Nothing found: moving to the new ID is legitimate. Then:

1. Take the folder list and sharing matrix from live peers, by reading which folders still name the old ID. For unreachable peers, add the device and mark its folders as unverified.
2. On each peer you administer, with the owner's permission, add the new hub (`POST /rest/config/devices`), add it to every folder that had the old one (`PUT /rest/config/folders/<id>`), and only then remove the old device (`DELETE /rest/config/devices/<old-id>`). Reaching the peer REST API through an SSH tunnel to its loopback port means nothing has to be installed there.
3. Update your record of the hub device ID and mark the old one as dead.
4. Back up the new identity (certificate, key, config) somewhere a cleanup of application data will not reach. Keep the private key off other people's machines, and verify the backup with `syncthing device-id --home=<backup-folder>`.
5. After a move the hub rehashes its folders and can answer slowly. Raise any watchdog REST timeout first; a timeout of a few seconds can read a busy daemon as wedged and kill it.

### 4. Help the peers you cannot reach yourself

Send each owner the hub device ID you just read from the live API, the hub address, and the old ID to delete. Ask them to restart Syncthing and report whether the hub shows as connected. A leftover phantom entry for the old ID is a common cause of "unknown device" errors.

### 5. Confirm

Repeat step 1. All devices should be connected. For each folder, `GET /rest/db/status?folder=<id>` should show `needFiles` falling and no errors.

## Checks before you say done

- The hub `myID` came from the live API in this session and matches the record, or the record was updated after a confirmed identity move.
- Every expected device reports `connected: true`, or is listed as still down with the reason.
- `needFiles` is falling or zero; receiving sides do not hold fewer files than the source.
- You did not press Revert or Override as part of the recovery.

## Failure modes

- **Trusting one peer about identity.** Stale entries are common. Only the live hub API settles it.
- **Rolling the hub back to an old ID** while another peer already works with the current one. This breaks the peer that was fine.
- **Pressing Revert or Override** on folders that hold history. Revert on a receiver can delete old files that the source no longer has. Override on a sender overwrites what others changed.
- **Tuning connection settings on one side only** (`connectionPriorityUpgradeThreshold`, `numConnections` and similar). One real case: a threshold of 100 on one node against 0 on the hub made the two replace their connections about every 10 seconds, and sync stood still until the rollback. Change both sides together and watch the first reconnect.
- **Debugging the core when the watchdog is the problem.** For a "hung" daemon, check logs, the API key and HTTP 403 responses first.
- **Health check that is green on an empty setup.** A wiped instance with no folders has nothing failing. Set a floor: minimum number of folders and devices, and the expected device ID.

## Example

Input: "My laptop and desktop stopped syncing."

Output:

```text
Sleep: sleep count unchanged over 20 minutes, not the cause.
Hub: myID matches the record, 4 folders, paths hold data.
Peer: laptop connected=false; its hub entry is an old device ID.
Fix: added the current hub ID on the laptop, shared the 4 folders, removed the old entry.
Proof: connected=true, needFiles 0 on all folders, errors 0.
Not checked: the second laptop is offline.
```
