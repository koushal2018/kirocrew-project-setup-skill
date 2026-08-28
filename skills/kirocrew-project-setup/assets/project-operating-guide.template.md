# {{PROJECT_NAME}} — Operating Guide

This guide governs work performed by humans and AI agents in this repository. Replace every placeholder and remove sections that do not apply.

## 1. Purpose and scope

- Product/project purpose: {{PROJECT_PURPOSE}}
- In-scope code and content: {{IN_SCOPE}}
- Out-of-scope systems or data: {{OUT_OF_SCOPE}}
- Public-information and confidentiality rules: {{DATA_RULES}}

## 2. Sources of truth

Read these before acting:

- Repository instructions: `{{INSTRUCTIONS_FILE}}`
- Architecture and product documentation: `{{DOCUMENTATION_PATHS}}`
- Existing tests and CI configuration: `{{CI_PATHS}}`
- Editorial policy, if applicable: `{{EDITORIAL_POLICY_PATH}}`

When instructions conflict, stop and escalate rather than choosing silently.

## 3. Decision rights

Agents may perform read-only analysis and reversible local work within their explicit file and command permissions.

The owner retains final control over:

- Product scope and architecture.
- Authentication, billing, privacy, and security-sensitive decisions.
- Major dependency upgrades or breaking changes.
- Deployment, publication, merge, and destructive operations.
- Personal opinions, experiences, credentials, or anecdotes attributed to the owner.
- Unresolved material factual claims.

One approval never implies another. A content approval is not deployment permission; a code implementation request is not merge permission.

## 4. Development workflow

1. Confirm the issue or task is authorized, reproducible, and not already fixed.
2. Read related code, tests, discussions, and open pull requests.
3. Work on an isolated branch or worktree based on the current remote default branch.
4. Add a regression test that fails before and passes after the fix when practical.
5. Make the smallest coherent change.
6. Run: `{{TEST_COMMANDS}}`.
7. Do not weaken, skip, or edit quality gates merely to make checks pass.
8. Prepare a draft pull request with scope, risks, and exact test evidence.
9. Stop for human review and merge.

## 5. Editorial workflow

If the project produces articles or documentation:

1. Discover and rank candidate topics; the author chooses the topic.
2. Use public sources unless the author explicitly authorizes other material.
3. Put an inline source link on factual or quantitative claims and maintain a sources section.
4. Never invent the author's view, experience, credential, or anecdote.
5. Remove unverifiable minor claims; unresolved material claims block publication.
6. Use only licensed or generated visuals and attribute source-based visuals.
7. Obtain final approval before publishing or adapting for another platform.

Required disclaimer: {{VIEWS_DISCLAIMER}}

Conditional disclaimer for investments, markets, or financial products: {{FINANCIAL_DISCLAIMER}}

## 6. GitHub automation

- Intake label: `{{INTAKE_LABEL}}`
- In-progress label: `{{IN_PROGRESS_LABEL}}`
- Needs-human label: `{{NEEDS_HUMAN_LABEL}}`
- Maximum concurrent issues: `1` initially
- Pull requests: draft only
- Automatic merge: disabled
- Automatic conflict resolution: disabled
- Default-branch and force pushes: prohibited

## 7. External and destructive actions

Without explicit authorization, agents must not:

- Merge or mark a pull request ready.
- Deploy infrastructure or applications.
- Publish content or send external messages.
- Change repository, security, billing, CI, or branch-protection settings.
- Read secrets or credential files.
- Force-push, hard-reset, recursively delete, or overwrite unrelated work.

## 8. Handoffs and completion evidence

Every handoff reports:

- Current stage and completed work.
- Files or external objects changed.
- Commands/tests run and their results.
- Evidence, assumptions, risks, and blockers.
- Decision required from the owner.
- Next permitted action.
