#!/usr/bin/env python3
"""Run a read-only Kiro Crew project preflight.

This script does not install, configure, start, stop, or modify Kiro Crew,
GitHub, git, or repository files. Exit 0 means no hard errors were found;
warnings still require review. Exit 2 means one or more hard errors occurred.
"""

from __future__ import annotations

import argparse
import json
import re
import shutil
import subprocess
import sys
from pathlib import Path
from typing import Any
from urllib.parse import urlsplit, urlunsplit


TOKEN_PATTERNS = (
    re.compile(r"gh[opsu]_[A-Za-z0-9_]+"),
    re.compile(r"github_pat_[A-Za-z0-9_]+"),
    re.compile(r"(?i)(token=)[^&\s]+"),
)


def redact(text: str) -> str:
    redacted = text
    for pattern in TOKEN_PATTERNS:
        redacted = pattern.sub(
            lambda match: (match.group(1) if match.lastindex else "") + "***",
            redacted,
        )
    return redacted


def redact_remote(remote: str) -> str:
    remote = redact(remote.strip())
    if "://" not in remote:
        return remote
    parts = urlsplit(remote)
    hostname = parts.hostname or ""
    if parts.port:
        hostname = f"{hostname}:{parts.port}"
    return urlunsplit((parts.scheme, hostname, parts.path, parts.query, parts.fragment))


def run(args: list[str], cwd: Path, timeout: int = 12) -> dict[str, Any]:
    try:
        result = subprocess.run(
            args,
            cwd=cwd,
            text=True,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            timeout=timeout,
            check=False,
        )
    except subprocess.TimeoutExpired:
        return {"ok": False, "returncode": None, "summary": "timed out"}
    except OSError as exc:
        return {"ok": False, "returncode": None, "summary": redact(str(exc))}

    combined = "\n".join(part for part in (result.stdout, result.stderr) if part).strip()
    first_line = redact(combined.splitlines()[0]) if combined else "no output"
    return {
        "ok": result.returncode == 0,
        "returncode": result.returncode,
        "summary": first_line[:300],
        "stdout": redact(result.stdout.strip()),
    }


def nested_get(value: Any, keys: tuple[str, ...]) -> Any:
    for key in keys:
        if not isinstance(value, dict) or key not in value:
            return None
        value = value[key]
    return value


def inspect_agents(repo: Path, has_kiro_cli: bool) -> tuple[list[dict[str, Any]], list[str]]:
    agents_dir = repo / ".kiro" / "agents"
    agents: list[dict[str, Any]] = []
    errors: list[str] = []
    if not agents_dir.is_dir():
        return agents, errors

    for path in sorted(agents_dir.glob("*.json")):
        relative_path = str(path.relative_to(repo))
        entry: dict[str, Any] = {"path": relative_path, "json": "valid"}
        try:
            payload = json.loads(path.read_text(encoding="utf-8"))
            entry["name"] = payload.get("name", "<missing>") if isinstance(payload, dict) else "<invalid>"
            if not isinstance(payload, dict) or not payload.get("name"):
                errors.append(f"{relative_path}: missing agent name")
        except (OSError, json.JSONDecodeError) as exc:
            entry["json"] = "invalid"
            entry["validation"] = redact(str(exc))
            errors.append(f"{relative_path}: invalid JSON")
            agents.append(entry)
            continue

        if has_kiro_cli:
            validation = run(["kiro-cli", "agent", "validate", "--path", str(path)], repo)
            entry["kiro_cli_validation"] = "passed" if validation["ok"] else validation["summary"]
            if not validation["ok"]:
                errors.append(f"{relative_path}: Kiro CLI validation failed")
        agents.append(entry)
    return agents, errors


