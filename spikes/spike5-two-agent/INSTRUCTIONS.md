# Spike 5 — Two-Agent Isolation

## What This Spike Is Answering

**Question:** Does the two-agent isolation pattern (designer + verifier in separate working directories, communicating only through `spec.md` and `verification_report.md`) work in practice? Can each agent only see what it should see? Does the loop converge on a curated tiny example?

**Why it matters:** This pattern is the core of Phase 6's design/verify loop. If isolation is leaky or the pattern is operationally fragile, we need to know now.

## What "Done" Looks Like

- A small, curated design problem (e.g., "add a parameter to a synthetic Chisel module and write a cocotb test that exercises it") has been worked through the two-agent loop.
- Designer agent and verifier agent ran in separate working directories.
- Filesystem boundaries are enforced — designer can't read verifier's tests, verifier can't write the design.
- The loop converged (or didn't, with documented reason) within a bounded iteration count.
- `FINDINGS.md` covers the experience.

## Scaffolding: Sub-Tasks

After each, produce a CHECKPOINT REPORT and STOP.

### Sub-Task 5.1 — Read and orient
Read CLAUDE.md (especially the "Two-agent loop" glossary), and the design/verify discussion in the development plan. Pick a curated tiny problem (suggested: a synthetic 30-line Chisel module with one parameter to add).

### Sub-Task 5.2 — Construct the two working directories
Create `designer-workspace/` and `verifier-workspace/` with the appropriate file visibility:
- Both have read-only `spec.md`.
- Designer has writable RTL.
- Verifier has writable tests directory and read-only RTL.
- They share `verification_report.md` (verifier writes, designer reads).

### Sub-Task 5.3 — Run iteration 1
Spawn the designer agent. Have it produce an initial design from `spec.md`.
Spawn the verifier agent. Have it produce tests and run them against the design.
Verifier writes `verification_report.md`.

### Sub-Task 5.4 — Run iterations 2..N
Loop: designer reads `verification_report.md`, modifies the design. Verifier re-runs. Continue until convergence or max iterations (5).

### Sub-Task 5.5 — Test the boundaries
After convergence: verify by inspection that the designer's working directory never contained the verifier's tests, and the verifier's working directory never had write access to the design. Document any violations.

### Sub-Task 5.6 — Findings
Write `FINDINGS.md`:
1. Did the loop converge? On which iteration?
2. Did boundaries hold?
3. What was the agent token cost across all iterations?
4. What patterns did the designer and verifier fall into?
5. What would the production design/verify-loop infrastructure need to do?
6. Any concerning failure modes (oscillation, agent confusion, etc.)?

## Constraints
- Tiny problem only. We're testing the pattern, not solving real verification.
- Use Claude Code for both roles (or one Claude + one Tier-1 model — note which).
- Iterations bounded at 5. If not converged, that's a valid finding.
- Document boundary violations as serious findings.
