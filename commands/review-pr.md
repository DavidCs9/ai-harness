---
description: Review a pull request or branch diff with the isolated code-reviewer subagent
argument-hint: "[PR number, URL, or base..head]"
---

# Review a pull request

Target: $ARGUMENTS

If the target is empty, review the current branch against the repository's
default branch.

## 1. Gather evidence

Do this step in the coordinator. The reviewer has no shell and cannot fetch the
diff itself.

1. Read the repository's `AGENTS.md`, contributing guide, and any files under
   `docs/` that define invariants for the changed area.
2. Collect the PR metadata when the target is a PR:

   ```bash
   gh pr view <target> \
     --json number,title,body,url,state,mergeable,baseRefName,headRefName,author,statusCheckRollup
   ```

   Also collect the linked issue and changed-file list:

   ```bash
   gh pr view <target> --json closingIssuesReferences
   gh pr diff <target> --name-only
   ```

3. Collect the diff. Prefer the PR diff:

   ```bash
   gh pr diff <target>
   ```

   For a local branch, use `git fetch origin` first, then:

   ```bash
   git diff origin/<base>...HEAD
   ```

   If the PR branch is not checked out and you need to switch branches, ask the
   user before changing their working tree.

4. Identify the tests that cover the changed files and the commands the project
   uses to verify them. Do not run the full suite unless the user asked for it.

If the diff is larger than roughly 2,000 changed lines, split it by top-level
directory or by concern. Review each part with a separate reviewer brief and
merge the reports.

## 2. Delegate to the reviewer

Launch the `code-reviewer` subagent in a fresh context. Give it a brief that
contains:

- The PR number or URL, base, and head.
- The PR description, linked issue, and acceptance criteria.
- The full diff, copied verbatim. Do not summarize or paraphrase it.
- The changed-file list.
- The project verification commands and the tests that cover the change.
- The invariants and risk areas to check.

Tell it explicitly that it is read-only and must not run commands, edit files,
or delegate. If you cannot provide the full diff, stop and fix that before
delegating.

## 3. Integrate the result

Return the reviewer's report unchanged. Do not fix the code in the same step
unless the user asks. If the reviewer reports a blocker, surface it before doing
anything else.

## Output

- **Verdict**: ready | ready with comments | not ready.
- **Findings**: the reviewer's findings, in severity order.
- **Coverage gaps**: missing tests or scenarios.
- **Open questions**: anything the diff could not answer.
- **Next step**: the smallest action needed before merge, or "none".
