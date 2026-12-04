# MCP servers

Ready-to-use Model Context Protocol server configurations, kept free of
secrets. Each server has a documentation page plus one config snippet per
harness format.

## Available servers

| Server | Documentation | Configs |
| --- | --- | --- |
| Playwright | [playwright.md](playwright.md) | [Claude/Cursor](playwright.json), [OpenCode](playwright.opencode.json), [Codex](playwright.codex.toml) |

## Conventions

- Name files after the server: `playwright.json`, `playwright.opencode.json`,
  `playwright.codex.toml`, `playwright.md`.
- Keep secrets in environment variables, never in the file. Use the placeholder
  syntax of each harness.
- Prefer the harness's native `mcp add` command when installing; hand-edit
  configuration only when the CLI does not cover the option you need.
- Every `*.json` and `*.toml` file here is parsed by CI.

## Format differs by harness

| Harness | Config file | Shape |
| --- | --- | --- |
| Claude Code / Cursor | `.mcp.json`, `.cursor/mcp.json` | `{"mcpServers": {"<name>": {"command": "...", "args": []}}}` |
| Codex | `~/.codex/config.toml` or `.codex/config.toml` | `[mcp_servers.<name>]` with `command` and `args` |
| OpenCode | `opencode.json` or `~/.config/opencode/opencode.json` | `{"mcp": {"servers": {"<name>": {"type": "local", "command": []}}}}` |

OpenCode V2 nests servers under `mcp.servers`; it does not accept server names
directly under `mcp`. Use `disabled: true`, not `enabled`, to keep a server
configured without connecting it.

Exact snippets live in [`docs/portability.md`](../docs/portability.md#mcp-servers).
