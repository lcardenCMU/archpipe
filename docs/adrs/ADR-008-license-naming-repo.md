# ADR-008: License, Naming, Repository Structure

**Status:** Accepted
**Date:** 2026-05-05

## Context

These are decisions that are paperwork-shaped but expensive to reverse: the project's license, name, hosting, and overall repository organization. Locking them now prevents costly re-decisions later (license changes need every contributor's consent; monorepo↔polyrepo splits are painful migrations).

## Decision

### Name

**ArchPipe** is the project name. Working name during development; subject to a final review at v1.0 release. The name captures: hardware **arch**itecture pipeline; integrates many tools as a **pipe**line of stages.

### License

**Apache 2.0.**

### Host

**GitHub.** The repository lives at a GitHub URL (specific organization/account TBD by the architect at repo-init time).

### Repository Structure

**Monorepo** for the orchestration core (this repo). External tool sources are vendored or git-submoduled, pinned by SHA in each tool's `manifest.yaml`.

```
archpipe/                          (this repo, the monorepo root)
  README.md
  CLAUDE.md                        # agent orientation
  LICENSE                          # Apache 2.0
  CONTRIBUTING.md                  # contribution guide
  CHANGELOG.md
  .gitignore
  .github/                         # issue templates, workflows
  docs/
    adrs/                          # architectural decision records
    plan/                          # phase plan, glossary
  schemas/                         # JSON schemas (handoff, results, manifests)
  archpipe/                        # main Python package (built in Phase 2+)
    handoff/
    tool/
    orchestrator/
    agents/
    cli/
    reporting/
  tools/                           # per-tool sealed packages
    _template/                     # template for new tools
    <tool-name>/                   # one directory per integrated tool
  spikes/                          # Phase 0 spike prototypes
  scripts/                         # one-off setup/maintenance scripts
  tests/                           # cross-cutting integration tests
```

External tools (gem5, Chipyard, OpenROAD, etc.) are not committed to this repo. They are referenced by SHA in each tool package's `manifest.yaml` and fetched at image-build time.

## Rationale

**Apache 2.0** is the right license for a project that integrates the Tier 1 tool ecosystem. Chipyard, OpenROAD, gem5 (BSD), and most of the integrated tools are permissive-licensed. Apache 2.0 is permissive, includes a patent grant (which matters for hardware tools), and is broadly accepted in academic and industrial settings. GPL would create license-compatibility friction with several integrated tools and is rejected.

**GitHub** is the practical default. The audience (architects, students, open-source EDA folks) is on GitHub. Using GitHub-specific features (Issues, Actions, Projects, Discussions) is acceptable per ADR-005 and the session-report decision.

**Monorepo** for the orchestration core because the components (handoff, SDK, CLI, agents, reporting) are tightly coupled and developed together. A polyrepo split would impose coordination overhead with no real benefit. External tool sources are *not* in the monorepo because that would balloon clone sizes and confuse upstream tracking.

## Consequences

**Positive:**
- License compatibility with the Tier 1 ecosystem is locked in.
- A single `git clone` gets a contributor everything they need to develop ArchPipe (modulo the actual tools, which the container builds).
- The repository structure mirrors the architectural structure cleanly.

**Negative:**
- Apache 2.0 does not require derivative works to be open-source. Some users may prefer a copyleft license. Acceptable tradeoff for compatibility.
- Coupling to GitHub makes alternative-host migration moderate work. Mitigation: the session-report and CI patterns are mostly portable; only Issue integration is GitHub-specific.

## Alternatives Considered

- **MIT.** Even more permissive, but lacks Apache's patent grant. Rejected.
- **GPL.** Would create license incompatibility with parts of the integrated tool ecosystem. Rejected.
- **MPL.** Intermediate option but adds complexity without clear benefit for our case. Rejected.
- **GitLab / Gitea / self-hosted.** Defensible but has lower adoption among the audience. The CI and Issue infrastructure on GitHub is also more mature.
- **Polyrepo (handoff, SDK, CLI as separate repos).** Adds coordination overhead. Rejected.
- **Tools-in-monorepo.** Massive clone size, confusion with upstream. Rejected.

## Open Questions Deferred

- Final project name at v1.0 release. ArchPipe stays as working name unless something compelling arrives.
- GitHub organization name. Architect's call at repo-init.
- Whether to mirror the repo to other hosts post-v1.0. Defer.
