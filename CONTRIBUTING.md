# Contributing

Thanks for helping improve the Kiro Crew Project Setup Skill.

## Before opening a pull request

1. Keep the skill focused on Kiro Crew project setup, hardening, validation, GitHub issue automation, and service troubleshooting.
2. Keep critical safety boundaries in `SKILL.md`; route detailed or version-specific guidance to `references/`.
3. Do not add credentials, tokenized URLs, private logs, proprietary project data, or employer-confidential information.
4. Mark version-specific Kiro Crew behavior clearly and include the tested version.
5. Keep JSON templates syntactically valid even before placeholders are replaced.
6. Preserve the read-only behavior of `kirocrew_preflight.py` unless a new state-changing mode is explicitly named and separately confirmed by the user.

## Validation

At minimum:

```bash
jq empty skills/kirocrew-project-setup/assets/agents/coordinator.template.json
jq empty skills/kirocrew-project-setup/assets/agents/developer.template.json
jq empty skills/kirocrew-project-setup/assets/agents/github-issue-developer.template.json
python3 skills/kirocrew-project-setup/scripts/kirocrew_preflight.py --help
```

When Kiro CLI is installed, also run:

```bash
kiro-cli agent validate --path skills/kirocrew-project-setup/assets/agents/coordinator.template.json
kiro-cli agent validate --path skills/kirocrew-project-setup/assets/agents/developer.template.json
kiro-cli agent validate --path skills/kirocrew-project-setup/assets/agents/github-issue-developer.template.json
```

If you have access to an Agent Skills validator, validate the `skills/kirocrew-project-setup` directory as well.

## Pull requests

Describe:

- The problem being solved.
- Whether the change is general or version-specific.
- Commands and environments used for validation.
- Any change to autonomy, permissions, external actions, or human approval gates.
