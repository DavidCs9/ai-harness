# MCP examples

Configuration examples for Model Context Protocol servers, kept free of
secrets. Each `*.json` file in this directory must be valid JSON; CI checks it.

Use environment variable placeholders rather than literal values:

```json
{
  "mcpServers": {
    "example": {
      "command": "npx",
      "args": ["-y", "@example/mcp-server"],
      "env": {
        "EXAMPLE_API_KEY": "${EXAMPLE_API_KEY}"
      }
    }
  }
}
```

## Format differs by harness

| Harness | Config file | Shape |
| --- | --- | --- |
| Claude Code / Cursor | `.mcp.json`, `.cursor/mcp.json` | `{"mcpServers": {...}}` |
| Codex | `~/.codex/config.toml` | `[mcp_servers.<name>]` tables |
| OpenCode | `opencode.json` | `{"mcp": {"<name>": {"type": "local", "command": [...]}}}` |

Exact snippets live in [`docs/portability.md`](../docs/portability.md#mcp-servers).
Name example files after the server, such as `github.json`, and document any
required environment variables in the file or in a sibling `.md`.
