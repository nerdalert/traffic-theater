#!/usr/bin/env python3
"""Generate the editable 16:9 technical deck and per-slide web pages."""
from html import escape
from pathlib import Path

slides = [
    ("Why route on history?", "Same last turn. Different work.",
     [("Earlier turns", "A factual lookup", "The final user turn asks for the answer."),
      ("Earlier turns", "An induction proof", "The same final turn now asks for formal reasoning.")],
     "One stateless Chat Completions request carries the ordered conversation."),
    ("Architecture", "Praxis owns the model choice.",
     [("Ingress", "Praxis", "Authenticate the caller and check disclosure and model eligibility."),
      ("Evidence", "Complexity classifier", "Rank the conversation and return evidence to Praxis."),
      ("Dispatch", "Praxis → backend", "Commit the eligible logical model and forward the actual JSON.")],
     "The classifier supplies evidence. The gateway applies policy and owns inference dispatch."),
    ("Classifier", "A small encoder supplies the signal.",
     [("Encode", "MiniLM / BERT", "The pinned llm-d model embeds the ordered text in 384 dimensions."),
      ("Compare", "Labeled anchors", "Cosine similarities rank SIMPLE, MEDIUM, COMPLEX and REASONING."),
      ("Constrain", "256 token IDs", "The tested profile counts role framing and rejects 257 before classifier contact.")],
     "Cosine scores measure similarity. Model choice remains a separate policy decision."),
    ("Routing modes", "Automatic selection is an opt-in.",
     [("Ordinary listener", "Client-selected model", "Existing explicit routing and streaming. Zero classifier calls."),
      ("Pilot listener", "Admin-enabled auto routing", "An eligible request can override a supplied model."),
      ("Rollback", "Restore explicit routing", "New requests use the active explicit configuration.")],
     "Operators configure model tiers. Use on-premises models for routine work and reserve off-premises frontier models for harder requests."),
    ("Evidence", "Follow the decision to the backend.",
     [("Signal", "Rank and classifier time", "Compare the FULL-history paths to a latest-turn baseline."),
      ("Dispatch", "Correlated request receipt", "Verify selected model, native request path and output cap."),
      ("Response", "Progressive SSE", "A separate streamed request records first and terminal events.")],
     "The demo UI shows recorded Kind evidence and identifies every replay as historical."),
    ("Qualification and next experiment", "A routing result is only the first proof.",
     [("Recorded Kind", "6/6 vs. 3/6", "Expected routes for FULL versus latest-turn text on six synthetic examples."),
      ("Offline challengers", "Trained heads", "Compare a four-label head and a binary triage head with the pinned anchor model."),
      ("Model utility", "Run both real models", "Measure answer quality, latency, and total cost across on-premises and off-premises models.")],
     "VCR receipts prove dispatch and streaming. Production trust and model utility remain open."),
    ("Demo walkthrough", "Compare three decisions and one stream.",
     [("Compare", "Fact lookup → proof", "The final words stay fixed while earlier turns change."),
      ("Isolate", "Proof → latest turn", "Remove earlier history and inspect the changed rank and backend."),
      ("Verify", "Open streaming proof", "Read the exact model receipt and progressive event timing.")],
     "Start the evidence replay dashboard after this slide."),
]

root = Path(__file__).resolve().parents[1] / "slides"
root.mkdir(exist_ok=True)
header = """<!doctype html><html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>Praxis · Semantic routing</title><link rel="stylesheet" href="deck.css"></head><body>"""
sections = []
for index, (label, headline, cards, takeaway) in enumerate(slides, 1):
    cells = "".join(
        f'<article><p>{escape(kicker)}</p><h2>{escape(title)}</h2><div>{escape(detail)}</div></article>'
        for kicker, title, detail in cards
    )
    section = f"""<section class="slide" data-slide="{index}">
<div class="mast"><strong>PRAXIS <b>/</b> SEMANTIC ROUTING</strong><span>{index:02} / {len(slides):02}</span></div>
<p class="label">{escape(label)}</p><h1>{escape(headline)}</h1>
<div class="diagram" style="--cards:{len(cards)}">{cells}</div>
<p class="takeaway">{escape(takeaway)}</p></section>"""
    sections.append(section)
    (root / f"slide-{index:02}.html").write_text(header + section + "</body></html>\n")
(root / "deck.html").write_text(header + "\n".join(sections) + "</body></html>\n")
