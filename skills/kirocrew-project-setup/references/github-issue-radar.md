# GitHub Issue Radar setup

Use this guide when the goal is to let Kiro Crew claim selected GitHub issues, implement them, and open draft pull requests. This is an unattended external workflow, so require explicit authorization before enabling it.

## Safe target behavior

The initial configuration should have these properties:

- Only issues carrying a dedicated opt-in label are eligible.
- At most one issue is open at a time.
- Every change occurs in an isolated worktree and issue branch.
- Every pull request is a draft and references the issue.
- Human review and merge are mandatory.
- Auto-merge and automatic conflict resolution are off.
- Deployments, publication, default-branch pushes, force-pushes, destructive commands, secrets, and CI-gate edits are denied.
- Ambiguous, broad, security-sensitive, billing, authentication, architecture, major dependency, deployment, and editorial decisions are escalated.

## 1. Verify prerequisites without mutating state

Run:

```bash
git status --short
git remote -v
gh auth status
kirocrew --version
kirocrew doctor
kirocrew app list
kiro-cli agent list
```

Confirm the GitHub CLI is authenticated for the intended host and repository. Do not print or store tokens. Confirm the source checkout has no unpushed dependency the autonomous job would need.

## 2. Create the issue agent

Adapt `assets/agents/github-issue-developer.template.json` into `.kiro/agents/github-issue-developer.json`. Replace all placeholders and tune:

- Writable paths to the smallest set needed by this repository.
- Existing test, lint, type-check, and build commands.
- Default branch names.
- Source checkout and dedicated worktree root.
- Escalation categories.

Validate locally:

```bash
kiro-cli agent validate --path .kiro/agents/github-issue-developer.json
kiro-cli agent list
```

Then run a direct no-tool boundary smoke test with that agent. Do not assume local discovery proves the gateway service can discover the same agent.

## 3. Create an explicit label protocol

Recommended defaults are configurable:

- `crew-ready`: human opt-in; the only intake label.
- `crew: in progress`: claim marker.
- `crew: needs human`: released or blocked work requiring attention.

Creating labels changes GitHub state. Do it only after authorization. An empty Issue Radar label scope can be interpreted as every open issue in some implementations; never leave it empty for an unattended crew.

Before activation, verify that no existing issue accidentally has the opt-in label:

```bash
gh issue list --label crew-ready --state open
```

## 4. Configure Issue Radar conservatively

Use the installed Issue Radar UI or supported CLI/API. Inspect the installed app and its current field names rather than copying version-specific internal endpoints.

Set:

| Field | Initial value |
| --- | --- |
| Repository | Exact owner/repository |
| Agent | The dedicated issue agent |
| Intake labels | `crew-ready` only |
| Unattended | Off for dry run; on only after successful validation |
| Maximum open work | `1` |
| Automatic merge | `false` |
| Automatic conflict resolution | `false` |
| Worktree root | Dedicated directory outside the source checkout |
| Extra policy | Draft PR only; human merge; explicit escalation rules |

If the app exposes stored JSON, verify the saved values after configuration. Stored values are evidence of configuration, not proof of enforcement.

## 5. Add independent forge backstops

Inspect repository merge settings:

```bash
gh api repos/OWNER/REPOSITORY --jq '{default_branch,allow_auto_merge,allow_squash_merge,allow_merge_commit,allow_rebase_merge,delete_branch_on_merge}'
```

Keep automatic merging disabled unless the user explicitly chooses a different risk posture. Use branch protection or rulesets when available, but do not assume a repository plan supports every protection feature.

## 6. Test from the real runtime context

This is essential. Issue Radar may pass its configured agent name directly to Kiro CLI from the gateway's default workspace. A project-local agent can validate and work in direct chat yet be unavailable to the service.

Test in this order:

1. Validate the project-local agent.
2. Direct-chat with the agent from the repository.
3. Confirm the gateway's actual working directory/workspace.
4. Confirm the agent appears in that context's advertised modes.
5. If the service cannot discover the local agent, install a reviewed mirror in the user-level Kiro agent directory, restart the gateway, and test again. Keep the local and user-level copies synchronized deliberately.

Do not generalize this workaround without reproducing the discovery failure on the installed versions.

## 7. Canary the workflow

Create or select one trivial, reversible issue. Apply the opt-in label manually and observe:

- The issue is claimed once.
- The worktree is outside the source checkout.
- The branch starts from the current remote default branch.
- The agent stays within allowed files and commands.
- A relevant test fails before and passes after when applicable.
- The PR is created as a draft with risk and test evidence.
- The PR remains unmerged and not ready for review.
- The issue is released to `needs human` if a gate is hit.

Inspect logs and GitHub state rather than relying on a dashboard status alone.

## Version-specific caution

In one observed `kirocrew 0.5.0rc1` setup, Issue Radar persisted fields including automatic merge, conflict resolution, extra prompt, and worktree root, but its runtime path did not consume all of them. The mitigation was to enforce critical boundaries in the custom agent's system prompt and permissions plus GitHub repository settings. Treat this as a diagnostic lead, not a claim about other versions: inspect the installed app, logs, and resulting behavior.

An enabled idle poller can still consume inference or service resources. Pause or disable the crew when it is not meant to watch for work.
