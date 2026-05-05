# Per-Tool Package Template

Copy this directory when integrating a new tool. The structure is mandated by ADR-001 and ADR-003.

## How To Use

```bash
cp -r tools/_template tools/<your-tool-name>
cd tools/<your-tool-name>
# Edit each file in this order:
#   1. SKILL.md           — write this FIRST. It forces you to articulate the tool.
#   2. manifest.yaml      — fill in machine-readable metadata.
#   3. config/defaults.yaml
#   4. config/schemas/    — input.schema.json, results.schema.json
#   5. wrapper/           — the Python ToolWrapper subclass and parser
#   6. examples/          — minimal/ and typical/
#   7. tests/             — fixtures, expected, test_wrapper.py
#   8. docs/              — deeper docs that SKILL.md links to
#   9. VERSION, CHANGELOG.md
```

## File-by-File Guide

- **SKILL.md** — agent-facing guide, 500–800 words. What the tool does, canonical invocation, where the schemas are, common gotchas, what's in `docs/` for deeper reading.
- **manifest.yaml** — validated against `schemas/handoff/tool-manifest.schema.json`.
- **config/defaults.yaml** — wrapper's default config, applied when the user doesn't override.
- **config/schemas/input.schema.json** — JSON Schema for valid input configs (catches errors at config time).
- **config/schemas/results.schema.json** — JSON Schema for the wrapper's `results.csv`. Extends `schemas/results-stages/<stage>.schema.json` with tool-specific fields if needed.
- **bin/** — tool binaries. May be symlinks to the system-installed tool, or pre-built binaries shipped with the package.
- **share/** — tool's own resources (e.g., gem5-resources for gem5).
- **examples/minimal/** — smallest working invocation. Used by tests and as agent reference.
- **examples/typical/** — representative real use. Used by tests and as agent reference.
- **wrapper/__init__.py** — the `ToolWrapper` subclass. Imports the SDK's base class.
- **wrapper/parser.py** — output parser (raw tool output → `results.csv` rows).
- **wrapper/summary.j2** — Jinja template for `summary.md`. Tier-1 fills in the narrative.
- **tests/fixtures/** — known-good inputs.
- **tests/expected/** — known-good outputs for regression tests.
- **tests/test_wrapper.py** — pytest tests.
- **docs/** — deeper references SKILL.md links to (when SKILL.md says "see docs/configs.md for the full config reference," the file is here).
- **VERSION** — single line with the tool's version.
- **CHANGELOG.md** — what changed in this package's integration when versions bumped.

## Validation

Every wrapper must:
1. Validate its config against `config/schemas/input.schema.json` before running the tool.
2. Validate its produced `results.csv` against `config/schemas/results.schema.json` before writing.
3. Pass its regression test in `tests/test_wrapper.py`.

The wrapper SDK (built in Phase 2) provides helpers for all three.
