# Playwright MCP

Browser automation for agents: navigate pages, click, type, read the DOM,
inspect console and network activity, and take screenshots. Uses Microsoft's
[`@playwright/mcp`](https://github.com/microsoft/playwright-mcp) over stdio.

## Prerequisites

- Node.js 18 or newer, with `npx` available.
- A Playwright browser. If none is installed:

  ```bash
  npx playwright install chromium
  ```

The first launch downloads the MCP package, so it can take a few seconds.

## Install

Use the harness's native CLI. These write the right config format for you.

### Claude Code

```bash
# Every project
claude mcp add playwright --scope user -- npx -y @playwright/mcp@latest

# This project only (.mcp.json)
claude mcp add playwright --scope project -- npx -y @playwright/mcp@latest
```

### Codex

```bash
codex mcp add playwright -- npx -y @playwright/mcp@latest
```

Or append [`playwright.codex.toml`](playwright.codex.toml) to
`~/.codex/config.toml` (user) or `.codex/config.toml` (project).

### OpenCode

```bash
# Every project
opencode mcp add playwright --global -- npx -y @playwright/mcp@latest

# This project only
opencode mcp add playwright -- npx -y @playwright/mcp@latest
```

Or merge [`playwright.opencode.json`](playwright.opencode.json) into
`opencode.json` / `~/.config/opencode/opencode.json`.

### Cursor

Copy or merge [`playwright.json`](playwright.json) into `.cursor/mcp.json`
(project) or `~/.cursor/mcp.json` (user).

## Raw config

Claude Code, Cursor, and most `mcpServers`-style clients accept
[`playwright.json`](playwright.json) directly. For a Claude Code project, that
file can be used as `.mcp.json`.

## Options

Append flags to `args` after the package name:

| Flag | Effect |
| --- | --- |
| `--headless` | Run without a visible browser window. Use it on servers and CI. |
| `--browser <name>` | `chrome` (default), `firefox`, `webkit`, or `msedge`. |
| `--isolated` | Keep the browser profile in memory and do not save it to disk. |
| `--user-data-dir <path>` | Persist the profile, including cookies and logins, across sessions. |

Example with headless Chrome:

```json
{
  "mcpServers": {
    "playwright": {
      "command": "npx",
      "args": ["-y", "@playwright/mcp@latest", "--headless", "--browser", "chrome"]
    }
  }
}
```

By default Playwright MCP creates a temporary profile for the session. Use
`--isolated` to keep it in memory, or `--user-data-dir` to persist logins across
sessions. Avoid signing in to sensitive accounts from an agent-controlled
browser.

## Verify

```bash
claude mcp list
codex mcp list
opencode mcp list
```

Then ask the agent to open `https://example.com` and take a screenshot. A
working server lists browser tools such as `browser_navigate`,
`browser_click`, and `browser_take_screenshot`.

## Troubleshooting

- **Browser executable missing**: run `npx playwright install chromium`.
- **Server starts slowly the first time**: `npx` is downloading the package.
- **No visible window on a remote machine**: add `--headless`.
- **Stale logins or unexpected state**: add `--isolated`.
