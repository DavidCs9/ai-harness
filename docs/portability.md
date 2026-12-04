# Portability

Where each harness reads configuration, what it supports, and how to adapt
canonical assets without duplicating them.

Paths verified against vendor documentation in December 2026. Harness behavior
changes; treat this as a map, not a guarantee.

## Skills

The Agent Skills layout (`<name>/SKILL.md` plus optional resources) is the most
portable asset type.

| Harness | User scope | Project scope | Notes |
| --- | --- | --- | --- |
| Claude Code | `~/.claude/skills/` | `.claude/skills/` | Also reads `--add-dir` directories. Symlinked skill directories are supported. |
| Codex | `~/.agents/skills/` | `.agents/skills/` | Scans `.agents/skills` from the working directory to the repository root. Symlinked folders are followed. |
| OpenCode | `~/.config/opencode/skills/` | `.opencode/skills/` | Compatibility reads `~/.claude/skills`, `~/.agents/skills`, `.claude/skills`, and `.agents/skills`. |
| Cursor | — | — | No native skill loader; convert to a rule or command. |

`~/.agents/skills` is the simplest cross-harness target: Codex and OpenCode both
read it, so one link covers both.

### Frontmatter differences

| Field | Claude Code | Codex | OpenCode |
| --- | --- | --- | --- |
| `name` | Display/command name; defaults to directory | Required | Display label; ID comes from path |
| `description` | Recommended; drives invocation | Required; drives invocation | Drives discovery |
| `allowed-tools` | Supported | — | — |
| `disable-model-invocation` | Supported | — | Equivalent to `metadata.opencode/autoinvoke: false` |
| `context: fork` | Supported | — | — |
| `metadata` | Ignored | Supported | Supported (`opencode/autoinvoke`) |

Canonical skills in this repo use only `name` and `description`. If a skill
needs a harness-specific field, either add it in that harness's copy or create
a thin harness-specific variant and document it here.

## Agents

| Harness | Location | Format |
| --- | --- | --- |
| Claude Code | `.claude/agents/*.md` or `~/.claude/agents/` | `name`, `description`, optional `tools`, `model`; body is the system prompt |
| OpenCode | `.opencode/agent/*.md` or `~/.config/opencode/agent/` | `description`, optional `mode: subagent`, `model`, `tools` |
| Codex | `.codex/agents/*.toml` or `~/.codex/agents/` | TOML with `name`, `description`, `developer_instructions`, optional model settings |
| Cursor | — | No equivalent |

Codex custom agents are TOML rather than Markdown, so the installer does not link
them. Convert the canonical body into `developer_instructions` when you need the
same contract there. Codex also supports built-in `default`, `worker`, and
`explorer` agents plus ad-hoc parallel subagent workflows driven by `AGENTS.md`
or skill instructions.

The canonical files keep the same body. Add harness-specific frontmatter in the
installed copy when needed; do not delete the portable fields.

## Commands

| Harness | Location | Invocation |
| --- | --- | --- |
| Claude Code | `.claude/commands/*.md`, `~/.claude/commands/` | `/name`; skills are the preferred format |
| OpenCode | `.opencode/command/*.md`, `~/.config/opencode/command/` | `/name` |
| Codex | `~/.codex/prompts/*.md` | Prompt selection; user scope only |
| Cursor | — | Use a rule or a chat prompt |

Claude Code and OpenCode substitute `$ARGUMENTS`; both also accept named
positional arguments. Keep the body free of harness-specific templating.

## Always-on instructions

| Harness | Global file | Project file |
| --- | --- | --- |
| Claude Code | `~/.claude/CLAUDE.md` | `CLAUDE.md` |
| Codex | `~/.codex/AGENTS.md` (or `AGENTS.override.md`) | `AGENTS.md` at the repo root and nested directories |
| OpenCode | `~/.config/opencode/AGENTS.md` | `AGENTS.md` from the workspace upward |
| Cursor | Rule settings | `AGENTS.md` or `.cursor/rules/*.mdc` |

