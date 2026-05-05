# Spike 3 — gem5 Wrapper Prototype

## What This Spike Is Answering

**Question:** Does the per-tool package layout (ADR-001, ADR-003) survive contact with gem5 — the most idiosyncratic tool we'll wrap? Specifically: can a thin prototype wrapper around gem5 produce a complete, schema-valid handoff for a small workload?

**Why it matters:** gem5 is the largest, most complicated tool in the Tier 1 list. If our wrapper architecture works for gem5, it'll work for everything else. If it doesn't, we want to find out now so we can fix the architecture, not Phase 5's worth of wrappers.

**This spike is throwaway.** We're prototyping the wrapper shape, not building the production gem5 wrapper.

## What "Done" Looks Like

By the end of this spike:
- A `tools/gem5-spike/` directory exists, populated from `tools/_template/`.
- The wrapper can run gem5 on a tiny workload (the smallest gem5 example we can find — a hello-world in syscall emulation mode is fine) and produce a complete handoff at `runs/<run-id>/`.
- The handoff includes a schema-valid `manifest.json`, a `results.csv` matching the simulation results schema, an Ollama-drafted `summary.md`, and the raw `outputs/`.
- A `FINDINGS.md` documents what worked, what was clunky, and what implications this has for the production wrapper SDK.

## Prerequisites

- gem5 must be installed and runnable (either inside a container the architect provides, or on the host). The spike doesn't need to install gem5; it just needs to drive it.
- Ollama running locally with a code-friendly small model (e.g., `qwen2.5-coder:7b` or `tinyllama` — whatever's available).

## Scaffolding: Sub-Tasks

Work through these in order. After each sub-task, produce a CHECKPOINT REPORT in the format specified in `/CLAUDE.md` and STOP.

### Sub-Task 3.1 — Read and orient

Read CLAUDE.md, ADR-001 through ADR-003 and ADR-006, the tool-template README, and a brief gem5 doc page (the architect will provide a link or a short reference). Don't write code yet.

**Produce a CHECKPOINT REPORT covering:**
- Confirm the question this spike answers.
- Sketch the simplest gem5 invocation we can wrap (hello-world in syscall emulation mode is fine).
- Identify which fields of the manifest schema you can't easily populate for a real gem5 run, and how you'll handle them.
- List what you'd want to know from the architect before starting code.

### Sub-Task 3.2 — Copy the template, fill SKILL.md

Copy `tools/_template/` to `tools/gem5-spike/`. Fill in `SKILL.md` based on what you know about gem5 (or can quickly look up). Write SKILL.md FIRST per CLAUDE.md guidance — it forces you to articulate the tool before coding.

Don't fill in everything else yet. Just `SKILL.md`.

**Produce a CHECKPOINT REPORT covering:**
- SKILL.md word count.
- The "Common Gotchas" section (paste it).
- The "Performance Characteristics" section.
- Any places where you wanted to write something but didn't have the information.

### Sub-Task 3.3 — Manifest, defaults, schemas

Fill in `manifest.yaml` (validated against `schemas/handoff/tool-manifest.schema.json`), `config/defaults.yaml`, and `config/schemas/input.schema.json`.

For the input schema: focus on the few config fields we need for a hello-world run (binary path, ISA, memory size). Don't try to capture all of gem5's option space.

**Produce a CHECKPOINT REPORT covering:**
- The fields you chose to expose in the input schema and why.
- The defaults you chose.
- Schema validation passes for the example config you intend to use.

### Sub-Task 3.4 — Wrapper code

Implement `wrapper/__init__.py` and `wrapper/parser.py`. The wrapper does NOT need to depend on the (not-yet-built) ArchPipe SDK — write it as a self-contained Python module that, given a config, runs gem5 and produces a handoff directory.

The wrapper should:
1. Validate the config against `config/schemas/input.schema.json`.
2. Hash the binary inputs.
3. Invoke gem5 with the appropriate command line.
4. Capture stdout/stderr/exit-code.
5. Parse `stats.txt` for IPC, cycles, instructions retired (a few key stats — don't try to extract everything).
6. Write `manifest.json`, `results.csv`, raw `outputs/`, and a placeholder `summary.md`.
7. Validate the manifest before writing.

**Produce a CHECKPOINT REPORT covering:**
- Files created.
- Lines of code total.
- The parser approach (what stats are extracted, how).
- Any places you had to make architectural decisions not covered by the ADRs (and what you decided).

### Sub-Task 3.5 — Run it on a hello-world

Run the wrapper on a hello-world gem5 invocation. The tiniest example available.

```bash
cd tools/gem5-spike
python -m wrapper --config config/defaults.yaml --output runs/$(uuidgen)
```

(Adjust the invocation to match what you actually built.)

Verify the handoff directory contains every required file and that the manifest validates against the schema.

**Produce a CHECKPOINT REPORT covering:**
- Wall-clock time for the run.
- Full `ls -la` of the handoff directory.
- The manifest validates? (yes/no)
- The results.csv contents.
- gem5's actual exit status and any stderr noise worth flagging.

### Sub-Task 3.6 — Generate the summary via Ollama

Add a step to the wrapper that calls Ollama to draft `summary.md` from the parsed results. Use the `summary.j2` template from the tool template as a starting point.

Re-run the wrapper. Verify summary.md is produced and is reasonable (not hallucinated, not empty).

**Produce a CHECKPOINT REPORT covering:**
- Ollama model used.
- Summary.md produced (paste the full thing).
- Approximate Ollama-token usage.
- Quality assessment: is the summary accurate? does it mention real numbers from the run?

### Sub-Task 3.7 — Findings document

Write `FINDINGS.md` covering:

1. **Did the wrapper architecture survive contact with gem5?** Specific: which parts felt natural, which fought you?
2. **What's missing from the template?** Things that the template should have but doesn't, based on this experience.
3. **What's over-specified in the template?** Things that felt like cargo-culting.
4. **Schema observations.** Any handoff-schema fields that were awkward to populate, redundant, or missing for gem5's use case.
5. **Implications for the production wrapper SDK (Phase 2).** What patterns should the SDK provide? What helpers would have saved time?
6. **Time and token budget.** How long did this take? Estimated Claude tokens? Ollama compute?
7. **Recommended ADR amendments.** If anything suggests an ADR needs updating, list specifics.

**Produce a final CHECKPOINT REPORT covering:**
- FINDINGS.md location.
- Top 3 takeaways.
- Confidence level (1–10) that the wrapper architecture is workable.
- Recommendation: PROCEED to next spike, or STOP and revise architecture.

## Constraints

- **Don't build the SDK in this spike.** Write a self-contained module. The SDK is Phase 2's job; this spike informs its design.
- **Hello-world workload only.** Long-running gem5 simulations are out of scope. We want to validate the wrapper shape, not benchmark gem5.
- **If gem5 itself fights you,** stop and ask the architect for a different tiny invocation rather than spending an hour on gem5 build issues. The spike is about the wrapper, not gem5.
- **Stop and ask if blocked for more than 20 minutes** on any sub-task.
