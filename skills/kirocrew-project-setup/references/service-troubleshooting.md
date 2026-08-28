# Gateway and service troubleshooting

Use this guide when `kirocrew service status` is failed, activating repeatedly, or unable to bind its dashboard port.

## Core invariant

The foreground gateway and the system service are two lifetimes for the same server. They normally bind the same loopback port. Run only one on a given port.

## 1. Capture evidence first

Run read-only checks:

```bash
kirocrew --version
kirocrew status
kirocrew service status
kirocrew logs -n 250
kirocrew doctor
ss -ltnp '( sport = :5476 )'
```

On Linux, also inspect the unit without truncation:

```bash
systemctl status kirocrew.service --no-pager -l
systemctl cat kirocrew.service
```

Look for the first causal error, not the repeated restart message. Common causes include an occupied port, an existing gateway lock, invalid configuration, missing credentials, a bad executable path, and permissions.

## 2. Resolve foreground/service collisions

If a foreground gateway owns the configured port, stop that exact gateway before starting the service:

```bash
kirocrew stop --port 5476
kirocrew service status
```

Then start or restart the installed service through the supported service command or system service manager. Do not launch another gateway as a workaround on the same port.

## 3. Treat lock files carefully

A lock file PID can appear absent from a sandbox or container even while the host process is alive. Before renaming or removing a lock:

1. Read the lock content.
2. Inspect the PID from the host/system-service context when possible.
3. Inspect the configured port listener.
4. Check `kirocrew status` and the service unit.

Only treat the lock as stale when the PID is absent in the relevant namespace and no process owns the port. Prefer renaming a confirmed stale lock for recovery rather than deleting it immediately.

## 4. Diagnose a stuck restart

If stop/restart hangs, inspect:

- Unit `KillMode` and `TimeoutStopSec`.
- The unit's cgroup and child supervisors.
- Whether active Issue Radar, cron, or spawned-agent work is still running.
- Process state with `ps` and the exact PIDs shown by the unit.

Use normal unit stop/restart first. Force-kill only the exact unit-scoped processes after confirming no active work would be corrupted. Do not use broad process-name kills.

## 5. Verify recovery

Recovery is complete only when all are true:

```bash
systemctl is-active kirocrew.service
kirocrew status
ss -ltnp '( sport = :5476 )'
```

- The service is active without a restart loop.
- Exactly one expected process owns the configured port.
- The dashboard responds through a fresh access URL from `kirocrew token`.
- Logs contain no new startup error.
- A harmless no-tool agent smoke test succeeds.

Do not include an access token or tokenized dashboard URL in reports, screenshots, issue comments, or logs shared externally.
