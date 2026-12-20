---
version: 1.0.0
created: 2026-12-20
updated: 2026-12-20
---

# Local resource safety

- Never run multiple local test suites, builds, dependency installations, or other memory-intensive processes concurrently. This protects the local machine from memory pressure.
- Run only one heavy command at a time, with one worker. For Vitest always pass `--maxWorkers=1 --no-file-parallelism`. Use equivalent explicit limits for other runners. Never rely on automatic CPU-based concurrency.
- Do not overlap test runners across workspaces, run a build alongside tests, or start another package installation while one is pending. Wait for the preceding process to exit and verify completion before starting another.
- Prefer focused validation. Run broader required suites sequentially or through the repository's existing remote CI. Latency targets never authorize risking local memory or server availability.
- Avoid watch mode and background heavy jobs. Track every process started. Cancellation must account for its child workers, and failed or cancelled runs must not be reported as passing.
- If resource pressure, swapping, stalled commands, or setup timeouts occur, stop launching work immediately. Identify only processes belonging to the current task before cleanup. Never use a broad kill command or affect another task/service. Respect any approval rejection and request approval if cleanup is blocked.
- These limits also apply to any explicitly authorized subagents. Delegation does not increase the local resource budget. Never relax them without the user's explicit authorization.
- The coordinator alone schedules heavy local work. Run it directly or explicitly grant one worker exclusive permission for one command. Wait for confirmation that the command and its children have exited before releasing the slot, even after cancellation.
