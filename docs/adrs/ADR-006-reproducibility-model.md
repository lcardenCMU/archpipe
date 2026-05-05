# ADR-006: Reproducibility Model

**Status:** Accepted
**Date:** 2026-05-05

## Context

Architecture research has a replication crisis. A pipeline that automates many experiments per day amplifies methodological errors at the same rate. Reproducibility is not a "nice-to-have" feature — it is a precondition for the pipeline being useful at all. The reproducibility model defines exactly what reproducible means and how it is enforced.

## Decision

ArchPipe enforces reproducibility as a **runtime invariant**, not a documentation aspiration. Every result is reproducible from its manifest, and that property is mechanically tested in CI.

### What "Reproducible" Means

A result is reproducible if, given its manifest, an identical execution environment can be reconstructed and the run can be repeated to produce:

- **For deterministic stages:** bit-identical `results.csv`. Tools whose internal behavior is deterministic given fixed seeds, fixed inputs, and fixed binary versions must produce identical numerical results.
- **For stochastic stages:** statistically equivalent results within documented variance bounds. Tools with intentional randomness (constrained-random verification, stochastic optimization) document their bounds; reproducibility means staying inside them.

### What The Manifest Records

Every manifest includes the fields required to reconstruct the run:

- `pipeline_git_sha` — ArchPipe's git SHA at run time.
- `project_git_sha` — the user's project git SHA at run time.
- `tool_version` and `tool_binary_hash` — exact tool identity.
- `container_image_digest` — the ArchPipe container image's digest.
- `pdk_version` — for synthesis stages.
- `input_hashes` — SHA256 of every input file.
- `random_seeds` — every seed set during the run.
- `config_resolved` — the merged config (defaults + project overrides + CLI overrides) actually used.
- `host_fingerprint` — kernel version, CPU model, available RAM (informational; not part of the strict reproducibility contract, but useful for diagnosing host-dependent behavior).

### Determinism Classification

Each stage type declares its determinism class in the wrapper:

- **deterministic** — same inputs → identical outputs. Required to pass bit-identical regression in CI.
- **stochastic-bounded** — same inputs → statistically equivalent outputs. Wrapper documents the variance bounds.
- **wall-clock-dependent** — outputs depend on host wall-clock or system load (e.g., performance-counter results). Wrapper documents what is and isn't reproducible.

### CI Enforcement

- Every wrapper has a regression test in `tests/`. The test runs the wrapper on a fixed input and compares against `tests/expected/`.
- For deterministic stages: bit-identical comparison.
- For stochastic-bounded stages: comparison against documented variance bounds.
- Regression failures block PR merges.

### Failure Mode

If a manifest cannot reconstruct its run, that is a bug. Specifically:
- Missing `tool_binary_hash` → bug.
- Manifest references a tool version not in any tagged ArchPipe release → bug (we never let mismatched versions exist).
- Random seeds were set but not logged → bug.

The orchestrator refuses to run if it detects a setup that would produce a non-reproducible result (e.g., an unpinned tool version).

## Rationale

Reproducibility cannot be a documentation aspiration. Without mechanical enforcement, the pipeline will produce confident nonsense at scale, and confident nonsense at scale is worse than slow careful research. The cost of building reproducibility-as-invariant in Phase 2 is real but bounded; the cost of retrofitting it in Phase 8 would be enormous.

Determinism classification matters because not every tool is deterministic, and pretending they are produces false reproducibility claims. Honest classification keeps the contract honest.

## Consequences

**Positive:**
- Published results from ArchPipe carry a real reproducibility guarantee.
- Users can re-run any historical result by feeding its manifest to the orchestrator.
- Bugs that affect reproducibility are caught in CI, not at paper-submission time.

**Negative:**
- Every wrapper must do the bookkeeping. Mitigation: SDK provides this for free; wrappers declare classification.
- Stochastic tools require honest variance documentation, which is engineering work. Mitigation: only required where determinism is impossible.
- Pinning everything (tools, dependencies, seeds) creates upgrade toil. Mitigation: automated weekly upgrade PRs.

## Alternatives Considered

- **Reproducibility as best-effort documentation.** What most architecture research does today. Rejected because the pipeline's whole value proposition rests on its results being credible.
- **Snapshot-based reproducibility (record VMs, replay).** Heavier than needed for our purpose; manifest-based reconstruction is sufficient when tool versions and configs are pinned.

## Open Questions Deferred

- How to handle reproducibility across container architecture changes (e.g., x86 → ARM hosts). Defer; v1.0 documents x86_64 Linux as the canonical reproducibility platform.
- Whether to publish a public reference results repository against which users can validate locally. Defer to Phase 9.
