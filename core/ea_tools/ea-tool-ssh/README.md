# SSH

Runs commands, transfers files, or executes multi-line scripts on a remote host via SSH/SCP, using the system `ssh` and `scp` binaries.

## What it does

A single `ssh` tool with `exec` / `upload` / `download` / `ping` / `script` actions:

- **exec** — run a single command on the remote host.
- **upload / download** — transfer files with SCP.
- **ping** — verify connectivity to the remote host.
- **script** — run a multi-line bash script remotely.

## How to use

Use it for remote server operations. Prefer key-based auth via `key_file` over `password` (which requires `sshpass`); tune `timeout` for slow commands. It is not for interactive shells, port forwarding, or long-running daemons — prefer a persistent session or a dedicated tool for those.

## Configuration

None required beyond the remote host, user, and auth in the tool call. `StrictHostKeyChecking` is disabled and `ConnectTimeout` is 15s; large SCP transfers may hit the 120s timeout.

## Requirements

Bundled with Encre Agent; requires the system `ssh` / `scp` clients.
