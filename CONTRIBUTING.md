# Contributing

This is primarily a personal configuration repository, but improvements that make the assets more portable or the tooling more reliable are welcome.

## Workflow

1. Branch from an up-to-date `main`.
2. Add or edit canonical content under `skills/`, `agents/`, `commands/`, `rules/`, `mcp/`, or `examples/`. Do not edit generated or installed copies.
3. Regenerate the catalog and run the checks:
   ```bash
   python3 scripts/catalog.py
   python3 scripts/validate.py --strict
   ```
4. Open a pull request describing what changed, which harnesses you verified, and any portability caveats.

## Content expectations

- **Skills** follow the Agent Skills standard: `skills/<name>/SKILL.md`, kebab-case name matching the directory, and a `description` that says both what the skill does and when to use it.
- **Agents** are Markdown task contracts, not chat personas. State scope, workflow, output shape, and boundaries. Put harness-only frontmatter in `agents/<name>.harness.json`; keep the Markdown portable.
- **Commands** are explicit prompts. Keep them short and parameterized with `$ARGUMENTS` or named arguments.
- **Rules** are composable snippets; each should stand alone and be safe to include in an `AGENTS.md`.
- **MCP examples** must not contain real secrets. Use `${ENV_VAR}` placeholders and document required variables.
- **Examples** are illustrative, not normative. Mark assumptions clearly.

## Naming and docs

Use lowercase kebab-case everywhere. Write in English. When behavior differs by harness, link to `docs/portability.md` rather than duplicating the matrix.

## Reporting problems

Open an issue with the harness and version, the command you ran, the observed behavior, and the smallest reproduction you can share. Remove tokens, local paths, and personal data from logs.
