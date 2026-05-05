# Spike 1 — Two-Container Handoff

## What This Spike Is Answering

**Question:** Can two containers exchange a complete, schema-valid ArchPipe handoff via a shared volume, with one Ollama call between them, within reasonable token and time budgets?

**Why it matters:** This validates the substrate of the entire system. If this is awkward or breaks easily, everything we build on top of it inherits the awkwardness. Better to discover that now.

**This spike is throwaway.** Don't engineer for production. Engineer to answer the question.

## What "Done" Looks Like

By the end of this spike:
- Two minimal Docker containers exist (Producer, Consumer).
- Producer creates a fake gem5-style stats output and writes a complete handoff directory matching `schemas/handoff/manifest.schema.json`.
- Consumer reads that handoff, validates the manifest, asks a local Ollama model to summarize it, and produces its own handoff.
- A `FINDINGS.md` documents what worked, what was awkward, what the timing was, and what we'd change for Phase 1.

## Scaffolding: Sub-Tasks

Work through these in order. After each sub-task, produce a CHECKPOINT REPORT in the format specified in `/CLAUDE.md` and STOP. Wait for the architect's go-ahead before the next sub-task.

### Sub-Task 1.1 — Read and orient

Read the project's CLAUDE.md, all ADRs (especially 001, 002, 003), the manifest schema (`schemas/handoff/manifest.schema.json`), and this INSTRUCTIONS.md. Do not write any code yet.

**Produce a CHECKPOINT REPORT covering:**
- Confirm you understand the question this spike answers.
- Identify any contradictions or ambiguities you noticed in the documents.
- State what you think the minimal Producer container needs to do (in 3–5 bullet points).
- State what the minimal Consumer container needs to do (in 3–5 bullet points).
- List anything you're unsure about that would benefit from architect clarification before coding.

### Sub-Task 1.2 — Producer container skeleton

Create `producer/` containing:
- `Dockerfile` — minimal Python 3.12 image, installs `jsonschema` and any other minimal deps.
- `producer.py` — the script the container runs. Generates a tiny fake gem5-style stats file (a few lines like `sim_ticks 1234567`, `cpu.ipc 1.42`), then writes a complete handoff directory at `/handoff/producer-run/` matching the manifest schema.
- `requirements.txt` — Python deps.

Use real values for hashes and SHAs. For values you can't compute (like `pipeline_git_sha` since this is a spike), use realistic placeholders documented as "spike placeholder."

**Validate the manifest against `schemas/handoff/manifest.schema.json` inside the container before writing it.** Use `jsonschema` Python lib.

**Produce a CHECKPOINT REPORT covering:**
- Files created.
- The schema validation approach used.
- Any schema fields you found awkward or unclear.
- Token usage estimate.

### Sub-Task 1.3 — Test the producer in isolation

Build the Producer image. Run it. Verify it produces a valid handoff directory.

```bash
docker build -t archpipe-spike1-producer ./producer
mkdir -p ./shared-handoff
docker run --rm -v $(pwd)/shared-handoff:/handoff archpipe-spike1-producer
ls -la ./shared-handoff/producer-run/
```

Check that all required files exist. Validate the manifest with a host-side Python script using `jsonschema`.

**Produce a CHECKPOINT REPORT covering:**
- Does the container build? (yes/no, time taken)
- Does it run successfully? (yes/no)
- Is the produced handoff schema-valid? (yes/no)
- The full directory listing of what was produced.
- Any unexpected behavior.

### Sub-Task 1.4 — Consumer container skeleton

Create `consumer/` containing:
- `Dockerfile` — same minimal Python image, also includes the Ollama Python client library (`ollama` package).
- `consumer.py` — reads `/handoff/producer-run/`, validates its manifest, calls a local Ollama model to produce a summary, then writes its own handoff at `/handoff/consumer-run/` (also schema-valid).
- `requirements.txt`.

For the Ollama call: use a very small model (`tinyllama` or similar — see what's locally available; the architect will have Ollama running on the host at `http://host.docker.internal:11434`). The prompt: "Summarize this run's results in ≤50 words: {results data from producer's results.csv}."

The consumer's `parent_runs` field in its manifest must reference the producer's run_id. This is the lineage check.

**Produce a CHECKPOINT REPORT covering:**
- Files created.
- How you handled the Ollama connection (host networking? bridge?).
- The model you targeted and why.
- Token-equivalent estimate of the Ollama call.

### Sub-Task 1.5 — End-to-end test

Build the Consumer image. Run the full pipeline:

```bash
# Clean
rm -rf ./shared-handoff
mkdir -p ./shared-handoff

# Producer
time docker run --rm -v $(pwd)/shared-handoff:/handoff archpipe-spike1-producer

# Consumer
time docker run --rm \
    -v $(pwd)/shared-handoff:/handoff \
    --add-host=host.docker.internal:host-gateway \
    archpipe-spike1-consumer
```

Verify both handoffs exist, both are schema-valid, and the consumer's manifest correctly references the producer's run_id.

**Produce a CHECKPOINT REPORT covering:**
- Wall-clock time for producer and consumer.
- Both manifests validated? (yes/no)
- Lineage correct? (yes/no)
- Output of `ls -la ./shared-handoff/` (full tree).
- Any failures or rough edges.

### Sub-Task 1.6 — Findings document

Write `FINDINGS.md` in this spike directory covering:

1. **Did the spike answer its question?** Yes/no with detail.
2. **What worked well.** The schema/SDK structure, the volume-based handoff, etc.
3. **What was awkward.** Anything that fought you or felt clunky.
4. **What was surprising.** Anything you didn't expect, good or bad.
5. **Timing and cost.** Wall-clock per stage; token usage estimate.
6. **Implications for Phase 1.** What should we keep, change, or rethink based on this experience? Be specific.
7. **Recommended ADR amendments.** If anything you encountered suggests an ADR needs updating, list it here.

**Produce a final CHECKPOINT REPORT covering:**
- FINDINGS.md location.
- Top 3 takeaways.
- Recommendation: PROCEED to Spike 3, or STOP and discuss findings first.

## Constraints

- **Use only `schemas/handoff/manifest.schema.json` from the parent repo.** Don't invent your own schema.
- **No production code.** Quick and minimal. We're answering a question.
- **Do not modify ADRs or top-level docs.** If you think one is wrong, flag it in your CHECKPOINT REPORT and FINDINGS.md.
- **Stop and ask if blocked for more than 15 minutes** on any sub-task.

## What Success Means For This Spike

The spike succeeds if we end up with a clear, evidence-based answer to: *"Is the file-based handoff substrate workable?"* — not necessarily perfect, but workable. If the answer turns out to be "no" or "yes but with these specific changes," that is a successful spike too. We'd rather know now.
