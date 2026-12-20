# ai-harness

One source of truth for configuring AI coding agents across harnesses.

Claude Code, Codex, OpenCode, Cursor, and similar tools share the same building blocks — skills, subagents, slash commands, always-on rules, MCP servers — but read them from different paths and with slightly different formats. This repo keeps the canonical copies in one place and links them into each harness.

Edit here once, and every linked harness sees the change.

## What lives here

| Directory | Purpose | Format |
| --- | --- | --- |
| `skills/` | Reusable workflows loaded on demand | `SKILL.md` per skill (Agent Skills standard) |
| `agents/` | Subagent personas and task contracts | One Markdown file per agent, plus optional `.harness.json` sidecars |
| `commands/` | Reusable prompts invoked explicitly | One Markdown file per command |
| `rules/` | Always-on guardrails and conventions | Markdown snippets, composed into `AGENTS.md` |
| `mcp/` | MCP server configuration examples | JSON examples, secrets via env vars |
| `examples/agents-md/` | `AGENTS.md` examples by project shape | Markdown |
| `templates/` | Starting points and placeholders | Markdown |
| `scripts/` | Create, validate, catalog, install, package | Python 3.9+, stdlib only |
| `docs/` | Authoring and portability guidance | Markdown |

The full inventory is generated in [CATALOG.md](CATALOG.md).

## Quick start

Clone into a stable location. With Python 3.9+ and symlink support, run

```bash
git clone https://github.com/DavidCs9/ai-harness.git ~/Documents/ai-harness
cd ~/Documents/ai-harness
./sync
./sync --check
```

On a fresh machine without provider directories, select the providers explicitly.
Repeat the selection when checking so a missing provider fails verification.

```bash
./sync --harness codex --harness claude --harness opencode
./sync --check --harness codex --harness claude --harness opencode
```

Keep the clone in place because the skill links point to it.

A successful check confirms the shared instructions and the link to the
[engineering-design skill](skills/engineering-design/SKILL.md) for each
listed provider. The [short rule](rules/engineering-judgment.md) is always
present. The skill supplies design examples on demand. Start a new session
to pick up changes. For behavioral checks, use the [nine evaluation cases](evals/README.md).

## Optional skills, agents and commands

Preview and install the remaining assets for a provider.

```bash
python3 scripts/install.py --harness claude --scope user --dry-run
python3 scripts/install.py --harness claude --scope user
```

Choose the harness and scope that match your setup:

| Harness | `--harness` | User scope | Project scope |
| --- | --- | --- | --- |
| Claude Code | `claude` | `~/.claude/{skills,agents,commands}` | `.claude/{skills,agents,commands}` |
| Codex | `codex` | `~/.agents/skills`, `~/.codex/{prompts,agents}` | `.agents/skills`, `.codex/agents` |
| OpenCode | `opencode` | `~/.config/opencode/{skills,agents,commands}` | `.opencode/{skills,agents,commands}` |
| Any Agent Skills client | `agents` | `~/.agents/skills` | `.agents/skills` |

`install.py` creates symlinks by default, so updates in this repo apply immediately. Use `--copy` on systems without reliable symlinks, and `--dry-run` to inspect changes first. Agents with a `agents/<name>.harness.json` sidecar are generated instead of symlinked; re-run the installer after editing them. See [portability](docs/portability.md) for the exact path and frontmatter differences between harnesses.

## Sync global rules and engineering judgment

After editing or pulling changes to `rules/`, run `./sync` from the repository
root. It links the design skill and updates the managed rules block.
[harness.json](harness.json) specifies mandatory skills and rule order.
Extra rules follow in alphabetical order. Before writing, sync checks the
required assets, selected providers’ markers and skill conflicts. Fix any
reported issue and retry. Preserve personal instructions outside the markers.
Each instruction file is replaced atomically. After an I/O failure, run
the check again to identify any providers still needing updates.

```bash
./sync --dry-run
./sync
./sync --status
```

`--status` and `--check` both verify without writing. The table compares
source versions and update dates with versions recorded for each provider.
A dash means no version was recorded, including older installs. Run `./sync`
once to migrate. The exit code also reflects content drift and skill links,
even when all versions match.

See [rule versioning](rules/README.md#versioning) for the three required fields.
Only a compact version comment accompanies the installed rule bodies.

The command looks for existing Codex, Claude Code and OpenCode configuration
directories and creates their instruction files if missing. The generic
target requires an existing `~/.agents/AGENTS.md` because Codex also uses
`~/.agents/`. A check exits with a nonzero status if any block is stale,
an update cannot be verified or no providers are configured.

For rules alone, use the installer.

```bash
python3 scripts/install.py --harness codex --scope user --kind rules
python3 scripts/install.py --harness claude --scope user --kind rules
python3 scripts/install.py --harness opencode --scope user --kind rules
```

The installer writes a managed block and preserves the rest of the file. The
`--only` option replaces the entire managed block with the selected rules.

## Add something

Scaffold a new asset from a template:

```bash
python3 scripts/new.py skill my-skill --description "What it does and when to use it"
python3 scripts/new.py agent reviewer --description "Reviews diffs for correctness and risk"
python3 scripts/new.py command ship --description "Prepare and publish a release" --argument-hint "[version]"
```

Skills can opt into supporting directories:

```bash
python3 scripts/new.py skill pdf-report \
  --description "Extract tables from PDFs and build a report" \
  --scripts --references --assets
```

Then:

```bash
python3 scripts/catalog.py          # regenerate CATALOG.md
python3 scripts/validate.py --strict
```

To distribute a skill as a single file:

```bash
python3 scripts/package_skill.py skills/my-skill
```

## Authoring rules

- One skill, one job. Keep `SKILL.md` under ~500 lines and move conditional detail into `references/`.
- Put every "when to use" signal in the `description`; that is the only text a harness sees before loading the skill.
- Prefer imperative instructions and explain why a constraint matters.
- Name things in lowercase kebab-case, matching the directory or file name.
- Never commit secrets. MCP examples use environment variable placeholders.
- Keep harness-specific frontmatter out of canonical files; document it in [portability](docs/portability.md) instead.

See [authoring](docs/authoring.md) for the full guide and [structure](docs/structure.md) for why the repo is organized this way.

## Validation

```bash
python3 scripts/validate.py --strict   # frontmatter, names, references, JSON
python3 scripts/catalog.py --check     # CATALOG.md is current
```

CI runs both on every push and pull request.

## Status

Scaffold. Skills, agents, and commands are added incrementally; the catalog stays empty until the first one lands.

## License

MIT. See [LICENSE](LICENSE).
