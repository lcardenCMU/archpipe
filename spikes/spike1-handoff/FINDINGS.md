# Spike 1 — Findings

## Did the spike answer its question?

Yes. The question was: *can two containers exchange a complete, schema-valid ArchPipe handoff via a shared volume, with one Ollama call between them, within reasonable token and time budgets?*

The answer is yes. The Producer container generates a fake gem5-style stats output and writes a complete handoff at `/handoff/producer-run/`. The Consumer container reads it, validates the manifest, calls `qwen2.5:0.5b` on host Ollama through `host.docker.internal:11434`, and writes its own handoff at `/handoff/consumer-run/` with `parent_runs[0]` pointing at the producer's `run_id`. Three independent jsonschema validations passed inside the containers (producer self-validate before write; consumer validate on read of producer; consumer self-validate before write), and a fourth validation on the host using the *canonical* schema (not the vendored copies) confirmed both manifests independently. Lineage and input-hash integrity hold end to end.

The substrate works. File-based handoff via a shared volume, with schema-validated manifests, is a viable foundation for the rest of ArchPipe.

## What worked well

The biggest pleasant surprise was how cheap the substrate is. End-to-end with a warm Ollama (model resident in memory), the pipeline ran in about two seconds wall clock — 366 ms for the producer and 1.6 s for the consumer, with the consumer's time dominated by the LLM call. The handoff machinery itself — directory creation, hashing, schema validation, JSON serialisation, file copying — is sub-200 ms. Nothing about the substrate is going to become a bottleneck at any realistic per-stage scale.

The schema discipline pulled its weight. Validation refused to let the producer write a malformed manifest, and the consumer's *separate* validation step on read meant a hypothetical broken upstream wouldn't have silently propagated downstream. A pattern worth keeping for the Phase 2 SDK emerged almost by accident: vendor the canonical schema into the container's build context for in-container write-time validation, and re-validate against the canonical schema externally at read time or in CI. The first catches wrapper bugs immediately, the second catches drift between vendored copies and the source of truth. Cheap belt-and-braces.

The bind-mount layout from ADR-002 worked without fuss on macOS Docker Desktop. Files written by root inside the container appeared on the host owned by the host user, courtesy of Docker Desktop's UID auto-mapping. Image build was 6 s cold and the run was sub-second.

ADR-009's major-version refusal is implementable in three lines: read `manifest.schema_version`, split on `.`, refuse if the major doesn't match what the reader speaks. That same logic generalises to every consumer of every handoff, so it should live in the SDK rather than being copy-pasted into stage code.

## What was awkward

Several schema-shaped frictions emerged. None were fatal; all are worth designing around in Phase 2.

The schema's `tool_binary_hash` field doesn't fit Python-based wrappers. It expects the SHA256 of "the primary tool binary," but a wrapper that orchestrates `gem5` from Python doesn't have one binary — it has a wrapper script and an underlying tool, and they need separate identification. The spike hashed the wrapper script as a stand-in, which is defensible for a substrate test but conflates two concerns. Real wrappers should record both the underlying tool's hash *and* the wrapper's own version; the schema as written has no field for the latter.

The `container_image_digest` field is unobtainable from inside the container without mounting the docker socket, which we won't do for security reasons (ADR-007). The launcher knows the digest — it pulled the image — but the running container does not. The Phase 1 launcher needs to inject it at start, probably via an environment variable. This isn't really a schema problem; it's an interface contract between the launcher and the wrapper that has to be designed in, not retrofitted.

The manifest's `additionalProperties: false` is strict. There's no slot for a free-form `notes` field where a wrapper could record "this is a spike — the binary hash is the wrapper script, not a real tool" or where a researcher could tag a run. Anything diagnostic flows through `summary.md`, which is meant for narrative, not metadata. Worth a `MINOR` schema bump to add an optional `notes: object` or `tags: array` once the first real need surfaces.

