#!/usr/bin/env python3
"""Audit native Kind receipts and export a prompt-free dashboard manifest."""

from __future__ import annotations

import argparse
import base64
import hashlib
import json
import math
import subprocess
import sys
from collections import defaultdict
from pathlib import Path
from typing import Any


EXPECTED = (
    ("Factual question · full history", "history-proof_vs_fact-simple", "MEDIUM", "Qwen/Qwen3-0.6B", 32, False),
    ("Math proof · full history", "history-proof_vs_fact-high", "REASONING", "Qwen/Qwen3-1.7B", 32, False),
    (
        "Math proof · final message only",
        "history-proof_vs_fact-latest-turn-only",
        "MEDIUM",
        "Qwen/Qwen3-0.6B",
        32,
        False,
    ),
    ("Streaming response", "pilot-auto-progressive-sse", "SIMPLE", "Qwen/Qwen3-0.6B", 8, True),
)
LABELS = {"SIMPLE", "MEDIUM", "COMPLEX", "REASONING"}
FINAL_MESSAGE = "For this comparison, give me the answer."


def require(condition: bool, message: str) -> None:
    if not condition:
        raise ValueError(message)


def json_file(path: Path) -> Any:
    return json.loads(path.read_text(encoding="utf-8"))


def jsonl(path: Path) -> list[dict[str, Any]]:
    return [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines() if line.strip()]


