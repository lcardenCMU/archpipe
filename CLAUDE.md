# CLAUDE.md — ArchPipe Project Orientation

You are Claude Code, working on **ArchPipe**: an AI-assisted hardware architecture development pipeline. Read this file carefully on every session start. It is the single source of truth for how to work in this project.

## What ArchPipe Is

ArchPipe is a containerized environment that integrates open-source hardware-architecture tools (gem5, Chipyard, OpenROAD, Yosys, FireSim, etc.) into a unified pipeline. Architects use it to: profile workloads, run simulations, modify RTL, verify designs, run synthesis, emulate on FPGA, and produce reports — with AI agents handling integration glue, parameter sweeps, log analysis, and reporting.

The architect is always in control. AI agents are force multipliers, not replacements.

## Project Status

**We are in Phase 0 (architectural decisions and spike prototypes).** Production code does not yet exist. Your immediate work is the spikes in `spikes/`. Phase 1 starts after spikes complete and the architect reviews them.

## How To Work In This Project — Read This Section First

This project uses **scaffolded execution with checkpoint reports.** That means:

1. **Tasks are broken into explicit sub-tasks.** Each spike has an `INSTRUCTIONS.md` with numbered sub-tasks. Do them in order.
2. **You stop after each sub-task and produce a CHECKPOINT REPORT.** The report has a fixed format (see below). Do not proceed to the next sub-task on your own.
3. **The architect reads the report and tells you to proceed, modify, or stop.**

This is intentional. The architect is learning what works in agent workflows alongside building the pipeline. Surprises now are cheap; surprises in Phase 5 are not.

### Checkpoint Report Format

After each sub-task, print a report exactly in this format. Use the literal string `=== CHECKPOINT REPORT ===` as the marker so the architect can find it.

```
=== CHECKPOINT REPORT ===
Spike: <spike name>
Sub-task: <sub-task number and title>
Status: COMPLETE | BLOCKED | PARTIAL

What I did:
- <bullet, ≤15 words each>
- <bullet>

Files created/modified:
- <path>: <one-line purpose>

Key decisions I made (and why):
- <decision>: <reason in ≤25 words>

Things I'm uncertain about:
- <uncertainty>: <what would resolve it>

Token usage estimate (this sub-task): ~<N>K input + ~<N>K output

Recommended next action:
- PROCEED to sub-task <N+1>
- WAIT for architect input on: <specific question>
- STOP because: <reason>

=== END REPORT ===
```

**Then stop. Do not start the next sub-task until the architect explicitly tells you to.**

### When You Are Genuinely Blocked

If you cannot make meaningful progress on a sub-task, stop early and produce a `Status: BLOCKED` report. Do not flail. Do not produce hundreds of lines of speculative code hoping something works. The architect would rather discuss the block than review a wrong direction.

### When To Stop Without Being Told

Stop and produce a checkpoint report immediately if:
- You realize the instructions contradict an ADR.
- A sub-task requires access to something outside your working directory.
- You're about to make changes touching more than ~10 files when not explicitly asked to.
- You've made the same kind of fix twice and it didn't stick.
- You're about to run a command that would take more than 30 minutes.
- Something feels off and you can't articulate why. Trust this instinct.

Asking is cheap. Pressing on with a wrong assumption is expensive.

## Key Documents

Read these on first session, in this order:

1. `README.md` — project overview
2. `docs/plan/PHASE_PLAN.md` — the phased development plan
3. `docs/adrs/` — every architectural decision (ADR-001 through ADR-009). Read all of them.
4. `docs/plan/GLOSSARY.md` — project-specific vocabulary
5. The spike's own `INSTRUCTIONS.md` if you're working on a spike

## Architecture in One Page

```
~/archpipe/                          # on user's host
  projects/<name>/                   # bind-mounted into container
    src/                             # user's RTL, configs, scripts
    configs/<tool>/                  # per-tool config overrides
    runs/<run-id>/                   # handoff directories
      manifest.json
      inputs/
      outputs/
      results.csv
      summary.md
      artifacts/
    artifacts/                       # per-project artifact pointers
    sessions/                        # session reports (mirror of GH issues)
    .archpipe/                       # project metadata (state.db, cache)
  config/                            # API keys, NOT mounted into container
                                     # secrets injected as env vars at start

Container internals:
  /opt/archpipe/                     # baked into image, read-only
    tools/<tool-name>/               # per-tool sealed packages
    archpipe/                        # the orchestration code (this repo)
  /work/                             # bind from ~/archpipe/projects/<current>/
  /var/archpipe/artifacts/           # named volume
  /var/archpipe/scratch/             # named volume
  /var/archpipe/state/               # named volume
```

