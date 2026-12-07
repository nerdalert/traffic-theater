#!/usr/bin/env python3
"""Validate the prompt-free native replay artifact before building the dashboard."""

from __future__ import annotations

import argparse
import hashlib
import json
import math
import sys
from pathlib import Path
from typing import Any


SCENES = (
    ("Factual question · full history", "MEDIUM", "Qwen/Qwen3-0.6B", 32, False),
    ("Math proof · full history", "REASONING", "Qwen/Qwen3-1.7B", 32, False),
    ("Math proof · final message only", "MEDIUM", "Qwen/Qwen3-0.6B", 32, False),
    ("Streaming response", "SIMPLE", "Qwen/Qwen3-0.6B", 8, True),
)
LABELS = {"SIMPLE", "MEDIUM", "COMPLEX", "REASONING"}
FORBIDDEN_KEYS = {"authorization", "body_base64", "body_text", "context", "messages", "prompt", "secret", "token"}


def check(condition: bool, message: str) -> None:
    if not condition:
        raise ValueError(message)


def check_content_free(value: Any) -> None:
    if isinstance(value, dict):
        for key, child in value.items():
            check(key.lower() not in FORBIDDEN_KEYS, "export contains private request or credential fields")
            check_content_free(child)
    elif isinstance(value, list):
        for child in value:
            check_content_free(child)


def validate(evidence: dict[str, Any], run_dir: Path | None = None) -> None:
    check(evidence.get("schemaVersion") == 1, "unsupported evidence schema")
    check(evidence.get("qualificationPassed") is True and evidence.get("historical") is False, "evidence is not a fresh passing qualification")
    source = evidence.get("source", {})
    check(source.get("classifierBackend") == "native", "dashboard evidence does not use the native classifier")
    check(source.get("generation") == "simulated", "generation provenance is missing")
    check(source.get("llmDComponentsDeployed") == 0, "native runtime inventory contains llm-d components")
    check(len(source.get("aiRevision", "")) == 40 and len(source.get("coreRevision", "")) == 40, "source revision is missing")
    check(len(source.get("nativeClassifierRevision", "")) == 40, "native source revision is missing")
    check(len(source.get("artifactSha256", "")) == 64, "classifier artifact digest is missing")
    check(source.get("modelRevision") == source.get("tokenizerRevision"), "model and tokenizer revisions do not match")
    check(source.get("taxonomyRevision") == "scr-default-anchors-v1", "unexpected taxonomy")
    check(source.get("nativeClassifierImageID", "").startswith("sha256:"), "native runtime image identity is missing")
    check(len(source.get("runtimeImages", [])) >= 5, "runtime image inventory is incomplete")
    check(not any("llm-d" in image.get("image", "").lower() or "llmd" in image.get("image", "").lower() for image in source["runtimeImages"]), "runtime inventory includes llm-d")
    check(len(source.get("receiptManifestSha256", "")) == 64, "raw receipt manifest digest is missing")
    check(evidence.get("scope", {}).get("cleanup") == "removed", "task-owned Kind resources remain")
    check(evidence["scope"].get("productionAuthorizationQualified") is False, "synthetic auth is misrepresented")
    check(evidence["scope"].get("realGenerationQualityQualified") is False, "simulator output is misrepresented as model quality")
    check(evidence["scope"].get("nativeListenerRollback") == "not_run", "native rollback result is stale or misrepresented")
    check(evidence["scope"].get("deployedHttp2SiblingCancellation") == "not_run", "HTTP/2 cancellation result is stale or misrepresented")

    scenes = evidence.get("scenes", [])
    check(len(scenes) == len(SCENES), "expected four receipt-verified scenes")
    for scene, expected in zip(scenes, SCENES, strict=True):
        title, label, model, cap, streaming = expected
        check(scene.get("title") == title, "scene name differs from the dashboard contract")
        check(scene.get("topLabel") == label, f"unexpected label for {title}")
        check(
            scene.get("effectiveModel") == model
            and scene.get("forwardedModel") == model
            and scene.get("receivedModel") == model,
            f"selected, forwarded, and received models differ for {title}",
        )
        expected_backend = "Large vLLM VCR" if model == "Qwen/Qwen3-1.7B" else "Small vLLM VCR"
        check(scene.get("selectedBackend") == expected_backend, f"backend receipt attribution differs for {title}")
        check(scene.get("outputLimit") == cap and scene.get("receivedOutputLimit") == cap, f"received output cap differs for {title}")
        check(scene.get("path") == "/v1/chat/completions" and scene.get("receiptCount") == 1, f"backend receipt is not unique for {title}")
        check(scene.get("stream") is streaming, f"response framing differs for {title}")
        check(scene.get("scoreKind") == "cosine_similarity", f"score semantics differ for {title}")
        ranks = scene.get("ranks", [])
        scores = [rank.get("score") for rank in ranks]
        check(len(ranks) == 4 and {rank.get("label") for rank in ranks} == LABELS, f"rank set differs for {title}")
        check(all(isinstance(score, (int, float)) and math.isfinite(score) and -1 <= score <= 1 for score in scores), f"invalid score for {title}")
        check(scores == sorted(scores, reverse=True), f"rank order differs for {title}")
        check(scene.get("requestId") and scene.get("classifierCorrelationId"), f"request correlation is missing for {title}")
        if streaming:
            check(scene.get("firstEventMs", 0) > 0 < scene.get("terminalEventMs", 0), "SSE event timing is missing")
            check(scene["firstEventMs"] < scene["terminalEventMs"], "client SSE events are out of order")
            check(scene.get("backendFirstEventMs", 0) < scene.get("backendTerminalEventMs", 0), "backend SSE events are out of order")
        else:
            check(scene.get("firstEventMs") is None and scene.get("terminalEventMs") is None, "non-stream scene has SSE timings")

    check_content_free(evidence)
    if run_dir is not None:
        summary = json.loads((run_dir / "summary.json").read_text(encoding="utf-8"))
        check(source.get("runId") == summary.get("run_id"), "dashboard evidence points to another run")
        check(summary.get("result") == "passed" and summary.get("cleanup") == "removed", "source run is incomplete")
        for relative, expected_sha in source.get("evidenceFileSha256", {}).items():
            raw_file = run_dir / relative
            check(raw_file.is_file(), "source evidence file is missing")
            digest = hashlib.sha256(raw_file.read_bytes()).hexdigest()
            check(digest == expected_sha, "source evidence checksum changed")


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("evidence", type=Path)
    parser.add_argument("--run-dir", type=Path, help="Raw run directory to verify evidence-file hashes against.")
    args = parser.parse_args()
    try:
        validate(json.loads(args.evidence.read_text(encoding="utf-8")), args.run_dir)
    except (OSError, KeyError, TypeError, ValueError, json.JSONDecodeError):
        print("FAIL evidence rejected: missing, mismatched, historical, or private data present", file=sys.stderr)
        return 1
    print(f"PASS evidence: four receipt-verified native scenes; source run and artifact identities match")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
