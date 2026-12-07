from __future__ import annotations

import copy
import importlib.util
import sys
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location("evidence_gate", ROOT / "scripts/validate_native_evidence.py")
gate = importlib.util.module_from_spec(spec)
sys.modules[spec.name] = gate
assert spec.loader is not None
spec.loader.exec_module(gate)


def fixture() -> dict:
    titles = [item[0] for item in gate.SCENES]
    return {
        "schemaVersion": 1,
        "qualificationPassed": True,
        "historical": False,
        "source": {
            "runId": "20261207T000000Z-test",
            "classifierBackend": "native",
            "generation": "simulated",
            "llmDComponentsDeployed": 0,
            "aiRevision": "a" * 40,
            "coreRevision": "b" * 40,
            "nativeClassifierRevision": "c" * 40,
            "artifactSha256": "d" * 64,
            "modelRevision": "model-pin",
            "tokenizerRevision": "model-pin",
            "taxonomyRevision": "scr-default-anchors-v1",
            "nativeClassifierImageID": "sha256:" + "e" * 64,
            "runtimeImages": [{"container": f"image-{index}"} for index in range(5)],
            "receiptManifestSha256": "f" * 64,
        },
        "scope": {
            "cleanup": "removed",
            "productionAuthorizationQualified": False,
            "realGenerationQualityQualified": False,
            "nativeListenerRollback": "not_run",
            "deployedHttp2SiblingCancellation": "not_run",
        },
        "scenes": [
            {
                "title": title,
                "topLabel": label,
                "effectiveModel": model,
                "forwardedModel": model,
                "receivedModel": model,
                "selectedBackend": "Large vLLM VCR" if model == "Qwen/Qwen3-1.7B" else "Small vLLM VCR",
                "outputLimit": cap,
                "receivedOutputLimit": cap,
                "path": "/v1/chat/completions",
                "receiptCount": 1,
                "stream": streaming,
                "scoreKind": "cosine_similarity",
                "requestId": f"request-{index}",
                "classifierCorrelationId": f"correlation-{index}",
                "ranks": [
                    {"label": label, "score": 0.9},
                    {"label": "MEDIUM" if label != "MEDIUM" else "SIMPLE", "score": 0.5},
                    {"label": "COMPLEX", "score": 0.0},
                    {"label": "REASONING" if label != "REASONING" else "SIMPLE", "score": -0.5},
                ],
                "firstEventMs": 10 if streaming else None,
                "terminalEventMs": 20 if streaming else None,
                "backendFirstEventMs": 5 if streaming else None,
                "backendTerminalEventMs": 15 if streaming else None,
            }
            for index, (title, label, model, cap, streaming) in enumerate(gate.SCENES)
        ],
    }


class EvidenceGateTests(unittest.TestCase):
    def test_accepts_native_receipt_manifest(self) -> None:
        gate.validate(fixture())

    def test_rejects_historical_replay(self) -> None:
        evidence = fixture()
        evidence["historical"] = True
        with self.assertRaises(ValueError):
            gate.validate(evidence)

    def test_rejects_received_model_mismatch(self) -> None:
        evidence = fixture()
        evidence["scenes"][1]["receivedModel"] = "Qwen/Qwen3-0.6B"
        with self.assertRaises(ValueError):
            gate.validate(evidence)

    def test_rejects_request_payload_fields(self) -> None:
        evidence = fixture()
        evidence["scenes"][0]["body_text"] = "must not be exported"
        with self.assertRaises(ValueError):
            gate.validate(evidence)

    def test_rejects_unqualified_sse_order(self) -> None:
        evidence = fixture()
        evidence["scenes"][3]["firstEventMs"] = 30
        with self.assertRaises(ValueError):
            gate.validate(evidence)


if __name__ == "__main__":
    unittest.main()
