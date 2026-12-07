# Praxis native semantic routing presentation

This example contains the editable 12-slide HTML presentation, its receipt-driven build script, per-slide narration, the dashboard narration and click script, and the native evidence export and validation tools. The supplied HTML visual source is preserved as `slides/deck.template.html`; `slides/deck.html` is generated from that template and the fresh native evidence.

The presentation uses the Kubernetes qualification recorded by the task report. The native service was the default classifier for admin-enabled auto-route; llm-d remains an optional adapter. Ordinary explicit-model requests bypass classification. The backends are VCR simulators, so this evidence does not establish production authorization or generation quality.

## Rebuild from a qualified run

Install the repository's Node dependencies with `npm ci`. Use Python 3, `ffmpeg` with Flite support, Chromium from Playwright, and `python-pptx==1.0.2` for the PowerPoint output. Set these variables to the corresponding clean checkout and evidence directories:

```sh
TASK_ROOT=/path/to/praxis-semantic-router-native-default
AI_CHECKOUT=/path/to/praxis-ai-checkout
CORE_CHECKOUT=/path/to/praxis-core-checkout
CLASSIFIER_CHECKOUT=/path/to/praxis-semantic-router-checkout
RUN_DIR="$TASK_ROOT/evidence/kind-native-<run-id>"
OUTPUT_DIR="$TASK_ROOT/evidence/native-recording-package-<timestamp>"
TRACE_PUBLIC=/path/to/praxis-tracing/praxis-semantic-routing/native-demo/public
```

From this example directory:

```sh
python3 scripts/export_native_evidence.py \
  --run-dir "$RUN_DIR" \
  --ai-checkout "$AI_CHECKOUT" \
  --core-checkout "$CORE_CHECKOUT" \
  --native-checkout "$CLASSIFIER_CHECKOUT" \
  --output "$OUTPUT_DIR/native-evidence.json"

python3 scripts/validate_native_evidence.py "$OUTPUT_DIR/native-evidence.json" --run-dir "$RUN_DIR"
python3 scripts/build_dashboard.py \
  --evidence "$OUTPUT_DIR/native-evidence.json" \
  --run-dir "$RUN_DIR" \
  --public-dir "$TRACE_PUBLIC" \
  --validator scripts/validate_native_evidence.py
python3 scripts/build_deck.py \
  --evidence "$OUTPUT_DIR/native-evidence.json" \
  --run-dir "$RUN_DIR" \
  --output slides/deck.html
python3 scripts/generate_audio.py --output-dir "$OUTPUT_DIR" --voice kal

DECK_PATH="$PWD/slides/deck.html" \
RENDER_DIR="$OUTPUT_DIR/slides" \
PDF_PATH="$OUTPUT_DIR/native-semantic-routing-deck.pdf" \
node playwright/render_slides.mjs

DECK_PATH="$PWD/slides/deck.html" \
CAPTION_DIR="$OUTPUT_DIR/captions" \
CAPTION_PREVIEW_DIR="$OUTPUT_DIR/caption-previews" \
node playwright/render_caption_previews.mjs

python3 scripts/build_pptx.py \
  --evidence "$OUTPUT_DIR/native-evidence.json" \
  --run-dir "$RUN_DIR" \
  --slides-dir "$OUTPUT_DIR/slides" \
  --narration-dir narration \
  --output "$OUTPUT_DIR/native-semantic-routing-deck.pptx"
```

Use a new output directory for each attempt. The evidence exporter rejects incomplete or mismatched receipts; the dashboard validator rejects historical evidence, private request content, model/cap mismatches, incomplete runtime inventory, and unqualified source identities. Keep raw Kind logs and credentials out of this repository.

## Narration and recording order

`narration/01.txt` through `narration/12.txt` are the slide scripts. `narration/dashboard.txt` is the spoken dashboard segment and `narration/dashboard-walkthrough.md` is the separate click-by-click guide. The audio generator writes one WAV and measured SRT per segment, intro/dashboard/closing SRTs, a combined walkthrough WAV/SRT, and five click cues. It verifies one second of digital silence at both ends of every segment.

Present slides 1–11, switch to the dashboard and follow the five cues (four scene clicks plus reset), then present slide 12. Replay each saved scene only; do not send a real inference request while recording.
