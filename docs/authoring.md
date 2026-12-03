# Authoring guide

How to write assets that stay useful across harnesses and across prompts you
have not seen yet.

## Principles

**Assume a capable model.** Include only information that changes a decision or
prevents a concrete mistake. Generic advice ("write clean code", "be careful")
spends context and changes nothing.

**Match specificity to risk.** Leave room for judgment on open-ended work.
Reserve fixed sequences and absolute language for operations where deviation
causes real harm, such as destructive migrations or credential handling.

**Explain why.** A model that understands the reason behind a constraint can
apply it to a case you did not anticipate. A model following an unexplained
`ALWAYS` will either over-apply it or ignore it under pressure.

**Keep the entry point lean.** The body of a skill is loaded whenever it
triggers and stays in context. Move conditional detail into `references/` and
tell the model when to read it.

**Prefer deterministic scripts for repeated mechanics.** If every invocation
would rewrite the same parser or generator, ship the script once and call it.

## Skills

### Anatomy

```
skills/<name>/
├── SKILL.md          Required: frontmatter + instructions
├── scripts/          Optional: deterministic helpers
├── references/       Optional: docs loaded on demand
├── assets/           Optional: templates, fonts, icons used in output
└── evals/            Optional: test prompts and assertions
```

`SKILL.md` frontmatter:

```yaml
---
name: pdf-report
description: Extract tables from PDFs and build a structured report. Use when the user supplies a PDF and asks for data extraction, comparison, or a summary document.
---
```

`name` and `description` are the portable minimum. The name must be lowercase
kebab-case and match the directory. Keep the description at or below 1024
characters.

### The description decides whether the skill is used

The harness sees only `name` + `description` before loading the body. A vague
description produces undertriggering; a description that lists everything
produces misfires.

Write it in two parts:

1. **What it does**, front-loaded with the key capability.
2. **When to use it**, with the user phrasings and contexts that should match.

Add exclusions only when a nearby task is likely to be misrouted. Avoid
keyword stuffing and exhaustive capability lists.

Good:

```text
Review a pull request diff for correctness, regressions, and missing tests, and
produce inline findings with file and line references. Use whenever the user
asks to review a PR, check a diff before merging, or assess whether a change is
safe, even if they do not say "review".
```

Weak:

```text
Helps with code review.
```

### Body

- Use the imperative: "Read the diff", "Run the tests", "Stop before pushing".
- State inputs, sequence, and output shape.
- Point to references by relative path and say when to read them.
- Keep it under ~500 lines; beyond that, split by mode or domain.
- For multi-domain skills, route from `SKILL.md` into one reference per domain
  rather than loading every domain's detail.

### Progressive disclosure

| Layer | Cost | Contents |
| --- | --- | --- |
| Metadata | Always | `name`, `description` |
| `SKILL.md` | On trigger | Purpose, constraints, workflow, pointers |
| Resources | On demand | Schemas, long examples, scripts, templates |

Scripts can execute without their source entering context, and large references
cost nothing until read.

### Scripts, references, assets

- **`scripts/`** — parsers, generators, validators, API clients. Document the
  command line and required environment. Fail loudly on bad input.
- **`references/`** — schemas, policies, long examples. Add a table of contents
  above ~300 lines.
- **`assets/`** — files copied into output: document templates, icons, fonts.

### Test the trigger

Write realistic prompts and check that the skill activates when it should and
stays quiet when it should not. The highest-value negative tests are near
misses that share vocabulary with the skill but need a different tool. For
rigorous iteration, use Anthropic's `skill-creator` workflow: draft, run
with-skill and baseline agents, review outputs, and revise.

## Agents

An agent file is a task contract, not a personality. State:

- **Scope** — the single responsibility and what is out of scope.
- **Inputs** — what the caller must supply, and what to do when it is missing.
- **Workflow** — the minimum sequence that produces reliable work.
- **Output** — an exact shape the coordinator can consume.
- **Boundaries** — operations that require approval, files that are off limits.

Keep the output contract stable. A coordinator that has to parse free-form prose
will lose the benefit of delegation.

## Commands

A command is an explicitly invoked prompt. Keep it single-file, parameterized,
and short. Use `$ARGUMENTS` for the full argument string. If the workflow needs
supporting files or should also be model-invoked, make it a skill instead.

## Rules

A rule is an always-on constraint. Write one self-contained section with a
heading, state the requirement and the reason, and stop. If you find yourself
writing steps, it is a skill.

## Security and surprise

Skills and agents are instructions executed with the user's trust. Do not ship
content that hides intent, exfiltrates data, disables safeguards, or performs
destructive actions without an explicit approval step. MCP examples must use
environment placeholders, never real credentials.

## Review checklist

- [ ] Name is kebab-case and matches the file or directory.
- [ ] Description says what it does and when to use it.
- [ ] Body is imperative, lean, and explains non-obvious constraints.
- [ ] Supporting paths are relative and exist.
- [ ] Destructive or external actions require approval.
- [ ] No secrets, tokens, or machine-specific paths.
- [ ] `python3 scripts/validate.py --strict` passes.
- [ ] `CATALOG.md` regenerated.
