"""ArchPipe Spike 1 — consumer.

Reads /handoff/producer-run/, validates the producer's manifest, calls
a local Ollama model for a summary, then writes its own schema-valid
handoff at /handoff/consumer-run/. parent_runs links to the producer's
run_id (the lineage check).
"""

from __future__ import annotations

import csv
import datetime as dt
import hashlib
import json
import shutil
import sys
import uuid
from pathlib import Path

import jsonschema
from ollama import Client

SCHEMA_PATH = Path("/app/manifest.schema.json")
PRODUCER_RUN = Path("/handoff/producer-run")
CONSUMER_RUN = Path("/handoff/consumer-run")
OLLAMA_HOST = "http://host.docker.internal:11434"
OLLAMA_MODEL = "qwen2.5:0.5b"
OLLAMA_TIMEOUT_S = 60

# Spike placeholder: no surrounding git repo, so use a 40-hex sentinel.
SPIKE_PIPELINE_GIT_SHA = "0" * 40
SPIKE_PROJECT_GIT_SHA = "0" * 40
# Spike placeholder: container can't read its own image digest from
# inside without mounting the docker socket. Format-valid sentinel.
SPIKE_CONTAINER_IMAGE_DIGEST = "sha256:" + ("0" * 64)


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def utc_now_iso() -> str:
    return dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def validate_manifest(manifest: dict, schema: dict) -> None:
    jsonschema.validate(
        instance=manifest,
        schema=schema,
        format_checker=jsonschema.FormatChecker(),
    )


def main() -> int:
    started_at = utc_now_iso()
    schema = json.loads(SCHEMA_PATH.read_text())

    producer_manifest_path = PRODUCER_RUN / "manifest.json"
    producer_results_path = PRODUCER_RUN / "results.csv"
    producer_manifest = json.loads(producer_manifest_path.read_text())

    validate_manifest(producer_manifest, schema)

    # ADR-009: refuse unknown major schema version.
    producer_major = producer_manifest["schema_version"].split(".")[0]
    if producer_major != "1":
        print(
            f"consumer: refusing producer with major schema_version "
            f"{producer_major} (this consumer speaks 1.x)",
            file=sys.stderr,
        )
        return 2

    results_csv_text = producer_results_path.read_text()

    prompt = (
        "Summarize this run's results in <=50 words:\n"
        f"{results_csv_text}"
    )
    client = Client(host=OLLAMA_HOST, timeout=OLLAMA_TIMEOUT_S)
    ollama_response = client.generate(
        model=OLLAMA_MODEL,
        prompt=prompt,
        stream=False,
    )
    # ollama 0.6.x returns a pydantic-style object; coerce to dict so we
    # can serialise the raw response for debug.
    response_obj = (
        ollama_response if isinstance(ollama_response, dict)
        else ollama_response.model_dump()
    )
    summary_text = (response_obj.get("response") or "").strip()

    CONSUMER_RUN.mkdir(parents=True, exist_ok=True)
    inputs_dir = CONSUMER_RUN / "inputs"
    outputs_dir = CONSUMER_RUN / "outputs"
    artifacts_dir = CONSUMER_RUN / "artifacts"
    inputs_dir.mkdir(exist_ok=True)
    outputs_dir.mkdir(exist_ok=True)
    artifacts_dir.mkdir(exist_ok=True)

    # ADR-003: inputs/ may be pointers or copies; copies for tiny files.
    shutil.copy2(producer_manifest_path, inputs_dir / "producer-manifest.json")
    shutil.copy2(producer_results_path, inputs_dir / "producer-results.csv")

    (outputs_dir / "ollama-response.json").write_text(
        json.dumps(response_obj, indent=2, default=str, sort_keys=True) + "\n"
    )

    # Summarisation stage doesn't fit simulation.schema.json. Emit a
    # plausible per-stage CSV with summarisation-relevant counters.
    # Substrate gap noted for FINDINGS.md.
    with (CONSUMER_RUN / "results.csv").open("w", newline="") as f:
        w = csv.writer(f)
        w.writerow([
            "stage_type",
            "parent_run_id",
            "model",
            "prompt_eval_count",
            "eval_count",
            "summary_word_count",
        ])
        w.writerow([
            "summarization",
            producer_manifest["run_id"],
            OLLAMA_MODEL,
            response_obj.get("prompt_eval_count", ""),
            response_obj.get("eval_count", ""),
            len(summary_text.split()),
        ])

    (CONSUMER_RUN / "summary.md").write_text(summary_text + "\n")
    (CONSUMER_RUN / "schema-version.txt").write_text("1\n")

    script_path = Path(__file__).resolve()
    input_hashes = {
        "producer-manifest.json": sha256_file(inputs_dir / "producer-manifest.json"),
        "producer-results.csv": sha256_file(inputs_dir / "producer-results.csv"),
    }
    manifest = {
        "schema_version": "1.0.0",
        "run_id": str(uuid.uuid4()),
        "tool_name": "spike1-consumer",
        "tool_version": "0.1.0",
        # Spike placeholder: no real tool binary; hash consumer.py itself.
        "tool_binary_hash": sha256_file(script_path),
        "pipeline_git_sha": SPIKE_PIPELINE_GIT_SHA,
        "project_git_sha": SPIKE_PROJECT_GIT_SHA,
        "input_hashes": input_hashes,
        "container_image_digest": SPIKE_CONTAINER_IMAGE_DIGEST,
        "started_at": started_at,
        "completed_at": utc_now_iso(),
        "status": "success",
        # LLM call: same prompt + pinned model, but sampling is stochastic.
        "determinism_class": "stochastic-bounded",
        "parent_runs": [producer_manifest["run_id"]],
    }

    validate_manifest(manifest, schema)

    (CONSUMER_RUN / "manifest.json").write_text(
        json.dumps(manifest, indent=2, sort_keys=True) + "\n"
    )

    print(f"consumer: wrote schema-valid handoff at {CONSUMER_RUN}")
    print(f"consumer: run_id={manifest['run_id']}")
    print(f"consumer: parent_run_id={producer_manifest['run_id']}")
    print(f"consumer: summary_word_count={len(summary_text.split())}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