## The Three Agent Tiers

When you implement or modify ArchPipe code that calls AI agents, route correctly:

- **Tier 0 (deterministic Python).** Schema validation, content hashing, file-format conversion, DAG construction. No LLM.
- **Tier 1 (Ollama, local).** Log parsing, stat aggregation, plot generation, summary.md drafting, briefing-pack assembly, narrative diff generation. Cheap; use generously.
- **Tier 2 (Claude Code, this is you).** RTL design, verification spec authoring, debug of non-obvious failures, architectural decisions, cross-cutting refactors. Expensive; use deliberately.

**Default policy:** try Tier 1 first with a generous budget; escalate to Tier 2 with a tight budget only if Tier 1 fails.

## The Handoff Schema

Every pipeline stage produces a directory matching this layout. Downstream stages consume `summary.md` and `results.csv` only — never `outputs/` unless debugging:

```
runs/<run-id>/
  manifest.json       # required: metadata, hashes, versions, schema version
  inputs/             # required: input files (or pointers), hash-pinned
  outputs/            # required: raw tool output (logs, dumps)
  results.csv         # required: canonical numerical results per stage schema
  summary.md          # required: ≤300 word agent-generated narrative
  artifacts/          # optional: structured artifacts (waveforms, GDS)
  schema-version.txt  # required: emergency back-compat marker
```

Schemas live in `schemas/handoff/` and `schemas/results-stages/`. Validate every manifest before writing.

## The Per-Tool Package Layout

Every tool lives in its own sealed package. Template: `tools/_template/`. Copy when adding a new tool. Contents:

```
tools/<tool-name>/
  SKILL.md              # short top-level guide (500-800 words) for agents
  manifest.yaml         # machine-readable metadata
  config/
    defaults.yaml
    schemas/
      input.schema.json
      results.schema.json
  bin/
  share/
  examples/
    minimal/
    typical/
  wrapper/
    __init__.py         # ToolWrapper subclass
    parser.py
    summary.j2          # Jinja template for summary.md
  tests/
    fixtures/
    expected/
    test_wrapper.py
  docs/                 # deeper references SKILL.md links to
  VERSION
  CHANGELOG.md
```

When wrapping a new tool: copy `tools/_template/`, fill in SKILL.md first, then implement the wrapper.

## Code Location Rules

Two places code can live:

- **Inside a tool package** (`tools/<tool>/wrapper/`): code specific to that one tool. If we deleted the tool, this code would be deleted too.
- **In `archpipe/`**: code operating across tools or not specific to any. If we deleted any tool, this code would still be useful.

Test: "If this tool didn't exist, would this code still make sense?" Yes → outside. No → inside.

## Token Economy Rules (CRITICAL)

You cost real money. Optimize aggressively:

1. **Read only what you need.** Don't `view` entire directories or large files unless you have a reason.
2. **Use briefing packs.** When designing tasks for sub-sessions, narrow visible filesystem to what's relevant.
3. **Push work to Tier 1.** If a task is mechanical (parsing, summarization, format conversion), route to Ollama.
4. **Track your token usage.** Estimate it in checkpoint reports.
5. **Never read tool source code unless modifying it.** Read SKILL.md and docs/ instead.

## Working Directory Rules

You'll typically be invoked with a narrow working directory. Do not `cd ..` to escape it. Do not modify files outside it. The project-scoped bind-mount means you literally cannot see other projects or the user's home directory.

## Style Conventions

- **Python**: 3.12, type hints everywhere, ruff + black, no implicit `Any`. Prefer dataclasses over dicts.
- **YAML**: 2-space indent, no tabs, no trailing whitespace.
- **Markdown**: prose paragraphs. Lists only when content is genuinely list-shaped.
- **Commits**: imperative present tense ("Add gem5 wrapper" not "Added"). One logical change per commit.
- **Branches**: `session/<id>` for agent sessions, `feature/<name>` for human work, `phase<N>/<feature>` for phase work.

## When This File Is Wrong

If something here contradicts what the architect tells you in a session: architect wins. Note the contradiction in your checkpoint report.

If something here contradicts an ADR: ADR wins. ADRs are the source of truth.
