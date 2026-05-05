# Contributing to ArchPipe

ArchPipe is in active early development (Phase 0). External contributions are welcomed but the architecture is still firming up. Please read `docs/adrs/` before proposing changes.

## How Decisions Are Made

ArchPipe uses Architectural Decision Records (ADRs) for cross-cutting decisions. ADRs live in `docs/adrs/`. To propose a new decision or change an existing one, submit an ADR draft as a pull request.

ADRs are immutable once accepted. To change a decision, write a new ADR that supersedes the old one.

## Code Style

- **Python**: 3.12, type hints everywhere, ruff + black, no implicit `Any`.
- **YAML**: 2-space indent, no tabs.
- **Markdown**: prose paragraphs preferred over heavy bullet lists.
- **Commits**: imperative present tense ("Add gem5 wrapper" not "Added").

## Branching

- `main` — stable.
- `phase<N>/<feature>` — phase-aligned work.
- `feature/<name>` — human-led feature work.
- `session/<id>` — agent sessions (auto-created).

## Adding A New Tool

See `tools/_template/README.md` for the per-tool package layout. The high-level steps:

1. Copy `tools/_template/` to `tools/<your-tool>/`.
2. Fill in `SKILL.md` first (this forces clarity).
3. Then `manifest.yaml`, schemas, defaults, wrapper, tests.
4. Submit a PR.

## Issues

Use the issue templates in `.github/ISSUE_TEMPLATE/`:
- Bug report
- Tool integration request
- Research project proposal

## License

By contributing, you agree your contributions are licensed under Apache 2.0.
