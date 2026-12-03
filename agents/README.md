# Agents

Subagent definitions: narrow, reusable task contracts that a main agent can
delegate to. Each file is one Markdown document with `name` and `description`
frontmatter and a body that states scope, inputs, workflow, output shape, and
boundaries.

```bash
python3 scripts/new.py agent reviewer \
  --description "Reviews a diff for correctness, regressions, and missing tests. Use after implementation or before opening a pull request."
```

## Format

```markdown
---
name: reviewer
description: ...
---

## Scope
## Inputs
## Workflow
## Output
## Boundaries
```

Keep the contract concrete. A subagent that is told to "review the code" will
invent its own notion of quality; one that receives a diff, a list of invariants,
and a required output shape will produce something the coordinator can use.

## Harness support

| Harness | Support |
| --- | --- |
| Claude Code | Native: copy to `.claude/agents/<name>.md` (project) or `~/.claude/agents/` (user). |
| OpenCode | Native: `.opencode/agent/<name>.md` or `~/.config/opencode/agent/`. |
| Codex | Native custom agents, but in TOML: `.codex/agents/<name>.toml` or `~/.codex/agents/`, with `name`, `description`, and `developer_instructions`. Convert the Markdown body into `developer_instructions`. |
| Cursor | No equivalent; use rules or commands. |

The installer links agents for Claude Code and OpenCode. Codex custom agents need
a TOML conversion, so they are documented rather than linked automatically:

```bash
python3 scripts/install.py --harness claude --scope user --kind agents
```

Canonical files avoid harness-specific fields such as `tools`, `model`, or
`mode`. Add them in a harness-local copy, or document the mapping in
[`docs/portability.md`](../docs/portability.md).
