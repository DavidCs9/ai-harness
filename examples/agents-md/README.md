# AGENTS.md examples

`AGENTS.md` is the always-on instruction file read by Codex, OpenCode, Cursor,
and other harnesses. Claude Code uses `CLAUDE.md`; symlink or import the same
content rather than maintaining two files.

These examples show the shape, not a prescription. Copy the closest one into a
project root and delete what does not apply.

| Example | Use when |
| --- | --- |
| [`minimal-app.md`](minimal-app.md) | A single application or service with one toolchain. |
| [`polyglot-monorepo.md`](polyglot-monorepo.md) | Multiple packages, languages, or deployables in one repository. |

Keep an `AGENTS.md` short. State facts the agent cannot infer from the code,
the commands it must run, and the boundaries it must respect. Move procedures
into `skills/` so they load only when needed.
