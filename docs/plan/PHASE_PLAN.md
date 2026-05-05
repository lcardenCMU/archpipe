# ArchPipe Phase Plan

The full phased plan with details for each phase is in the project ideation documents (`development_plan_v2.pdf`). This doc is a summary and a reference for in-progress work.

## Phases

### Phase 0 — Architecture & Design Lock (current phase)

Produce ADRs for every cross-cutting decision. Build five spike prototypes to retire technical risks. Output: this repository's `docs/`, `schemas/`, `tools/_template/`, and the spike implementations.

### Phase 1 — Container & Environment Foundation

Build the base image + tool tier images. Stand up CI. Establish the local development workflow.

### Phase 2 — Handoff & Orchestration Layer

Implement `archpipe/handoff/`, `archpipe/tool/`, `archpipe/orchestrator/` (Python package). Implement the gem5 reference wrapper.

### Phase 3 — Agent Layer

Implement `archpipe/agents/` — Ollama integration, Claude Code session orchestration, briefing-pack generator, two-agent isolation harness, prompt template library, debug-agent capability.

### Phase 4 — MVP Vertical Slice

End-to-end run through profile → simulate → modify RTL → verify → synthesize → report. The "does it actually work" milestone.

### Phase 5 — Tier 1 Stage Coverage

Wrap every Tier 1 tool. Cross-stage integration tests.

### Phase 6 — Design ↔ Verification Loop

Productionize the two-agent design/verify loop with coverage feedback and formal property templates.

### Phase 7 — User Interface, Reporting, Documentation

CLI, Quarto report templates, plot library, documentation site, optional web dashboard.

### Phase 8 — Tier 2 Integration & Flagship Research Project

Wrap remaining Tier 2 tools. Run flagship LLM-inference microarchitecture study. Beta-test with three external users.

### Phase 9 — v1.0 Public Release

Polish, release tags, paper submission, public CI, announcement.

## Dependencies

The critical path is: 0 → 1 → 2 → 3 → 4 → 5 → {6, 7} → 8 → 9. Phases 6 and 7 represent the only meaningful parallelism opportunity.

## Beyond v1.0

- v1.1: Tier 3 tools, methodology flagship, dashboard if not in v1.0, distributed execution.
- v1.2–v1.3: Tier 4 tools, analog/mixed-signal, security workflows, course-in-a-box.
- v2.0: Tier 5 reach goals (sustainability, thermal, novel hardware backends, frontier paradigms).
