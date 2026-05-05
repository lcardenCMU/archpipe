# ADR-003: Handoff Schema

**Status:** Accepted
**Date:** 2026-05-05

## Context

ArchPipe stages communicate via files on disk, not in-memory. This is core to the design: it lets agents operate on minimal context, makes runs reproducible, and makes provenance auditable. The handoff schema is the contract between stages and the discipline that makes file-based handoff actually work.

## Decision

Every pipeline stage produces a directory matching a fixed schema. Downstream stages consume `summary.md` and `results.csv` only — never `outputs/` unless debugging. The schema is versioned and validated on read and write.

### Per-Run Handoff Directory

```
runs/<run-id>/
  manifest.json         # required: metadata, hashes, versions, schema version
  inputs/               # required: input files (or pointers), hash-pinned
  outputs/              # required: raw tool output (logs, dumps)
  results.csv           # required: canonical numerical results per stage schema
  summary.md            # required: ≤300 word agent-generated narrative
  artifacts/            # optional: structured artifacts (waveforms, GDS pointers)
  schema-version.txt    # required: emergency back-compat marker (e.g., "1")
```

### Manifest Contents

`manifest.json` includes at minimum:

- `schema_version` — semantic version of the handoff schema.
- `run_id` — globally unique run identifier (UUID).
- `tool_name` — which tool produced this run.
- `tool_version` — tool's reported version.
- `tool_binary_hash` — SHA256 of the tool binary.
- `pipeline_git_sha` — ArchPipe's git SHA at run time.
- `project_git_sha` — the user's project git SHA at run time.
- `input_hashes` — map of input file path to SHA256.
- `random_seeds` — all seeds set during the run.
- `pdk_version` — for synthesis stages, the PDK identifier and version.
- `container_image_digest` — the ArchPipe container image's digest.
- `started_at`, `completed_at` — timestamps.
- `status` — `success`, `failed`, `cancelled`, `partial`.
- `parent_runs` — list of run IDs whose outputs this run consumed.

### Per-Stage Results Schemas

Each stage type has its own `results.csv` schema. Examples:

- **simulation:** IPC, MPKI, branch-mispredict-rate, cache-stats per level, cycles, instructions retired, plus tool-specific extras.
- **synthesis:** area, timing slack, power, gate count, congestion metrics.
- **verification:** pass/fail per test, coverage line/branch/functional, runtime.
- **profiling:** counter values, stall breakdown, cache misses per level.

Schemas live in `schemas/results-stages/` as JSON Schema files. Adding a new stage requires adding its schema. Wrappers must produce schema-conforming results.

### Composition Rules

- **Inputs to a stage** are hashes referenced in the manifest. The actual files in `inputs/` may be pointers (for large files) or copies (for small ones) — the manifest tracks both.
- **Downstream consumption** reads `results.csv` and `summary.md`. Reading `outputs/` is reserved for debugging.
- **Cross-run lineage** is established via `parent_runs` in the manifest. The orchestrator can reconstruct the DAG from manifests alone.

### Validation Discipline

- Every manifest is validated against `manifest.schema.json` before being written.
- Every `results.csv` is validated against the stage-specific schema before being written.
- Readers refuse to consume manifests with unknown major schema versions.
- Schema validation failures are logged with full diagnostic info; partial outputs are still written with `status: failed`.

## Rationale

The file-based handoff pattern is what makes the agent token economy work. If agents had to read each other's full memory state, briefing packs would explode. By limiting downstream context to `summary.md` (300 words) + `results.csv` (structured numbers), we keep per-stage agent context tight and reproducible.

Versioning and validation catch breakage early. A schema change that would silently corrupt downstream stages instead fails loudly at write time.

The manifest's reproducibility footer (git SHAs, hashes, image digests, seeds) is non-negotiable. Any result not reproducible from its manifest is a bug.

## Consequences

**Positive:**
- Stages are decoupled. A simulation wrapper change doesn't break a synthesis wrapper.
- Reproducibility is mechanically enforceable.
- Provenance is queryable: given a result, you can trace every input back to its source.
- Token economy: downstream agents see ~hundreds of bytes per upstream stage, not megabytes.

**Negative:**
- Every wrapper must implement validation. Mitigation: the wrapper SDK provides this for free; wrappers just declare their schemas.
- Schema evolution requires care. Mitigation: semantic versioning + migration scripts.
- Some legitimately useful information may not fit the schema and ends up in `outputs/` (debug-only). Acceptable tradeoff.

## Alternatives Considered

- **In-memory handoff via Python objects.** Higher fidelity but loses reproducibility, breaks the agent isolation model, ties stages together. Rejected.
- **Database-backed handoff.** Centralizes state, but introduces a server dependency and complicates portability. Rejected for v1.0; reconsider for distributed execution in v1.1+.
- **Free-form per-stage outputs.** Maximum flexibility, no contract. Would not scale beyond a handful of tools. Rejected.

## Open Questions Deferred

- Storage format for very large artifacts (FireSim bitstreams, full disk images). Working assumption: external pointer references for >100 MB artifacts; resolve in Phase 5 when FireSim is wrapped.
- Whether to support cross-project artifact references. Defer.
