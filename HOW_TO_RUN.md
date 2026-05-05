# How To Run The Spikes (Architect's Guide)

This is the operational guide for running Phase 0 spikes. The pattern: scaffolded execution with checkpoint reports between sub-tasks.

## The Loop

1. `cd spikes/<spike-name>`
2. `claude` — launches Claude Code in that directory.
3. Tell Claude Code: "Read `INSTRUCTIONS.md` and start sub-task 1."
4. Claude Code does sub-task 1, prints a `=== CHECKPOINT REPORT ===`, and stops.
5. You read the report. If you want a second opinion, paste the report into a separate Claude conversation (the "planning Claude").
6. Tell Claude Code one of: "PROCEED to sub-task 2", "MODIFY: <change>", or "STOP: <reason>".
7. Repeat until the spike is done.

## Why This Pattern

The checkpoint protocol gives you visibility into what's happening at each step. It catches drift early, makes it easy to course-correct, and produces a record of what the agent did and why. The planning Claude in a separate conversation can review reports and flag concerns without itself touching the code.

## Reading Checkpoint Reports

A good report has:
- Concrete bullets in "What I did" (not vague "made progress").
- File paths in "Files created/modified."
- Honest "Things I'm uncertain about" — if it's empty, ask why.
- A specific "Recommended next action" with a clear PROCEED/WAIT/STOP.

A bad report (push back on these):
- "I implemented the feature." (Too vague.)
- "Everything went smoothly." (Suspicious.)
- "Let me continue and I'll handle it." (Did not stop. Re-emphasize the protocol.)

## When To Pause Longer

- **Significant architectural decision in the report.** Talk to the planning Claude before saying PROCEED.
- **Multiple uncertainties in one report.** Resolve them before continuing.
- **Anything mentions "I noticed the ADR says X but I think Y is better."** Stop, discuss with planning Claude. Do not let agents amend ADRs.
- **Token usage estimate is wildly higher than expected.** Investigate before continuing.

## When To Stop A Spike

Stop a spike (don't push through) if:
- The spike has answered its question, even if not all sub-tasks are done. Spike 1's purpose is "is the substrate workable?" — if you have the answer at sub-task 4, sub-tasks 5-6 are optional.
- The agent is going in circles.
- You've found something important that requires re-doing prior work.

## Spike Order

Recommended:
1. **Spike 1** (handoff) — start here. Validates the substrate.
2. **Spike 3** (gem5 wrapper) — validates the wrapper architecture.
3. **Spike 4** (briefing budget) — validates the cost model.
4. **Spikes 2 and 5** (Claude-in-container, two-agent) — can run in parallel.

After all spikes: review FINDINGS.md from each, decide ADR amendments if any, then start Phase 1 (container build).

## Quick Reference

```bash
# After extracting the tarball:
cd archpipe-starter
bash scripts/init-repo.sh <your-github-username-or-org>
bash scripts/fetch-license.sh

# Start the first spike:
cd spikes/spike1-handoff
claude
# Then tell Claude: "Read INSTRUCTIONS.md and start sub-task 1.1"
```
