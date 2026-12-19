# Repository structure

The repo separates canonical content, infrastructure, and generated files.

```
ai-harness/
├── skills/          Canonical reusable workflows
├── agents/          Canonical subagent contracts and .harness.json sidecars
├── commands/        Canonical explicit prompts
├── rules/           Canonical always-on constraints
├── mcp/             MCP configuration examples
├── examples/        Illustrative AGENTS.md files
├── templates/       Starting points used by scripts/new.py
├── scripts/         Tooling (stdlib Python)
├── docs/            Authoring and portability guidance
├── CATALOG.md       Generated inventory
└── README.md
```

## Why this shape

**Content by kind, not by harness.** A skill works in several harnesses; storing
it under `claude/` or `codex/` would force duplication and drift. Portability
notes live in `docs/portability.md` instead.

**Canonical content is harness-neutral.** Shared files carry only fields every
target understands. Harness extensions are added at install time or documented
as exceptions.

**Installation is a link, not a build.** Symlinks mean one edit updates every
harness immediately. `--copy` exists for systems where links are unreliable.

**Generated files are checked, not trusted.** `CATALOG.md` is produced from
frontmatter and CI fails when it is stale.

## Adding a new asset kind

1. Create the top-level directory with a `README.md` explaining what belongs.
2. Add a template under `templates/<kind>/`.
3. Extend `scripts/new.py`, `scripts/validate.py`, `scripts/catalog.py`, and
   `scripts/install.py` if the kind is installable.
4. Document the harness mapping in `docs/portability.md`.
5. Wire the validator into CI.

Do not add a directory before there is content for it. Empty scaffolding is
cheaper to create later than to maintain now.

## Naming

- Directories and files: lowercase kebab-case.
- Skill directory and `name` must match.
- Agent and command stems become the invocation name.
- Agent harness overrides use `agents/<name>.harness.json`; the stem must match an agent file.
- Use verbs for actions (`review-diff`, `ship`) and nouns for reference material.

## Scripts

| Script | Purpose |
| --- | --- |
| `new.py` | Scaffold a skill, agent, or command from a template |
| `validate.py` | Check frontmatter, names, references, JSON |
| `catalog.py` | Generate or verify `CATALOG.md` |
| `install.py` | Link or copy assets into a harness, or sync rules into instruction files |
| `package_skill.py` | Build a `.skill` zip for one skill |

All scripts are Python 3.9+ and use only the standard library.
