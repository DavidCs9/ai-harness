# Skills

Reusable workflows that a harness loads only when relevant. Each skill is a
directory with a `SKILL.md` and optional `scripts/`, `references/`, and
`assets/` siblings.

```
skills/
└── pdf-report/
    ├── SKILL.md
    ├── scripts/extract.py
    ├── references/schema.md
    └── assets/template.docx
```

## Add a skill

```bash
python3 scripts/new.py skill pdf-report \
  --description "Extract tables from PDFs and build a report. Use when the user provides a PDF and asks for structured data or a summary." \
  --scripts --references
```

Then edit `skills/pdf-report/SKILL.md`.

## Quality bar

- One job per skill.
- The `description` carries every trigger signal: what it does and when to use it.
- The body is imperative and explains why constraints exist.
- Details that are only sometimes useful belong in `references/`, with a pointer from `SKILL.md`.
- Deterministic or repetitive logic belongs in `scripts/`, not in prose the model must follow by hand.
- Reference supporting files with paths relative to the skill directory.
- Keep `SKILL.md` under ~500 lines.

## Portability

The Agent Skills layout is supported natively by Claude Code, Codex, OpenCode,
and other clients. Install with:

```bash
python3 scripts/install.py --harness claude --scope user
python3 scripts/install.py --harness codex --scope user
python3 scripts/install.py --harness opencode --scope user
```

Harness-specific frontmatter fields are documented in
[`docs/portability.md`](../docs/portability.md); keep them out of canonical
skills unless every target harness supports them.

## Package

```bash
python3 scripts/package_skill.py skills/pdf-report
```
