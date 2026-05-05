# Spike 4 — Briefing-Pack Token Economics

## What This Spike Is Answering

**Question:** What does it actually cost (in Claude tokens) to make a small Chisel parameter modification when given a properly-scoped briefing pack?

**Why it matters:** The whole project's cost model rests on the briefing-pack pattern bringing per-task Claude token usage down to the tens-of-thousands range. If a typical parameter change costs 300K tokens instead of ~25K, the budget assumptions for Phase 8 (the flagship study) and ongoing operations are wrong, and we need to know that BEFORE Phase 1.

**This is a measurement spike, not an engineering spike.** The output is numbers and observations, not production code.

## What "Done" Looks Like

By the end of this spike:
- A small piece of Chisel code (drawn from a real Chipyard module — probably a branch predictor parameter or similar) has been modified by a Claude Code session given a tightly-scoped briefing pack.
- Token usage (input + output) is recorded.
- A second variant: same modification, but with a deliberately-larger context (the whole module directory). Token usage compared.
- A `FINDINGS.md` documents the measurements, the briefing-pack heuristics that worked, and the implications for the production briefing-pack builder (Phase 3).

## Prerequisites

- A small Chisel source tree available to draw from. Could be a snapshot of part of Rocket Chip or BOOM, or a synthetic minimal example. The architect will provide.

## Scaffolding: Sub-Tasks

After each sub-task, produce a CHECKPOINT REPORT and STOP.

### Sub-Task 4.1 — Pick the modification target

Read CLAUDE.md and ADR-004. Look at the provided Chisel source. Pick a small, real-feeling parameter modification — something like "increase BTB size from N to 2N entries" or "add a new optional parameter to module X." Document it as a `TASK.md` in the spike directory.

**CHECKPOINT REPORT:** what task you picked, why, and what files you think are minimally relevant to it.

### Sub-Task 4.2 — Build briefing pack A (minimal)

Build a "minimal briefing pack" directory: only the file(s) directly relevant to the modification, the immediate imports, and a `goal.md` describing the task. Aim for under 5K tokens of context.

Document the contents in your checkpoint report.

**CHECKPOINT REPORT:** files included, total estimated token size, your reasoning for what to include and exclude.

### Sub-Task 4.3 — Run Claude Code on briefing pack A

Spawn a fresh Claude Code session with only briefing pack A visible. Give it the goal. Let it run.

Record:
- Wall-clock time.
- Input tokens consumed.
- Output tokens consumed.
- Did it succeed (does the modification compile and do what was asked)?

**CHECKPOINT REPORT:** all the numbers, plus a qualitative assessment of the agent's process.

### Sub-Task 4.4 — Build briefing pack B (broad)

Build a "broad briefing pack" containing the entire surrounding directory tree (say, the whole module). Aim for 50–100K tokens of context — what an unscoped agent might see by default.

**CHECKPOINT REPORT:** files included, total estimated size.

### Sub-Task 4.5 — Run Claude Code on briefing pack B

Same goal, fresh session, broader context.

Record the same metrics.

**CHECKPOINT REPORT:** numbers + comparison to A.

### Sub-Task 4.6 — Findings

Write `FINDINGS.md` covering:

1. **Token usage A vs. B.** Concrete numbers.
2. **Quality A vs. B.** Did one produce better output?
3. **Time A vs. B.** Wall-clock difference.
4. **What heuristics worked for selecting briefing pack A's contents?** Be specific.
5. **What the production briefing-pack builder (Phase 3) needs to do.** Concrete recommendations.
6. **Are the project's budget assumptions valid?** Compare measurements to the document targets (~25K tokens for a typical Chisel parameter change). If wildly off, flag it.

**Final CHECKPOINT REPORT:** top 3 numbers, top 3 takeaways, recommendation about whether budget assumptions need revision.

## Constraints

- **Same Claude Code model in both runs.** Don't compare apples to oranges.
- **Fresh sessions for both runs.** No carry-over context.
- **Don't optimize the prompt.** We're measuring the briefing-pack effect, not prompt engineering. Use a similar simple goal statement for both.
- **If both runs cost wildly less or more than expected, do a third run** to check for variance before drawing conclusions.
