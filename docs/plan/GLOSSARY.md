# ArchPipe Glossary

Project-specific vocabulary. Use these terms consistently.

**ADR** — Architectural Decision Record. A document recording a decision, its context, and its rationale. Lives in `docs/adrs/`. Immutable once accepted.

**Add-on** — An optional tool package the architect installs via `archpipe install <name>`. Add-ons exist for tools that are heavy, specialized, or used by < half of users. See ADR-001.

**Agent scope** — The narrowed PATH, env vars, and visible filesystem that an agent sees during a task. Constructed per-invocation from the tool's `manifest.yaml` `agent_scope` block. See ADR-001.

**Briefing pack** — A minimal directory of files assembled by the orchestrator for an agent session. Contains only what the agent needs for its task: relevant source files, recent results, relevant docs, the goal statement. The mechanism that makes per-invocation token economy work. See ADR-004.

**Core image** — The single Docker image ArchPipe ships for the happy path. Contains the most-used tools. See ADR-001.

**Determinism class** — A wrapper-declared classification: `deterministic`, `stochastic-bounded`, or `wall-clock-dependent`. Determines what reproducibility means for that stage. See ADR-006.

**Handoff** — The directory a stage produces, containing manifest, inputs, outputs, results.csv, summary.md, and artifacts. Downstream stages consume handoffs. See ADR-003.

**Manifest** — The `manifest.json` at the root of a handoff directory. Records run metadata, tool versions, hashes, seeds, and reproducibility info. See ADR-003 and ADR-006.

**Pipeline stage** — A discrete step in the architecture workflow: profiling, simulation, RTL modification, verification, synthesis, FPGA emulation, etc. Each stage has its own results schema.

**Run** — A single execution of a pipeline stage, identified by a UUID. Produces a handoff directory under `runs/<run-id>/`.

**Session** — A single agent invocation, on its own git branch (`session/<id>`). Produces a session report. See "Session report" below.

**Session report** — The structured summary of an agent session, published as a GitHub issue (default) and mirrored to `sessions/<session-id>.md` in the project workspace. Contains goal, what-changed narrative, runs produced, agent reasoning, open questions, reproducibility footer. See `schemas/handoff/session-report.schema.json`.

**SKILL.md** — The agent-facing documentation file in every tool package (`tools/<tool>/SKILL.md`). Curated for agent consumption: how to use the tool, common gotchas, output format, canonical invocation. Target length: 500–800 words.

**Spike** — A throwaway prototype that retires a specific technical risk. Phase 0 has five spikes. Spike code is not merged to main.

**Stage** — See "Pipeline stage."

**Tier (agent)** — One of three agent capability levels: Tier 0 (deterministic Python), Tier 1 (Ollama, local), Tier 2 (Claude Code). See ADR-004.

**Tool package** — A self-contained directory at `/opt/archpipe/tools/<tool-name>/` containing everything ArchPipe needs to drive that tool: SKILL.md, manifest.yaml, schemas, bin, share, examples, wrapper, tests, docs. See ADR-001 and ADR-003.

**Two-agent loop** — The design ↔ verification iteration pattern. Designer and verifier agents in isolated working directories, communicating only via spec.md and verification_report.md. See Phase 6.

**Wrapper** — The Python integration code that drives a specific tool. Lives in `tools/<tool>/wrapper/`. Subclasses `archpipe.tool.ToolWrapper`. See ADR-003.

**Wrapper SDK** — The base classes and helpers in `archpipe/tool/` that wrappers use. Built in Phase 2.