To share one source, keep `AGENTS.md` canonical and make `CLAUDE.md` a symlink
or an import (`@AGENTS.md`). Do not maintain two divergent copies.

Codex reads `AGENTS.override.md` instead of `AGENTS.md` when the override exists
in the same directory, so a managed block in `AGENTS.md` is ignored while an
override is active. OpenCode falls back to `~/.claude/CLAUDE.md` only when the
global OpenCode file is absent.

`AGENTS.md` is read on every turn. Keep it short; move procedures into skills so
they cost context only when used.

### Sync rules into instruction files

`rules/` holds composable snippets. Install them into a harness instruction file
inside a managed block that leaves surrounding content untouched:

```bash
python3 scripts/install.py --harness codex --scope user --kind rules --only hub-and-spoke
python3 scripts/install.py --harness claude --scope project --project-root . --kind rules
python3 scripts/install.py --harness opencode --scope user --kind rules --check
```

The block is delimited by `<!-- ai-harness:begin -->` and
`<!-- ai-harness:end -->`. Re-running replaces only that block, so personal
rules outside it survive. `--check` fails when the block is missing or stale.

## MCP servers

The same server definition expressed per harness. The [Playwright MCP](../mcp/playwright.md)
files are a working example.

**Claude Code / Cursor** (`.mcp.json` or `.cursor/mcp.json`):

```json
{
  "mcpServers": {
    "github": {
      "command": "npx",
      "args": ["-y", "@modelcontextprotocol/server-github"],
      "env": { "GITHUB_TOKEN": "${GITHUB_TOKEN}" }
    }
  }
}
```

**Codex** (`~/.codex/config.toml`):

```toml
[mcp_servers.github]
command = "npx"
args = ["-y", "@modelcontextprotocol/server-github"]
env = { GITHUB_TOKEN = "${GITHUB_TOKEN}" }
```

**OpenCode** (`opencode.json`, V2 shape):

```json
{
  "mcp": {
    "servers": {
      "github": {
        "type": "local",
        "command": ["npx", "-y", "@modelcontextprotocol/server-github"],
        "environment": { "GITHUB_TOKEN": "{env:GITHUB_TOKEN}" }
      }
    }
  }
}
```

OpenCode nests servers under `mcp.servers` and uses `{env:NAME}` for
environment substitution. Remote servers use `"type": "remote"` and a `url`
instead of a command. Keep secrets in the environment, never in this
repository.

## Installation strategy

`scripts/install.py` links canonical assets into a harness root:

```bash
# Symlink (default). Edits here apply immediately.
python3 scripts/install.py --harness claude --scope user

# Preview first.
python3 scripts/install.py --harness codex --scope project --dry-run

# Copy for systems without reliable symlinks.
python3 scripts/install.py --harness opencode --scope user --copy
```

The installer never deletes a real directory. If a destination exists, it skips
unless `--force` is passed, and `--force` only replaces files or symlinks.

### Recommended setup

| Goal | Command |
| --- | --- |
| Claude Code everywhere | `--harness claude --scope user` |
| Codex and OpenCode everywhere | `--harness agents --scope user` |
| One project only | `--harness <name> --scope project --project-root .` |

## Known gaps

- **Cursor** has no skill or subagent loader; only rules and project instructions.
- **Codex** custom agents are TOML (`developer_instructions`), not Markdown, and
  custom prompts are user-scope only.
- **Claude Code** does not read `AGENTS.md` directly; bridge it with `CLAUDE.md`.
- **OpenCode** derives skill IDs from paths, so folder names must be unique and
  kebab-case even though the runtime does not enforce it.
- **Frontmatter is not portable beyond `name` and `description`.** Anything else
  needs a harness-specific copy.
- **Codex `AGENTS.override.md` wins over `AGENTS.md`** in the same directory; a
  managed block in `AGENTS.md` has no effect while an override is active.

## Sources

- Claude Code skills: <https://code.claude.com/docs/en/skills>
- Codex skills: <https://developers.openai.com/codex/skills>
- OpenCode skills: <https://opencode.ai/docs/skills>
- Agent Skills specification: <https://agentskills.io/specification>
