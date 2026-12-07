#!/usr/bin/env python3
"""Build the 12-slide editable HTML deck from receipt-verified native evidence."""

from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

from validate_native_evidence import validate


def replace_once(text: str, old: str, new: str, *, count: int = 1) -> str:
    actual = text.count(old)
    if actual < count:
        raise ValueError(f"deck source mismatch: expected at least {count} occurrence(s) of {old!r}, found {actual}")
    return text.replace(old, new, count)


def build(template: str, evidence: dict) -> str:
    validate(evidence)
    html = template.replace(
        "Native-default presentation preview — qualification pending",
        "Native Kubernetes qualification · real native classifier · simulated generation",
    )
    html = replace_once(
        html,
        "Applications can retain their explicit model choice, or operators can enable automatic selection for a configured inference path.",
        "Praxis preserves explicit model choices by default. Native automatic selection is used only when an administrator enables auto-route on a dedicated listener.",
    )
    html = replace_once(html, "Default / Praxis native", "Native default / administrator-enabled auto-route")
    html = replace_once(
        html,
        "<b>Approved frontier model</b><span>OpenAI, Anthropic or another provider</span>",
        "<b>Approved off-premises frontier model</b><span>OpenAI, Anthropic or another provider</span>",
    )

    scenes = evidence["scenes"]
    slide_titles = {9: 0, 10: 1, 11: 2}
    matches = list(re.finditer(r'<section class="slide[^>]*data-slide="(\d+)"[^>]*>.*?</section>', html, re.DOTALL))
    if len(matches) != 12:
        raise ValueError(f"supplied deck has {len(matches)} slide sections, expected 12")
    parts: list[str] = []
    cursor = 0
    for match in matches:
        parts.append(html[cursor : match.start()])
        number = int(match.group(1))
        slide = match.group(0)
        if number in slide_titles:
            scene = scenes[slide_titles[number]]
            score = scene["ranks"][0]["score"]
            score_text = f"{score:.8f}"
            slide = replace_once(slide, "<span>Target</span>", f"<span>{score_text}</span>")
            slide = replace_once(
                slide,
                "Expected leading label; native score populated from fresh receipts.",
                f"Cosine similarity {score_text} · classifier {scene['classifierMs']:.2f} ms · {scene['inputTokens']} input tokens.",
            )
            slide = replace_once(slide, "Expected backend model", "Backend received")
            slide = re.sub(
                r"Client requested: <b>[^<]*</b><br>Output cap: [^<]*",
                f"Client requested: <b>{scene['requestedModel']}</b><br>Output cap: {scene['receivedOutputLimit']} tokens",
                slide,
                count=1,
            )
            model_line = re.search(r"<div class=\"model\">([^<]+)</div>", slide)
            if model_line is None or model_line.group(1) != scene["receivedModel"]:
                raise ValueError(f"slide {number} backend model differs from the raw receipt")
            receipt_text = (
                f"<div class=\"case-bottom\"><b>Replay request:</b> {scene['title']} "
                f"<span>Verified Kubernetes receipt · {scene['selectedBackend']} · one matching dispatch</span></div>"
            )
            slide, changed = re.subn(r"<div class=\"case-bottom\">.*?</div>", receipt_text, slide, count=1)
            if changed != 1:
                raise ValueError(f"slide {number} replay label was not updated")
        if number == 12:
            slide = replace_once(
                slide,
                "The native path is independent of llm-d; the optional integration uses the same Praxis selection policy. Next: evaluate quality, latency and total cost on real generation models.",
                (
                    f"Full history sent the factual case to {scenes[0]['receivedModel']} after MEDIUM ({scenes[0]['ranks'][0]['score']:.8f}) "
                    f"and the proof case to {scenes[1]['receivedModel']} after REASONING ({scenes[1]['ranks'][0]['score']:.8f}). "
                    f"The final-message-only case returned to {scenes[2]['receivedModel']}. For Streaming response, the client received its first "
                    f"event at {scenes[3]['firstEventMs']:.2f} ms and the terminal event at {scenes[3]['terminalEventMs']:.2f} ms. "
                    "The native runtime had no llm-d components. Generation was simulated; evaluate real model quality and cost next."
                ),
            )
        parts.append(slide)
        cursor = match.end()
    parts.append(html[cursor:])
    result = "".join(parts)

    required = [scene["title"] for scene in scenes]
    for title in required:
        if title not in result:
            raise ValueError(f"deck does not contain the actual replay scene name {title!r}")
    for stale in ("presentation preview", "qualification pending", "populated from fresh receipts", "Native replay target", "Target</span>"):
        if stale in result:
            raise ValueError(f"deck still contains placeholder text: {stale}")
    if len(re.findall(r'<section class="slide[^>]*data-slide="\d+"', result)) != 12:
        raise ValueError("deck slide count changed")
    if re.search(r'<section class="slide dark', result):
        raise ValueError("opening or closing slide is dark-themed")
    return result


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--evidence", type=Path, required=True)
    parser.add_argument("--template", type=Path, default=Path(__file__).resolve().parents[1] / "slides/deck.template.html")
    parser.add_argument("--output", type=Path, default=Path(__file__).resolve().parents[1] / "slides/deck.html")
    parser.add_argument("--run-dir", type=Path, help="Also verify raw source receipt hashes.")
    args = parser.parse_args()
    try:
        evidence = json.loads(args.evidence.read_text(encoding="utf-8"))
        validate(evidence, args.run_dir)
        result = build(args.template.read_text(encoding="utf-8"), evidence)
        args.output.parent.mkdir(parents=True, exist_ok=True)
        args.output.write_text(result, encoding="utf-8")
    except (OSError, KeyError, TypeError, ValueError, json.JSONDecodeError):
        print("FAIL deck build rejected missing, mismatched, or historical native evidence", file=sys.stderr)
        return 1
    print(f"PASS built 12-slide light deck from run {evidence['source']['runId']}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
