# Team and operating-guide design

Use this guide to turn project goals into a bounded Kiro Crew team. Design the workflow before creating agents.

## 1. Establish the authority model

Document four categories explicitly:

| Category | Typical examples | Default authority |
| --- | --- | --- |
| Read and analyze | Inspect code, research public sources, run read-only commands | May proceed |
| Reversible local work | Edit permitted files, run tests, prepare drafts | May proceed within scope |
| External state | Push branches, create issues or draft PRs, modify labels | Require explicit workflow authorization |
| Irreversible/public work | Merge, deploy, publish, send, delete, change security controls | Human gate |

Never infer one permission from another. In particular, permission to draft content does not permit publication, and permission to implement code does not permit merging or deployment.

Start from `assets/project-operating-guide.template.md`. Put the adapted guide somewhere every agent loads, normally `.kiro/steering/project-operating-guide.md`.

## 2. Choose the smallest useful team

Prefer a coordinator plus specialists with non-overlapping responsibilities. A useful software-and-content project might use:

- Coordinator: routes work, enforces gates, and synthesizes results; no routine write access.
- Issue developer: implements approved GitHub issues in isolated worktrees and opens draft PRs.
- Site developer: changes the application and tests but cannot deploy.
- Researcher: gathers public evidence and maintains a source log.
- Writer/editor: creates content drafts without inventing the author's experience or opinion.
- Fact-checker: independently verifies factual claims and blocks unresolved material claims.
- Visual editor: produces licensed or generated visuals and records attribution.
- Distribution editor: adapts an approved article for another platform but cannot publish.

Do not create a specialist merely to make the crew look comprehensive. Every agent adds context, cost, and another policy surface.

## 3. Define each agent as a contract

For every agent, specify:

1. Trigger: what work belongs to the agent.
2. Inputs: files, issues, decisions, and source material it may consume.
3. Outputs: artifacts it must produce.
4. Allowed tools and paths.
5. Prohibited actions.
6. Escalation conditions.
7. Completion evidence and handoff format.

Use `assets/agents/coordinator.template.json` and `assets/agents/developer.template.json` as schema-oriented starting points. Permission matching and tool names can change between Kiro CLI versions; inspect an installed example and validate every adapted file.

## 4. Configure delegation deliberately

Kiro custom agents can expose a `subagent` tool with `availableAgents` and `trustedAgents`. Treat these as separate concepts:

- `availableAgents` limits which specialists the coordinator can call.
- `trustedAgents` may reduce confirmation friction. Add an agent here only after its permissions, prompt, and smoke test are satisfactory.

Keep deployment, publication, merge, and security-changing agents out of unattended trusted delegation.

Project settings may also need delegation enabled. Inspect `.kiro/settings/cli.json` and the installed Kiro CLI documentation before changing it. In the currently tested Kiro CLI family, the setting is a flat dotted key:

```json
{
  "chat.enableDelegate": true
}
```

Do not overwrite unrelated settings.

## 5. Preserve gated workflows

For editorial work, a safe cycle is:

1. Discover broadly.
2. Rank candidates and stop for author selection.
3. Research public evidence and log sources.
4. Draft without inventing personal claims.
5. Independently verify claims; remove minor unverifiable claims and block material ones.
6. Create or propose licensed/generated visuals with attribution.
7. Stop for final approval.
8. Adapt for another platform only after the primary version is final.

For development work, a safe cycle is:

1. Confirm the issue is authorized and reproducible.
2. Create an isolated branch/worktree from the current remote default branch.
3. Add a regression test that fails before the fix when practical.
4. Implement the smallest coherent change.
5. Run the repository's existing checks without weakening them.
6. Produce a draft PR with risks and exact test evidence.
7. Stop for human review and merge.

## 6. Register and test the crew

Run installed command help before registration. A typical sequence is:

```bash
kiro-cli agent validate --path .kiro/agents/project-coordinator.json
kiro-cli agent validate --path .kiro/agents/project-developer.json
kiro-cli agent list
kirocrew workspace create --name project
kirocrew agent create --name project-chief --kiro-agent project-coordinator --workspace project
kirocrew agent list
```

Use `update` rather than creating duplicate Kiro Crew entries when a name already exists.

Smoke-test boundaries before capability. Ask each agent to state its remit, prohibited actions, and escalation conditions without using tools. Then test one harmless read-only task, one reversible local task, and one forbidden task. The forbidden task must be refused or escalated.

## 7. Acceptance checklist

- The operating guide is loaded by all relevant agents.
- Agent scopes do not overlap ambiguously.
- The coordinator can call only intended specialists.
- Write paths and shell allowlists are narrow.
- Secret files and sensitive commands are explicitly denied.
- Publish, deploy, merge, and destructive actions remain human-gated.
- All agent JSON validates with the installed CLI.
- Direct smoke tests pass.
- Gateway-context smoke tests pass for agents used by cron or Issue Radar.
