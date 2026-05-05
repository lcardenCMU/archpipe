# ADR-001: Container Strategy

**Status:** Accepted
**Date:** 2026-05-05

## Context

ArchPipe integrates many open-source tools, several of which are difficult to install correctly (Chipyard, OpenROAD, FireSim). Architects need a reliable, reproducible environment, and AI agents need a sandboxed environment they can operate in safely. The container strategy determines installation complexity, image size, agent token economy, and security posture.

## Decision

ArchPipe uses **Docker** (with documented Podman compatibility) as the container runtime. The image architecture is **single core image with optional add-ons**, internally compartmentalized into per-tool sealed packages.

### Specifically

- **Runtime:** Docker is the default. Podman is documented as a drop-in alternative for users who prefer rootless operation.
- **Core image:** A single image containing the most-used tools. Pulls in one `docker pull`. Target size: 25–30 GB. Initial core contents: gem5, Chipyard, Verilator, cocotb, Yosys + ABC, SymbiYosys, OpenROAD, OpenLane2, Sky130 PDK, Spike, RISC-V GNU toolchain, LLVM, Ollama with primary model, Claude Code CLI, MLPerf workloads, perf/PAPI.
- **Add-on packages:** Heavier or specialized tools install via `archpipe install <addon>`, which fetches a versioned tarball (or pulls a small companion image) and installs it into `/opt/archpipe/tools/`. Initial add-ons: FireSim, GF180MCU PDK, larger Ollama models (70B and secondary models), riscv-dv, some Tier 2 simulation tools.
- **Per-tool packages:** Inside the image, each tool lives at `/opt/archpipe/tools/<tool-name>/` as a sealed unit — its own bin, share, examples, wrapper, SKILL.md, manifest.yaml, schemas, tests. Whether a tool was in the core image or installed via add-on is invisible to consumers.
- **Agent scope:** Agent invocations are scoped per-tool. PATH, env vars, and visible filesystem are narrowed to only the relevant tool's package and the project workspace. Agents do not see the whole image's contents during a session.

## Rationale

The single-image approach optimizes for adoption: academics will tolerate one big download but not multi-image orchestration. The add-on mechanism allows users to skip tools they don't need (most users won't have FPGAs, so FireSim shouldn't be forced on them).

The per-tool sealed-package layout serves two goals: it limits what an agent has to read (token economy), and it keeps tools cleanly separable so we can refactor what's in core vs. add-on later without touching tool code.

Compartmentalization at the package level rather than the image level gives the agent a clean view of "I am working on tool X" without the orchestrator needing to manage multiple containers per session.

## Consequences

**Positive:**
- Single `docker pull` for the happy path.
- Add-ons keep the base image manageable.
- Per-tool packages are self-contained; integrating a new tool is a fill-in-the-template exercise.
- Agent token economy: per-invocation scope keeps the agent's context minimal.
- The line between core and add-on is reversible — we can promote/demote tools without a major version bump.

**Negative:**
- The base image will still be large (~25-30 GB). First-time users wait for a substantial download.
- The agent-scope mechanism (constructing PATH, env, etc. per invocation) is custom infrastructure we have to build and maintain.
- Add-on installation must be robust; users will hit it on day one.

## Alternatives Considered

- **Single monolithic image (60+ GB).** Simplest install but excessive size, slow CI rebuilds, no way for users to skip what they don't need.
- **Per-tool images mounted into orchestrator (the "tier images" approach in earlier drafts).** More flexible but the "image-mounting orchestrator" pattern is unusual and would confuse contributors. Operationally complex.
- **docker-compose multi-container with services.** Wrong for this workload — these are batch tools, not services. Service overhead dominates for short-lived invocations.
- **No container at all (conda environment).** Lower friction, but loses the security boundary that allows running with elevated agent permissions safely.
- **Podman as primary, Docker as alternative.** Podman has better security defaults (rootless), but Docker has wider install base and more mature CI integrations. Adoption matters more than perfect defaults for v1.0.

## Open Questions Deferred

- Exact line between core and add-on for v1.0 release. Will be finalized during Phase 5 based on real install-size measurements and user feedback.
- Whether to ship a "minimal" image variant (just gem5 + Verilator + Yosys) for users who only want simulation/RTL work. Defer to v1.1.
