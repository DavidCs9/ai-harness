# Commands

Explicit, parameterized prompts invoked by name instead of chosen by the model.
Use a command for a workflow you always want to start yourself, such as a
release, a migration, or a structured review.

```bash
python3 scripts/new.py command ship \
  --description "Prepare, verify, and publish a release" \
  --argument-hint "[version]"
```

## Format

```markdown
---
description: What the command does
argument-hint: "[version]"
---

The prompt body. Use $ARGUMENTS for the full argument string.
```

## Skills versus commands

Claude Code has merged custom commands into skills: a skill directory exposes a
`/skill-name` command and can bundle supporting files, while a file in
`.claude/commands/` still works for a single Markdown prompt. When a workflow
needs scripts or references, make it a skill. Keep this directory for prompts
that are genuinely single-file and explicitly invoked.

| Harness | Where commands load |
| --- | --- |
| Claude Code | `.claude/commands/*.md` or `~/.claude/commands/` (legacy; skills preferred). |
| OpenCode | `.opencode/commands/*.md` or `~/.config/opencode/commands/`; V2 also discovers `command/`. |
| Codex | `~/.codex/prompts/*.md`, invoked as a prompt; no project-level equivalent. |
| Cursor | Commands are not file-defined in the same way; adapt the prompt body. |

`review-pr` is the reference example: the coordinator gathers the PR metadata
and diff, then delegates the read-only analysis to the `code-reviewer` agent
defined in `agents/`. The command deliberately runs in the coordinator because
the reviewer has no shell and cannot fetch the diff itself.

```bash
python3 scripts/install.py --harness opencode --scope project --kind commands
```
