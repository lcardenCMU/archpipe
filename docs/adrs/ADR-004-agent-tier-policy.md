# ADR-004: Agent Tier Policy

**Status:** Accepted
**Date:** 2026-05-05

## Context

ArchPipe uses AI agents at multiple points in the pipeline. Some tasks are mechanical and deterministic; some are routine but benefit from natural-language judgment; some require strong reasoning over complex code. Routing every task to the most capable (and most expensive) agent would burn tokens and rate-limit budgets quickly. The tier policy makes routing explicit.

## Decision

ArchPipe uses three agent tiers, with a fallback-and-escalate pattern:

### Tier 0 — Deterministic Python

No LLM. Pure code.

**Use for:** schema validation, content hashing, file-format conversion (CSV ↔ Parquet, JSON ↔ YAML), DAG construction, manifest generation, statistics aggregation, regex parsing of structured logs.

**Examples:** computing SHA256 of a binary, validating a manifest against its schema, merging configs by precedence, generating run IDs.

### Tier 1 — Local LLM (Ollama)

Local model serving. Effectively free per call (compute-bounded only). Primary models: Qwen2.5-Coder-32B (default), DeepSeek-Coder-V2 (cross-validation), Llama 3.3 70B (narrative tasks if VRAM allows).

**Use for:** log parsing into structured form, drafting `summary.md`, generating narrative diffs from git, writing simple plot code, briefing-pack assembly, prompt templating, format normalization that's too irregular for regex.

**Examples:** parsing gem5 stats into `results.csv`, drafting a 200-word run summary, converting OpenROAD reports into structured JSON, generating a CSS-styled report from data.

### Tier 2 — Claude Code

Anthropic API. Real cost per call. Rate-limited.

**Use for:** RTL design and modification, verification spec authoring, debugging non-obvious failures, architectural decisions, cross-cutting refactors, documentation drafting from code, anything requiring strong reasoning over complex code.

**Examples:** modifying a Chisel core to add a new ALU op, writing a cocotb testbench from a spec, diagnosing why a synthesis run produced unexpected timing, deciding how to restructure a wrapper.

### Routing Policy

When a task could plausibly be served by multiple tiers, **start with the cheapest viable tier and escalate if it fails**.

```yaml
# Example policy block (used by the orchestrator)
policy:
  task_type: log_parsing
  primary:
    tier: 1
    max_iterations: 3
    max_tokens: 50000      # generous; local is cheap
  fallback:
    tier: 2
    max_iterations: 2
    max_tokens: 20000      # tight; Claude is expensive
  on_total_failure: surface_to_architect
```

The exact budgets above are illustrative. Real defaults are per-task-type and live in the agent layer's config.

### Tier-Aware Budgets

Token budgets are not absolute — they're tier-aware. A "generous" budget on Tier 1 can be 5–10× larger than a "generous" budget on Tier 2, because the underlying cost is so different. Operations involving Claude Code default to tighter budgets and earlier escalation.

## Rationale

The pipeline will run many tasks per architect-day. If every task burned Claude tokens, costs would spiral. Pushing mechanical work to Tier 0 (free) and routine work to Tier 1 (compute-bounded) preserves the Tier 2 budget for tasks that genuinely need Claude's reasoning.

The fallback-and-escalate pattern is more honest than fixed-tier assignment. Some log-parsing tasks are simple regex; others need a model that understands context. Letting Tier 1 try first and Tier 2 catch escapes captures both cases without manual classification.

## Consequences

**Positive:**
- Token economy is structurally enforced, not ad-hoc.
- Adding a new agent task type means filling in a policy block, not writing routing logic.
- Local models being free means we can run them aggressively without budget anxiety.
- Architects can audit token usage per tier, per stage, per project.

**Negative:**
- Operating Ollama reliably requires GPU resources. Mitigation: documented non-GPU fallback path using smaller models, with a perf hit.
- The fallback-and-escalate path adds latency on Tier 1 failures. Mitigation: Tier 1 budgets sized so a single failure-and-retry is fast.
- Two-tier prompt maintenance: prompts may need slightly different shapes for Tier 1 vs. Tier 2 models. Mitigation: prompt template library factors common structure.

## Alternatives Considered

- **Single-tier (Claude Code for everything).** Maximum quality, prohibitive cost.
- **Single-tier (Ollama only).** Cheap but insufficient for complex RTL or debug work.
- **Manual per-task tier selection.** Architect-friction. Tier should be policy, not per-call decision.
- **Routing by model auto-selection (let the agent choose).** Layer of indirection without clear benefit; prefer explicit policy.

## Open Questions Deferred

- Whether to support OpenAI / Codex as an alternative Tier 2 provider. Working answer: design Tier 2 interface to be provider-agnostic, default Claude, document the alternative. Implement in Phase 3.
- Specific Ollama model fine-tuning for tool-specific tasks (e.g., a model fine-tuned on gem5 logs). Defer to v1.1+.
- Caching of Tier 1/2 responses for identical inputs. Defer to v1.1.
