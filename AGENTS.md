# Working in ai-harness

This repository is the canonical source for portable AI-harness configuration. Harnesses read linked copies, so changes made here propagate; changes made inside `~/.claude`, `~/.agents`, or `.opencode` are overwritten or missed.

## Direction of truth

- Edit only files in this repository. Never edit installed copies under a harness directory.
- Treat `skills/`, `agents/`, `commands/`, `rules/`, `mcp/`, and `examples/` as content. Treat `scripts/`, `templates/`, and `docs/` as infrastructure.
- Keep canonical content portable. When a field or feature exists only in one harness, record it in `docs/portability.md` instead of baking it into the shared file.
- Do not add directories or placeholder files that have no current content. Empty structure is noise; create it when the first real artifact needs it.

## Conventions

- Use lowercase kebab-case for skill directories, agent files, and command files.
- Skills: `skills/<name>/SKILL.md` with `name` and `description` frontmatter. The name must match the directory.
- Agents and commands: `agents/<name>.md` and `commands/<name>.md` with `description` frontmatter.
- Write documentation in English and preserve exact interface names, paths, and identifiers.
- Reference supporting skill files with paths relative to the skill directory, such as `references/schema.md`.
- Rules are composed into harness instruction files by `install.py --kind rules`; do not paste them into `~/.codex` or `.claude` by hand.
- Never commit credentials, tokens, or machine-specific absolute paths. Use environment variable placeholders in `mcp/` examples.

## Before committing

Run the checks that apply:

```bash
python3 scripts/validate.py --strict
python3 scripts/catalog.py --check
```

If you added or renamed an asset, regenerate the catalog first:

```bash
python3 scripts/catalog.py
```

`validate.py` enforces frontmatter shape, kebab-case names, skill-to-directory matching, description length, unreplaced template placeholders, referenced resource paths, and JSON validity in `mcp/`. Warnings fail under `--strict`.

## Quality bar for skills

Read `docs/authoring.md` before writing a new skill. In short: one job per skill, a discriminating description, a lean imperative body, progressive disclosure for details, and scripts only for deterministic or repetitive work. Explain why a rule matters rather than stacking absolute commands.
