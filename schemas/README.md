# ArchPipe Schemas

JSON Schema definitions for ArchPipe's contract artifacts. All written against JSON Schema 2020-12.

## Layout

```
schemas/
  handoff/                          # cross-cutting handoff schemas
    manifest.schema.json            # per-run manifest.json
    session-report.schema.json      # agent session reports
    tool-manifest.schema.json       # per-tool package manifest.yaml
  results-stages/                   # per-stage results.csv schemas
    simulation.schema.json          # gem5, ChampSim, etc.
    synthesis.schema.json           # Yosys + OpenROAD outputs
    verification.schema.json        # cocotb, formal results
    profiling.schema.json           # perf, PAPI counters
    (more added as stages are wrapped)
```

## Validation

Every produced artifact must validate against its schema before being written. The `archpipe.handoff` Python module provides validation helpers used by all wrappers.

CI runs schema validation against example documents. Any change to a schema that breaks an example must include either a fix to the example or a migration script.

## Versioning

Per ADR-009, schemas use semantic versioning. The `schema_version` field is required in every artifact. Readers refuse to consume unknown major versions.

## Adding A New Schema

1. Add the file to the appropriate directory.
2. Add an example document under `tests/schemas/examples/`.
3. Add a regression test that validates the example.
4. Update this README's layout section.
