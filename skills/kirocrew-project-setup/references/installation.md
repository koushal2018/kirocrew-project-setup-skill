# Install and share this skill

This directory follows the Agent Skills layout: a required `SKILL.md` plus optional `scripts/`, `references/`, `assets/`, and host-specific metadata. Copy or symlink the whole directory so relative links continue to work.

## Codex

Current Codex loads project skills from `.agents/skills` and personal skills from `~/.agents/skills`.

Project-local installation:

```bash
mkdir -p /absolute/path/to/repository/.agents/skills
cp -R /absolute/path/to/kirocrew-project-setup /absolute/path/to/repository/.agents/skills/
```

Personal installation:

```bash
mkdir -p ~/.agents/skills
ln -s /absolute/path/to/kirocrew-project-setup ~/.agents/skills/kirocrew-project-setup
```

Codex follows symlinked skill folders. Invoke it explicitly the first time with `$kirocrew-project-setup`. Restart Codex if a newly installed skill does not appear.

Some older/local Codex setups have used `~/.codex/skills`; prefer the locations reported by the currently installed Codex documentation or skill manager.

## Claude Code

Claude Code discovers:

- Personal skills at `~/.claude/skills/<skill-name>/SKILL.md`.
- Project skills at `.claude/skills/<skill-name>/SKILL.md`.
- Plugin skills under a plugin's `skills/<skill-name>/SKILL.md`.

Example personal symlink:

```bash
mkdir -p ~/.claude/skills
ln -s /absolute/path/to/kirocrew-project-setup ~/.claude/skills/kirocrew-project-setup
```

Invoke it explicitly with `/kirocrew-project-setup` for the first test. Claude-specific frontmatter fields were intentionally avoided so the core skill remains portable.

## Other compatible assistants

For an assistant that implements the open Agent Skills format:

1. Find its documented user or project skill root.
2. Copy this entire directory into a subdirectory named `kirocrew-project-setup`.
3. Preserve `SKILL.md` at the package root.
4. Confirm the host permits local shell execution before expecting the preflight script to run.
5. Invoke the skill explicitly and ask it for a read-only setup assessment first.

The `agents/openai.yaml` file adds Codex/ChatGPT interface metadata. Other assistants may ignore it safely; `SKILL.md` remains the portable source of behavior.

## Recommended first prompt

```text
Use the kirocrew-project-setup skill to inspect this repository and propose a safe Kiro Crew team. Do read-only discovery first. Do not install a service, change GitHub state, enable unattended work, publish, deploy, or merge until I explicitly approve those actions.
```

## Package verification

Before sharing:

```bash
python3 /path/to/skill-creator/scripts/quick_validate.py /absolute/path/to/kirocrew-project-setup
python3 /absolute/path/to/kirocrew-project-setup/scripts/kirocrew_preflight.py --repo /absolute/path/to/test-repository
```

Also parse the JSON templates and inspect the archive contents. Never package credentials, generated dashboard tokens, logs containing secrets, project-specific private data, or a configured `.env`.
