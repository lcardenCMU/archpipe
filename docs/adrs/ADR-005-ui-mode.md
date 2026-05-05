# ADR-005: User Interface Mode

**Status:** Accepted
**Date:** 2026-05-05

## Context

ArchPipe needs an interface architects use to drive runs, browse results, manage sessions, and review reports. The choice between CLI-primary, web-primary, and equal support shapes the scope of v1.0 and the development order of UI work.

## Decision

ArchPipe is **CLI-primary**. All operations are accessible via `archpipe <command>`. A web dashboard is a Phase 7 add-on for browsing and visualization; the CLI is sufficient for v1.0 and the dashboard is optional.

### CLI Surface (Phase 7 Deliverable)

```
archpipe init <project>            Scaffold a new project
archpipe shell --project <name>    Drop into the project's container shell
archpipe stage <stage>             Run a single pipeline stage
archpipe sweep <param-spec>        Run a parameter sweep
archpipe loop design-verify        Run the design/verify two-agent loop
archpipe report <run-id>           Generate a report
archpipe diff <run-a> <run-b>      Compare two runs
archpipe lineage <run-id>          Trace provenance
archpipe budget                    Token usage reporting
archpipe ls                        List runs in current project
archpipe show <run-id>             Detailed run info
archpipe install <addon>           Install an optional tool package
archpipe doctor                    Diagnose environment issues
```

### Web Dashboard (Phase 7 Optional)

If shipped in v1.0:
- Browse runs and their reports.
- Compare results across runs.
- View session reports inline (mirror of GitHub issues).
- View the project's lineage graph.
- Token-usage charts.

The dashboard is read-mostly. Mutations go through the CLI.

## Rationale

Architects work in terminals. They have shell aliases, scripts, tmux sessions, and SSH habits already optimized. A CLI-primary tool fits their workflow without forcing context switches.

The dashboard is genuinely useful for browsing and visualization but is not on the critical path. Building it well takes real engineering effort that is better spent on stage coverage and the flagship project for v1.0.

The CLI must expose every operation. Anything dashboard-only would be a trap: users who prefer scripting would hit walls, and the dashboard would inevitably accumulate one-off features that should have been CLI commands.

## Consequences

**Positive:**
- Architects can script the pipeline trivially.
- All capability is accessible without GUI.
- Dashboard development is decoupled from core pipeline work.

**Negative:**
- New users without strong CLI fluency face a steeper initial learning curve. Mitigation: clear tutorial in v1.0, dashboard in v1.1.
- Visualization in a terminal is cramped. Mitigation: reports are HTML/PDF via Quarto; the CLI opens them in the browser.

## Alternatives Considered

- **Web-primary.** Friendlier for newcomers, but loses scriptability and forces architects out of their workflow.
- **Equal support (full feature parity).** Doubles the UI surface for v1.0. Not justified.
- **Notebook-primary (Jupyter).** Good for analysis, wrong shape for orchestration.

## Open Questions Deferred

- Whether to ship the dashboard in v1.0 or v1.1. Working answer: scope as nice-to-have for v1.0; do not block release on it.
- Self-hosted MLflow vs. SaaS experiment-tracking integration. Defer; MLflow self-hosted for v1.0.