The semver `schema_version` field inside the manifest and the major-only `schema-version.txt` file on disk (per ADR-003's directory layout) are two different artefacts, and it's easy to confuse them. The SDK should expose them through one API.

`simulation.schema.json` is JSON-shaped (top-level `{schema_version, rows: [...]}`), but ADR-003 mandates `results.csv` be a CSV file. To programmatically validate a CSV against a JSON Schema, you have to parse the CSV into a list of dicts and wrap it in a `{schema_version, rows}` envelope before validating. The spike skipped that validation, as directed; doing it would have been straightforward but tedious. The Phase 2 SDK needs to provide a CSV-to-envelope adapter, otherwise wrapper authors will skip validation and ADR-009's whole point gets bypassed.

Stage-type diversity was a real and necessary divergence. The producer is a simulation stage and its `results.csv` columns (`workload`, `instructions_retired`, `cycles`, `ipc`) match `simulation.schema.json`. The consumer is a *summarisation* stage, and forcing it into the simulation schema would have meant emitting fake numerical fields. Instead it emitted summarisation-relevant counters: `stage_type`, `parent_run_id`, `model`, `prompt_eval_count`, `eval_count`, `summary_word_count`. The pragmatic call was right, and it's exactly what real stage diversity will look like. `schemas/results-stages/` will need at least a `summarization.schema.json` companion, and adding new stage classes should be a fill-in-the-template exercise, mirroring the per-tool package philosophy.

The producer writes inputs/, outputs/, results.csv, summary.md, and schema-version.txt *before* it validates the manifest. If validation fails, those files persist on disk without a manifest — a partial handoff. Schema validation correctly refuses to write the manifest, so this isn't a substrate failure, but it leaves litter. The Phase 2 SDK should write the entire handoff to a `<run-id>.tmp/` sibling and atomically `rename` to the final name only after manifest validation passes. Cheap, well-known pattern.

The `ollama` Python package's response shape changes across major versions: 0.6.x returns a pydantic-style object that needs `.model_dump()` to serialise, while 0.3.x returned a plain dict. The consumer carries a one-line `isinstance` coercion, but the wrapper SDK should hide this so stage authors don't have to know.

`input_hashes` permits an empty map. Schema-valid but semantically suspicious for any stage that consumes anything. The SDK should warn, or require an opt-in for genuinely zero-input stages such as a "fetch latest from URL" wrapper.

ADR-009 mandates major-version refusal but doesn't specify *how* to fail. Exit code? Error class? Surfaced where? The consumer picked exit 2, reserving 1 for unhandled exceptions. That's a coin flip, not a contract. The Phase 2 SDK should standardise.

## What was surprising

The biggest surprise was how *small* the pieces are. The producer is about 130 lines of Python including comments. The consumer is about 175. Each Dockerfile is 10–15 lines. The dual-validation pattern is one extra `jsonschema.validate` call per stage. None of this required clever engineering — the schema discipline does most of the work, and the substrate's job is just to be invisible.

The cold-vs-warm Ollama gap was the second surprise. The first call after model load took 15.9 s, of which 15.15 s was `load_duration` (loading qwen2.5:0.5b into RAM). Subsequent calls within the keep-alive window — Ollama defaults to 5 min — were sub-2 s. For a pipeline doing many short LLM calls, which is exactly what Tier 1 in ADR-004 envisions, that 15 s up front is a meaningful tax. Phase 3's agent layer needs an explicit warm-keep strategy: preload at session start, or run Ollama as a long-lived process the orchestrator inherits. Either works; the choice has to be deliberate.

The Ollama response object surprised me too. Even for a 42-word reply the persisted JSON was 2045 bytes, of which the `context` array — 148 ints, the model's tokenised conversation state — accounted for about 38 %. The pydantic wrapper also added empty placeholder fields (`thinking`, `logprobs`, `image`, `completed`, `total`) that the underlying HTTP API didn't return. Persisting `outputs/ollama-response.json` verbatim across thousands of runs would bloat artifact storage with library implementation details that nobody is going to read. The wrapper SDK needs a "strip for archival" helper that keeps the response text and the eval counters but drops the context array and the placeholder fields.

The summary content was a surprise of a different kind. qwen2.5:0.5b confidently produced "123,404,720 instructions" (off by 100×), "869,132 cycles per cycle" (units gibberish), and invented "1,420 IOPS" out of the IPC value. The substrate didn't care — the round-trip succeeded — but this is a clean reminder that 0.5B-class models hallucinate fluently even on tiny structured inputs. The implication isn't "always use 7B+." It's that *substantive* tasks (run summaries, narrative diff, log analysis) need 7B–32B-class models per ADR-004 Tier 1, while *trivial* tasks (format coercion, simple classification) can stay smaller. The agent layer should pick model size by task class, not commit to one default.

## Timing and cost

Wall-clock measurements:

- Producer image build, cold: 6.3 s.
- Consumer image build, base layer cached: 5.9 s.
- Producer run: 366 ms.
- Consumer run, warm Ollama: 1.6 s.
- Consumer run, cold Ollama (1.4 probe): 15.9 s, of which 15.15 s was model load.
- End-to-end producer + consumer, warm: ~2 s.

Token-equivalent for the consumer's LLM call:

- Prompt: ~37 tokens (12 of overhead, ~25 from the producer's `results.csv`).
- Response: ~65 tokens (42 words at the spike's instruction).
- Per-call total: ~100 tokens; effectively free at the local-Ollama tier.

Tier 2 (Claude Code, this spike's "me") cumulative across all six sub-tasks: roughly 66 K input + 24 K output tokens. Within typical spike budgets and well below what the same work would have cost without the scaffolded checkpoint protocol — the architect's review-and-decide gates kept me from speculating into wrong directions.

## Implications for Phase 1

Three substrate decisions are now load-bearing for the Phase 1 launcher and must be implemented, not assumed.

Network bridging must be explicit. The container reaches host Ollama via `--add-host=host.docker.internal:host-gateway`. This works on macOS Docker Desktop and on modern Linux Docker (which honours the `host-gateway` magic value as of 20.10+). It does *not* work on older Linux Docker, on Podman with default config, or on hosts with restrictive iptables. The launcher must construct this flag deliberately, log it, and document the Linux-vs-macOS expectation. ADR-002 and ADR-007 are silent on the bridging mechanism.

UID alignment must be done by the launcher. The bind-mount worked here because Docker Desktop auto-aligns container UID to host UID on macOS. Linux Docker does not — files written by root inside a container land on the host as root-owned, requiring `sudo` to clean up. ADR-002 already acknowledges this and pushes it to the launcher; Phase 1 just has to actually implement it, probably by running the container with `--user $(id -u):$(id -g)` or with an entrypoint that creates the in-container user fresh against the host's UID.

Container-image-digest injection must be a launcher contract. The container can't read its own image digest without privileged docker access. The launcher must inject it as an environment variable at start (something like `ARCHPIPE_IMAGE_DIGEST=sha256:...`), and the wrapper SDK must read it from there for the manifest. Designed in up front; retrofitting later means every existing run's manifest is missing the field.

Beyond the launcher, two design inputs for the Phase 2 SDK are clear enough to encode now. Handoff writes should be atomic: write under `<run-id>.tmp/` and `os.rename` to `<run-id>/` only after manifest validation passes. And `schemas/results-stages/` needs to grow with stage diversity — at minimum a `summarization.schema.json` companion to `simulation.schema.json` — with the SDK making a new stage schema a copy-the-template exercise.

For Phase 2 orchestration: the spike used sequential `docker run`. Real pipelines are DAG-shaped with parallel and conditional stages. Phase 2's Snakemake-based orchestrator handles DAG semantics, and the substrate findings here are compatible with that direction — file-based handoffs map naturally to Snakemake's file-rule model.

For Phase 3 agent work: Ollama needs a warm-keep strategy because a 15 s cold load on every short call is a 10× tax on Tier 1 work, exactly the tier ADR-004 says to use generously. And the agent layer should route by task class to a model class — small models for trivial work, mid-size for substantive — rather than commit to a single default.

A handful of Phase 2 SDK helpers are also implied by what the spike found awkward: a CSV-to-envelope adapter for results validation; a `stage_type`-aware results-schema selector; an Ollama-response stripper that keeps eval counts and response text but discards the context array and pydantic placeholder fields; a unified API for `schema_version` (the manifest field) and `schema-version.txt` (the on-disk marker); and a standardised refusal contract (exit code, error class, log line) for ADR-009 major-version mismatches.

## Recommended ADR amendments

I am not modifying any ADRs in this spike, per the architect's direction, and most findings are *additions* to areas where the ADRs are reasonably silent rather than corrections to claims they make. A handful are worth flagging for the Phase 1 review:

- **ADR-002** could note the network-bridging mechanism (`--add-host=host.docker.internal:host-gateway`) and the Linux-vs-macOS difference. Addition, not contradiction.
- **ADR-003** could clarify that `tool_binary_hash` is the underlying tool binary, not the wrapper, and indicate where wrapper version belongs. The spike's hash-the-wrapper workaround should not become idiom.
- **ADR-006** says stochastic-bounded stages must document variance bounds. The consumer here claims `stochastic-bounded` without bounds because LLM-summarisation bounds don't have an obvious numerical form. Either the SDK should require bounds when the class is declared, or the ADR should explicitly carve out narrative/summarisation stages — pick one.
- **ADR-009** mandates major-version refusal but doesn't specify failure mode (exit code, error class, surfacing). One sentence on standardisation would close the gap.

These are observations for triage at the Phase 1 architect review, not changes I am making.