def build_report(repo_arg: str, with_doctor: bool) -> tuple[dict[str, Any], list[str], list[str]]:
    requested = Path(repo_arg).expanduser().resolve()
    errors: list[str] = []
    warnings: list[str] = []
    commands = {name: shutil.which(name) for name in ("git", "kirocrew", "kiro-cli", "gh")}

    for required in ("git", "kirocrew", "kiro-cli"):
        if not commands[required]:
            errors.append(f"required command not found: {required}")
    if not commands["gh"]:
        warnings.append("GitHub CLI not found; Issue Radar GitHub checks were skipped")

    report: dict[str, Any] = {
        "requested_repo": str(requested),
        "commands": {name: bool(path) for name, path in commands.items()},
    }

    if not requested.is_dir():
        errors.append(f"repository path is not a directory: {requested}")
        return report, errors, warnings

    repo = requested
    if commands["git"]:
        root_result = run(["git", "rev-parse", "--show-toplevel"], requested)
        if root_result["ok"] and root_result["stdout"]:
            repo = Path(root_result["stdout"].splitlines()[-1]).resolve()
        else:
            errors.append("path is not inside a git repository")

    report["repository_root"] = str(repo)

    if commands["git"] and "path is not inside a git repository" not in errors:
        branch = run(["git", "branch", "--show-current"], repo)
        dirty = run(["git", "status", "--porcelain"], repo)
        remote = run(["git", "config", "--get", "remote.origin.url"], repo)
        default_ref = run(["git", "symbolic-ref", "refs/remotes/origin/HEAD"], repo)
        report["git"] = {
            "branch": branch["stdout"] if branch["ok"] else branch["summary"],
            "changed_paths": len(dirty["stdout"].splitlines()) if dirty["ok"] and dirty["stdout"] else 0,
            "origin": redact_remote(remote["stdout"]) if remote["ok"] else "not configured",
            "origin_default_ref": default_ref["stdout"] if default_ref["ok"] else "not resolved",
        }
        if report["git"]["changed_paths"]:
            warnings.append("worktree has existing changes; preserve unrelated user work")
        if not default_ref["ok"]:
            warnings.append("origin default branch was not resolved locally")

    versions: dict[str, str] = {}
    for command in ("kirocrew", "kiro-cli"):
        if commands[command]:
            version = run([command, "--version"], repo)
            versions[command] = version["summary"]
    report["versions"] = versions

    if commands["gh"]:
        auth = run(["gh", "auth", "status"], repo)
        report["github_auth"] = "authenticated" if auth["ok"] else "not authenticated"
        if not auth["ok"]:
            warnings.append("GitHub CLI is not authenticated for the current context")

    if commands["kirocrew"]:
        gateway = run(["kirocrew", "status"], repo, timeout=8)
        report["gateway"] = "reachable" if gateway["ok"] else gateway["summary"]
        if not gateway["ok"]:
            warnings.append(
                "gateway was not reachable from this process context; namespace differences can cause false negatives"
            )
        if with_doctor:
            doctor = run(["kirocrew", "doctor"], repo, timeout=45)
            report["doctor"] = "passed" if doctor["ok"] else doctor["summary"]
            if not doctor["ok"]:
                warnings.append("kirocrew doctor reported a problem")

    agents, agent_errors = inspect_agents(repo, bool(commands["kiro-cli"]))
    report["project_agents"] = agents
    errors.extend(agent_errors)

    settings_path = repo / ".kiro" / "settings" / "cli.json"
    if settings_path.is_file():
        try:
            settings = json.loads(settings_path.read_text(encoding="utf-8"))
            delegation = settings.get("chat.enableDelegate") if isinstance(settings, dict) else None
            if delegation is None:
                delegation = nested_get(settings, ("chat", "enableDelegate"))
            report["delegation_enabled"] = delegation
        except (OSError, json.JSONDecodeError) as exc:
            errors.append(f"invalid {settings_path.relative_to(repo)}: {redact(str(exc))}")
    else:
        report["delegation_enabled"] = None

    return report, errors, warnings


def print_human(report: dict[str, Any], errors: list[str], warnings: list[str]) -> None:
    print("Kiro Crew project preflight")
    print(f"Repository: {report.get('repository_root', report.get('requested_repo'))}")
    versions = report.get("versions", {})
    print(f"Kiro Crew: {versions.get('kirocrew', 'not found')}")
    print(f"Kiro CLI: {versions.get('kiro-cli', 'not found')}")
    print(f"GitHub auth: {report.get('github_auth', 'not checked')}")
    print(f"Gateway: {report.get('gateway', 'not checked')}")
    print(f"Project agents: {len(report.get('project_agents', []))}")
    print(f"Delegation enabled: {report.get('delegation_enabled')}")
    if report.get("git"):
        git = report["git"]
        print(f"Branch: {git['branch']}")
        print(f"Changed paths: {git['changed_paths']}")
        print(f"Origin: {git['origin']}")
        print(f"Origin default ref: {git['origin_default_ref']}")
    for warning in warnings:
        print(f"WARNING: {warning}")
    for error in errors:
        print(f"ERROR: {error}")


def main() -> int:
    parser = argparse.ArgumentParser(description="Run a read-only Kiro Crew project preflight")
    parser.add_argument("--repo", default=".", help="repository path (default: current directory)")
    parser.add_argument("--json", action="store_true", help="emit machine-readable JSON")
    parser.add_argument("--with-doctor", action="store_true", help="also run the slower kirocrew doctor check")
    args = parser.parse_args()

    report, errors, warnings = build_report(args.repo, args.with_doctor)
    if args.json:
        print(json.dumps({"report": report, "warnings": warnings, "errors": errors}, indent=2, sort_keys=True))
    else:
        print_human(report, errors, warnings)
    return 2 if errors else 0


if __name__ == "__main__":
    sys.exit(main())
