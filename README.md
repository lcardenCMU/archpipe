# ArchPipe

An AI-assisted hardware architecture development pipeline.

ArchPipe is a containerized environment that integrates open-source hardware-architecture tools (gem5, Chipyard, OpenROAD, Yosys, FireSim, and more) into a unified pipeline. Architects use it to profile workloads, run simulations, modify RTL, verify designs, run synthesis, emulate on FPGA, and produce reports — with AI agents handling integration glue, parameter sweeps, log analysis, and reporting.

The architect stays in control. AI agents are force multipliers for mechanical work.

## Project Status

**Phase 0 — Architectural decisions and spike prototypes.**

ArchPipe is in active design. Production code does not yet exist. The repository currently contains:

- Architectural decision records (`docs/adrs/`)
- The phased development plan (`docs/plan/`)
- Schema specifications (`schemas/`)
- The per-tool package template (`tools/_template/`)
- Spike prototype instructions (`spikes/`)

## Development Approach

This project is being built collaboratively by an architect and Claude Code (an AI coding agent). Most code is written by Claude Code under architect direction, using a scaffolded checkpoint protocol — see `CLAUDE.md` for details.

## Getting Started (For The Architect)

```bash
# 1. Read the architectural plan
less docs/plan/PHASE_PLAN.md
ls docs/adrs/

# 2. Start with Spike 1
cd spikes/spike1-handoff
claude    # in the spike directory; Claude Code will read INSTRUCTIONS.md

# 3. After each checkpoint report, review and tell Claude Code to proceed.
```

## Repository Layout

```
docs/
  adrs/                  Architectural decision records
  plan/                  Phase plan, glossary, design notes
schemas/
  handoff/               JSON schemas for the handoff format
  results-stages/        Per-stage results.csv schemas
tools/
  _template/             Template for per-tool packages
  <tool-name>/           Per-tool packages (added as integrated)
archpipe/                Main orchestration code (built in Phase 2+)
spikes/                  Phase 0 spike prototypes
scripts/                 Maintenance and setup scripts
```

## License

Apache 2.0 (see ADR-008).
