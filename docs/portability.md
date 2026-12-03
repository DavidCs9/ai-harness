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
| Codex | — | No file-based subagent definitions; use the contract as a prompt or fold it into `AGENTS.md` |
| Cursor | — | No equivalent |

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

| Harness | File |
| --- | --- |
| Codex | `AGENTS.md` (repository, nested, or `~/.agents/AGENTS.md`) |
| OpenCode | `AGENTS.md` |
| Cursor | `AGENTS.md` or `.cursor/rules/*.mdc` |
| Claude Code | `CLAUDE.md` |

To share one source, keep `AGENTS.md` canonical and make `CLAUDE.md` a symlink
or an import (`@AGENTS.md`). Do not maintain two divergent copies.

`AGENTS.md` is read on every turn. Keep it short; move procedures into skills so
they cost context only when used.

## MCP servers

The same server definition expressed per harness:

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

**OpenCode** (`opencode.json`):

```json
{
  "mcp": {
    "github": {
      "type": "local",
      "command": ["npx", "-y", "@modelcontextprotocol/server-github"],
      "environment": { "GITHUB_TOKEN": "${GITHUB_TOKEN}" },
      "enabled": true
    }
  }
}
```

Remote servers add a URL and transport instead of a command. Keep secrets in the
environment, never in this repository.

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
- **Codex** has no project-level custom prompt directory and no subagent files.
- **Claude Code** does not read `AGENTS.md` directly; bridge it with `CLAUDE.md`.
- **OpenCode** derives skill IDs from paths, so folder names must be unique and
  kebab-case even though the runtime does not enforce it.
- **Frontmatter is not portable beyond `name` and `description`.** Anything else
  needs a harness-specific copy.

## Sources

- Claude Code skills: <https://code.claude.com/docs/en/skills>
- Codex skills: <https://developers.openai.com/codex/skills>
- OpenCode skills: <https://opencode.ai/docs/skills>
- Agent Skills specification: <https://agentskills.io/specification>
