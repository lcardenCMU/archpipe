# ADR-009: Schema and Prompt Versioning

**Status:** Accepted
**Date:** 2026-05-05

## Context

Two artifact classes break compatibility when changed silently: the handoff schemas (manifests, results, summary metadata) and the prompt templates (which produce different outputs as upstream models change). Both need versioning policies that catch breakage at write/CI time, not at downstream-stage-failure time.

## Decision

### Schema Versioning

JSON schemas (handoff manifests, per-stage results, session reports) follow **semantic versioning**:

- **MAJOR** — breaking change. Old readers refuse to parse. Required: a migration script (`scripts/migrate-schema-vN-to-vN+1.py`) that converts existing manifests forward.
- **MINOR** — additive backward-compatible. New optional fields. Old readers can ignore the new fields.
- **PATCH** — clarifications, documentation fixes. No semantic change.

Every manifest includes `schema_version`. Readers refuse to consume unknown major versions and warn (not fail) on unknown minor versions.

The schema files in `schemas/` are committed alongside the code that consumes them. CI exercises a regression test that ensures example documents validate against current schemas.

### Prompt Versioning

Prompt templates live in `archpipe/prompts/` as Jinja templates. Each prompt:

- Has a top-of-file metadata block declaring the version, target tier (Tier 1 or Tier 2), and target model checkpoints.
- Has at least one regression test in `tests/prompts/` that runs the prompt against pinned model versions and validates the output against expected structure.
- Cannot be changed without bumping its version and updating regression expectations.

```jinja
{# prompt_version: 1.2.0
   target_tier: 1
   target_models: [qwen2.5-coder:32b, deepseek-coder-v2]
   description: Parse a gem5 stats.txt into structured results.csv rows.
#}
...
```

CI runs the regression suite weekly against the pinned models. A regression failure triggers human review; the prompt either gets fixed or the pinned model checkpoint gets updated, with a clear changelog entry.

### Handling Model Drift

When upstream models update (Claude, Qwen, etc.), expect prompt regressions. Policy:

1. CI catches regressions on the weekly run.
2. Failures open an issue automatically.
3. Architect (or a debug agent) diagnoses: is the new model actually better? Is the prompt now wrong?
4. Resolution is either a prompt update (with version bump) or a model pin update.

The orchestrator does not auto-update prompts in response to upstream changes. Drift must be acknowledged.

## Rationale

Both schemas and prompts are interfaces. Changing them silently breaks downstream code or downstream agent behavior. Versioning makes changes deliberate and reviewable.

For schemas, semver is the standard answer. For prompts, semver-with-regression-tests is the closest equivalent — model behavior is not as deterministic as code, so we test against pinned model checkpoints to define "correct."

## Consequences

**Positive:**
- Schema changes are caught at PR time, not in production.
- Prompt regressions are caught weekly, not at flagship-paper-submission time.
- Migration scripts ensure old data stays usable.

**Negative:**
- Maintenance overhead. Mitigation: small scripts, simple structure.
- Prompt regression tests need pinned model checkpoints, which can drift if Ollama/Anthropic deprecate them. Mitigation: documented procedure to update the pinned checkpoint when upstream EOLs a model.

## Alternatives Considered

- **No schema versioning.** Common but accumulates breakage debt. Rejected.
- **Hash-based schema identity.** More precise but harder for humans to read and reason about. Rejected.
- **No prompt versioning.** Standard in many AI projects. Rejected because the pipeline depends on prompts producing structured, predictable output.

## Open Questions Deferred

- Whether to include schema migration in the runtime (auto-migrate on read) or leave it as offline scripts. Working answer: offline scripts only; runtime migration would hide problems.
- Long-term strategy for prompt portability across very different model families. Defer; revisit if Ollama / Claude divergence becomes a real maintenance burden.
