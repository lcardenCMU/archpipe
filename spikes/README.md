# Spikes

Phase 0 spike prototypes. Each spike retires a specific technical risk before Phase 1 starts.

## How To Run A Spike

1. The architect `cd`s to the spike directory.
2. Runs `claude` (Claude Code CLI) in that directory.
3. Claude Code reads the spike's `INSTRUCTIONS.md` and works through the sub-tasks.
4. After each sub-task, Claude Code produces a CHECKPOINT REPORT and stops.
5. The architect reviews the report (and may share it with the planning Claude for input).
6. The architect tells Claude Code to PROCEED, MODIFY, or STOP.

## Spikes In Order

1. **spike1-handoff** — Two-container handoff via shared volume. Validates the substrate.
2. **spike3-gem5-wrapper** — End-to-end gem5 invocation in handoff schema. Validates the wrapper template against the most idiosyncratic tool we'll wrap.
3. **spike4-briefing-budget** — Token economics measurement for a Chisel parameter modification. Validates the cost model.
4. **spike2-claude-in-container** — Claude Code in container with `--dangerously-skip-permissions`. Validates the security model.
5. **spike5-two-agent** — Designer + verifier in isolated working directories. Validates the design/verify pattern.

Order rationale: Spikes 1 and 3 validate the substrate before committing to anything else. Spike 4 measures the cost model — if it's wrong, the whole project's budget assumptions need rethinking. Spikes 2 and 5 can run in parallel after the first three.

## Spike Discipline

- **Spikes are throwaway.** Code in `spikes/` is not merged to main. Its value is in what it teaches us and the measurements it produces.
- **Salvaging spike code is a mistake.** The architectural shortcuts spikes take are exactly the things that bite you in production. Re-implement properly in Phase 1+.
- **Each spike has a clear question it answers.** If a spike is meandering, stop and re-scope.
- **Document what you learned.** Each spike directory ends up with a `FINDINGS.md` summarizing what was tried, what worked, what didn't, and what the implications are for Phase 1+.
