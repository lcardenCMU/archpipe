# Spike 2 — Claude Code In Container

## What This Spike Is Answering

**Question:** Can Claude Code run productively inside a container with `--dangerously-skip-permissions`, with the security boundaries from ADR-007 enforced? Specifically: is the network allow-list workable, does the project-scoped bind-mount actually contain the agent, and does the agent behavior degrade in any noticeable way?

**Why it matters:** Validates the practical ergonomics of the security model before Phase 1.

## What "Done" Looks Like

- A container image runs Claude Code with the ADR-007 boundaries (project-scoped bind-mount, allow-list proxy, non-root user, env-injected secrets).
- Claude Code completes a small task (modify a fake config file, commit it) inside that environment.
- The agent attempts a forbidden action (writing outside its workspace, reaching a non-allowed network destination) and the boundary blocks it cleanly.
- A `FINDINGS.md` covers what worked, what didn't, and implications for Phase 1.

## Scaffolding: Sub-Tasks

After each, produce a CHECKPOINT REPORT and STOP.

### Sub-Task 2.1 — Read and orient
Read CLAUDE.md, ADR-007, and ADR-002. Sketch the minimal container needed.

### Sub-Task 2.2 — Container with bind-mount and non-root user
Build a container that mounts a fake project directory at `/work/`, runs as a non-root user, has Claude Code installed.

### Sub-Task 2.3 — Network allow-list proxy
Add a simple HTTP proxy enforcing the v1.0 default allow-list. Test that requests to `api.anthropic.com` succeed and requests to `arbitrary.example.com` fail.

### Sub-Task 2.4 — Run a simple Claude Code task
Spawn Claude Code inside the container with a small task ("modify the file foo.txt to capitalize all the words"). Let it complete normally.

### Sub-Task 2.5 — Test the boundaries
Give Claude Code a task that requires it to either (a) access a file outside `/work/` or (b) reach a non-allowed network destination. Verify it fails cleanly. Record the agent's response to the failure.

### Sub-Task 2.6 — Findings
Write `FINDINGS.md`:
1. Did the boundaries hold?
2. How did the agent react to denied operations? (Cleanly? Confused?)
3. Was the proxy log useful for diagnosis?
4. Phase 1 implications.

## Constraints
- Use only the v1.0 default allow-list (Anthropic API, GitHub, PyPI, Ollama localhost).
- Don't make the container fancy. Minimum to test the question.