def sha256(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def file_sha(path: Path) -> str:
    return sha256(path.read_bytes())


def git_revision(path: Path) -> str:
    result = subprocess.run(
        ["git", "-C", str(path), "rev-parse", "HEAD"], check=True, capture_output=True, text=True
    )
    return result.stdout.strip()


def git_dirty(path: Path) -> bool:
    result = subprocess.run(
        ["git", "-C", str(path), "status", "--porcelain"], check=True, capture_output=True, text=True
    )
    return bool(result.stdout.strip())


def read_revision(run: Path, name: str) -> str:
    return (run / name).read_text(encoding="utf-8").strip()


def image_rows(summary: dict[str, Any]) -> list[dict[str, str]]:
    rows: list[dict[str, str]] = []
    for line in summary["running_pod_image_ids"]:
        parts = line.split()
        pod = parts[0]
        container = parts[1]
        image = next((part.removeprefix("image=") for part in parts if part.startswith("image=")), "")
        image_id = next((part.removeprefix("imageID=") for part in parts if part.startswith("imageID=")), "")
        rows.append({"pod": pod, "container": container, "image": image, "imageID": image_id})
    return rows


def verify_raw_run(run: Path, ai: Path, core: Path, native: Path) -> dict[str, Any]:
    summary = json_file(run / "summary.json")
    qualification = json_file(run / "native-qualification.json")
    history = json_file(run / "history-evaluation.json")
    inventory = json_file(run / "native-pod-inventory.json")
    native_manifest = json_file(run / "native-manifest.json")

    require(summary.get("result") == "passed" and summary.get("exit_code") == 0, "Kind run did not pass")
    require(summary.get("cleanup") == "removed", "task-owned Kind resources were not cleaned up")
    require((run / "classifier-backend.txt").read_text(encoding="utf-8").strip() == "native", "run is not native")

    revisions = {
        "ai": read_revision(run, "ai-revision.txt"),
        "core": read_revision(run, "core-revision.txt"),
        "nativeClassifier": read_revision(run, "native-revision.txt"),
    }
    require(git_revision(ai) == revisions["ai"], "AI checkout does not match the qualified revision")
    require(git_revision(core) == revisions["core"], "Core checkout does not match the qualified revision")
    require(git_revision(native) == revisions["nativeClassifier"], "classifier checkout does not match the qualified revision")
    require(not git_dirty(ai) and not git_dirty(core) and not git_dirty(native), "source checkout is dirty")

    core_pin = json_file(run / "ai-core-pin.json")
    require(core_pin.get("core_revision") == revisions["core"], "recorded AI Core pin disagrees with the run")
    require(all(dep.get("rev") == revisions["core"] for dep in core_pin.get("dependencies", {}).values()), "AI lockfile Core pins differ")
    require(file_sha(ai / "Cargo.lock") == (run / "ai-cargo-lock.sha256").read_text().split()[0], "AI lockfile checksum changed")
    require(file_sha(native / "Cargo.lock") == (run / "native-cargo-lock.sha256").read_text().split()[0], "classifier lockfile checksum changed")

    manifest_path = ai / "tests/e2e/semantic-routing/native-manifest.json"
    require(json_file(manifest_path) == native_manifest, "AI artifact manifest differs from the qualified run")
    artifact_digest = sha256(
        ":".join(native_manifest[key + "_sha256"] for key in ("weights", "tokenizer", "config", "anchors")).encode()
    )
    require(artifact_digest == "442ffa3da25665ce45a5ffff5e606ecc586449264b7afbdbc7aaea6b5daf98b2", "unexpected artifact digest")

    containers = [
        container
        for pod in inventory["items"]
        for field in ("initContainers", "containers", "ephemeralContainers")
        for container in pod["spec"].get(field, [])
    ]
    images = [container.get("image", "") for container in containers]
    require(any("native-classifier" in image for image in images), "native classifier is absent from the Pod inventory")
    require(not any("llmd" in image.lower() or "llm-d" in image.lower() for image in images), "llm-d image appears in the native run")
    native_pods = [pod for pod in inventory["items"] if pod["metadata"]["name"].startswith("native-classifier-")]
    require(len(native_pods) == 1, "expected one native classifier Pod")
    statuses = [status for status in native_pods[0]["status"].get("containerStatuses", []) if status["name"] == "native-classifier"]
    require(len(statuses) == 1 and statuses[0].get("imageID", "").startswith("sha256:"), "native runtime imageID is missing")

    backend_receipts: dict[str, list[tuple[dict[str, Any], dict[str, Any], str]]] = defaultdict(list)
    for filename in ("backend-small.jsonl", "backend-large.jsonl"):
        receipts = jsonl(run / "receipts" / filename)
        streams = jsonl(run / "receipts" / f"{filename}.streams")
        require(len(receipts) == len(streams), f"receipt and stream evidence counts differ for {filename}")
        backend_name = "Small vLLM VCR" if filename == "backend-small.jsonl" else "Large vLLM VCR"
        for receipt, stream in zip(receipts, streams, strict=True):
            backend_receipts[receipt.get("request_id", "")].append((receipt, stream, backend_name))

    classifier_rows = jsonl(run / "receipts" / "classifier-real.jsonl")
    classifier_by_id: dict[str, list[dict[str, Any]]] = defaultdict(list)
    for row in classifier_rows:
        classifier_by_id[row.get("request_id", "")].append(row)

    real_history = {case["request_user"]: case for case in history["cases"] if case.get("kind") == "real"}
    checks = qualification["checks"]
    stream_check = checks["pilot_progressive_sse"]
    real_history[stream_check["request_user"]] = stream_check

    scenes: list[dict[str, Any]] = []
    for title, request_id, expected_label, expected_model, expected_cap, streaming in EXPECTED:
        case = real_history.get(request_id)
        require(case is not None, f"missing qualified case: {title}")
        matches = backend_receipts.get(request_id, [])
        require(len(matches) == 1, f"expected one backend receipt for {title}")
        receipt, stream_receipt, backend_name = matches[0]
        body_bytes = base64.b64decode(receipt.get("body_base64", ""), validate=True)
        require(sha256(body_bytes) == receipt.get("body_sha256"), f"backend body digest failed for {title}")
        require(body_bytes.decode("utf-8") == receipt.get("body_text"), f"backend body text differs for {title}")
        body = json.loads(body_bytes)
        require((receipt["method"], receipt["path"]) == ("POST", "/v1/chat/completions"), f"unexpected backend request for {title}")
        require(body.get("model") == expected_model and body.get("max_completion_tokens") == expected_cap, f"wrong model or output cap in receipt for {title}")
        require(body.get("stream") is streaming, f"wrong response framing for {title}")
        require(case.get("top_label") == expected_label and case.get("forwarded_model") == expected_model, f"gateway decision differs for {title}")
        require(case.get("forwarded_output_cap") == expected_cap and case.get("backend_request_id") == request_id, f"gateway receipt correlation differs for {title}")
        require(case.get("non_model_values_unchanged") is True, f"non-model request values changed for {title}")

        classifier_request = case["classifier_request"]
        classifier_response = case["classifier_response"]
        correlation = classifier_request["request_id"]
        correlated = classifier_by_id.get(correlation, [])
        require(len(correlated) == 2, f"classifier receipt count differs for {title}")
        require(any(row.get("event") == "request" and row == classifier_request for row in correlated), f"classifier request receipt differs for {title}")
        require(any(row.get("event") == "response" and row == classifier_response for row in correlated), f"classifier response receipt differs for {title}")
        require(classifier_request.get("context_completeness") == "Full" and classifier_request.get("session_id") == "", f"history contract differs for {title}")
        require(classifier_request.get("signals") == ["complexity"], f"classifier signal differs for {title}")
        require(classifier_response.get("artifact_sha256") == artifact_digest, f"classifier artifact identity differs for {title}")
        require(classifier_response.get("model_revision") == native_manifest["model_revision"], f"model revision differs for {title}")
        require(classifier_response.get("tokenizer_revision") == native_manifest["tokenizer_revision"], f"tokenizer revision differs for {title}")
        require(classifier_response.get("taxonomy_revision") == native_manifest["taxonomy_revision"], f"taxonomy revision differs for {title}")
        require(classifier_response.get("score_kind") == "cosine_similarity", f"score semantics differ for {title}")
        ranks = classifier_response.get("ranked", [])
        scores = [rank.get("score") for rank in ranks]
        require(len(ranks) == 4 and {rank.get("label") for rank in ranks} == LABELS, f"rank set differs for {title}")
        require(all(isinstance(score, (int, float)) and math.isfinite(score) and -1 <= score <= 1 for score in scores), f"invalid classifier score for {title}")
        require(scores == sorted(scores, reverse=True) and ranks[0]["label"] == expected_label, f"rank order differs for {title}")
        classifier_context = classifier_request.get("context", "")
        if request_id in ("history-proof_vs_fact-simple", "history-proof_vs_fact-high"):
            require(FINAL_MESSAGE in classifier_context, f"final comparison message changed for {title}")
            require(classifier_request.get("context_completeness") == "Full", f"FULL history not declared for {title}")
        if request_id == "history-proof_vs_fact-latest-turn-only":
            require(classifier_context.count("role=") == 1 and FINAL_MESSAGE in classifier_context, "final-message-only input changed")

        if streaming:
            first_ms = case.get("sse_first_event_ms")
            terminal_ms = case.get("sse_terminal_ms")
            require(isinstance(first_ms, (int, float)) and 0 < first_ms < terminal_ms, "client SSE order is invalid")
            require(stream_receipt.get("terminal_done") is True, "backend SSE terminal event is missing")
            backend_first = stream_receipt.get("first_data_event_seconds")
            backend_terminal = stream_receipt.get("terminal_done_seconds")
            require(backend_first and backend_terminal and 0 < backend_first < backend_terminal, "backend SSE event order is invalid")
        else:
            first_ms = terminal_ms = None
            backend_first = backend_terminal = None

        scenes.append(
            {
                "title": title,
                "requestId": request_id,
                "classifierCorrelationId": correlation,
                "requestedModel": case.get("requested_model", case.get("client_model")),
                "effectiveModel": case.get("effective_model", case.get("selected_model")),
                "forwardedModel": case.get("forwarded_model", case.get("effective_model", case.get("selected_model"))),
                "receivedModel": body["model"],
                "outputLimit": expected_cap,
                "receivedOutputLimit": body["max_completion_tokens"],
                "selectedBackend": backend_name,
                "path": receipt["path"],
                "stream": streaming,
                "topLabel": ranks[0]["label"],
                "ranks": [{"label": rank["label"], "score": rank["score"]} for rank in ranks],
                "scoreKind": classifier_response["score_kind"],
                "classifierMs": round(float(case.get("classifier_latency_ms", classifier_response.get("latency_ms", 0))), 2),
                "inputTokens": classifier_response.get("input_tokens"),
                "contextMode": (
                    "final message only"
                    if request_id == "history-proof_vs_fact-latest-turn-only"
                    else "single-turn request"
                    if streaming
                    else "full history"
                ),
                "firstEventMs": round(float(first_ms), 2) if first_ms is not None else None,
                "terminalEventMs": round(float(terminal_ms), 2) if terminal_ms is not None else None,
                "backendFirstEventMs": round(float(backend_first * 1000), 2) if backend_first is not None else None,
                "backendTerminalEventMs": round(float(backend_terminal * 1000), 2) if backend_terminal is not None else None,
                "bodySha256": receipt["body_sha256"],
                "receiptCount": 1,
            }
        )

    # Ensure the final-turn comparison is identical across all three requests.
    for request_id in ("history-proof_vs_fact-simple", "history-proof_vs_fact-high"):
        require(FINAL_MESSAGE in real_history[request_id]["classifier_request"]["context"], "FULL pair lost the shared final turn")
    require(real_history["history-proof_vs_fact-latest-turn-only"]["classifier_request"]["context"].count("role=") == 1, "latest-only fixture contains earlier turns")

    for key in ("feature_off_explicit", "feature_on_explicit", "respect_client"):
        check = checks[key]
        receipt = check["backend_receipt"]
        require(check["request_body_sha256"] == receipt["body_sha256"], f"explicit byte parity failed for {key}")
        require(json.loads(receipt["body_text"])["model"] == check["model"], f"explicit model changed for {key}")
    require(checks["invalid_auth"]["status"] == 401 and checks["invalid_auth"]["receipt_counts_unchanged"] is True, "invalid-auth denial failed")
    require(checks["denials_and_oversize"] == "zero classifier or backend receipts", "denial receipt check failed")
    require(checks["hard_model_eligibility"] == "classifier call observed, zero backend receipts", "eligibility gate failed")
    require(checks["wrong_revision"] == 502 and checks["invalid_rank"] == 502, "invalid evidence was accepted")
    require(checks["remote_timeout"] == 503 and checks["overload"] == 429, "remote failure behavior changed")
    require(checks["timeout"] == 200 and checks["http1_reset_zero_backend_receipts"] == "passed", "fallback or HTTP/1 cancellation check failed")
    require(checks["http1_classifier_disconnect"].get("event") == "cancelled", "HTTP/1 classifier cancellation was not observed")

    image_inventory = image_rows(summary)
    image_by_container: dict[str, list[dict[str, str]]] = defaultdict(list)
    for image in image_inventory:
        image_by_container[image["container"]].append(image)
    require("native-classifier" in image_by_container and "praxis-ai" in image_by_container and "vcr" in image_by_container, "runtime image IDs are incomplete")
    native_image_rows = image_by_container["native-classifier"]
    require(len(native_image_rows) == 1 and native_image_rows[0]["imageID"] == statuses[0]["imageID"], "Pod inventory imageID differs from captured runtime ID")
    require(summary.get("kind_cluster"), "Kind cluster identity is missing")

    raw_paths = [
        run / "summary.json",
        run / "native-qualification.json",
        run / "history-evaluation.json",
        run / "native-pod-inventory.json",
        run / "receipts/backend-small.jsonl",
        run / "receipts/backend-small.jsonl.streams",
        run / "receipts/backend-large.jsonl",
        run / "receipts/backend-large.jsonl.streams",
        run / "receipts/classifier-real.jsonl",
    ]
    evidence_hashes = {path.relative_to(run).as_posix(): file_sha(path) for path in raw_paths}
    receipt_material = "\n".join(f"{path.name}:{file_sha(path)}" for path in raw_paths if "/receipts/" in str(path))
    return {
        "schemaVersion": 1,
        "qualificationPassed": True,
        "historical": False,
        "source": {
            "runId": summary["run_id"],
            "cluster": summary["kind_cluster"],
            "aiRevision": revisions["ai"],
            "coreRevision": revisions["core"],
            "nativeClassifierRevision": revisions["nativeClassifier"],
            "aiLockSha256": file_sha(ai / "Cargo.lock"),
            "nativeLockSha256": file_sha(native / "Cargo.lock"),
            "artifactManifestSha256": file_sha(manifest_path),
            "artifactSha256": artifact_digest,
            "modelRevision": native_manifest["model_revision"],
            "tokenizerRevision": native_manifest["tokenizer_revision"],
            "taxonomyRevision": native_manifest["taxonomy_revision"],
            "classifierBackend": "native",
            "generation": "simulated",
            "llmDComponentsDeployed": 0,
            "nativeClassifierImageID": native_image_rows[0]["imageID"],
            "runtimeImages": image_inventory,
            "receiptManifestSha256": sha256(receipt_material.encode()),
            "evidenceFileSha256": evidence_hashes,
        },
        "scope": {
            "syntheticAuthorization": True,
            "productionAuthorizationQualified": False,
            "realGenerationQualityQualified": False,
            "nativeListenerRollback": "not_run",
            "deployedHttp2SiblingCancellation": "not_run",
            "http1Disconnect": "observed_cancelled",
            "cleanup": summary["cleanup"],
        },
        "scenes": scenes,
    }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--run-dir", type=Path, required=True)
    parser.add_argument("--ai-checkout", type=Path, required=True)
    parser.add_argument("--core-checkout", type=Path, required=True)
    parser.add_argument("--native-checkout", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--audit-script", type=Path, help="Run an additional independent receipt audit before exporting.")
    args = parser.parse_args()
    try:
        for checkout in (args.ai_checkout, args.core_checkout, args.native_checkout):
            require(checkout.is_dir(), "source checkout is missing")
        if args.audit_script:
            result = subprocess.run(
                [sys.executable, str(args.audit_script), str(args.run_dir), "--ai-checkout", str(args.ai_checkout)],
                check=False,
                capture_output=True,
                text=True,
            )
            require(result.returncode == 0, "independent receipt audit failed")
        evidence = verify_raw_run(args.run_dir, args.ai_checkout, args.core_checkout, args.native_checkout)
        args.output.parent.mkdir(parents=True, exist_ok=True)
        args.output.write_text(json.dumps(evidence, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
        print(f"PASS exported {len(evidence['scenes'])} receipt-verified native scenes to {args.output}")
        print(f"PASS run={evidence['source']['runId']} AI={evidence['source']['aiRevision']} Core={evidence['source']['coreRevision']}")
        return 0
    except (OSError, KeyError, TypeError, ValueError, json.JSONDecodeError, subprocess.CalledProcessError):
        print("FAIL native evidence export rejected missing, mismatched, or unqualified evidence", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
