# Generic technical-demo recording task

Create a narrated, evidence-backed live technical demonstration.

Project: `<PROJECT_NAME>`
Repository: `<PROJECT_REPOSITORY>`
Demo: `<DEMO_DIRECTORY>`
Tracing UI: `<TRACING_UI_URL>`
Trace backend: `<TRACE_BACKEND>`
Output directory: `<OUTPUT_DIRECTORY>`

Behavior to prove: `<BEHAVIOR_TO_PROVE>`
Baseline: `<BASELINE_STATE>`
State change: `<STATE_CHANGE>`
Recovery: `<RECOVERY_STATE>`

Before implementation, inspect the application, deployment, UI, and existing
recording assets. Produce a short plan and identify the real algorithm. Hard
stop if the requested narrative contradicts the deployed behavior; describe the
actual behavior or propose an implementation change instead.

Define hard gates for baseline, transition, recovery, exact request/trace
correlation, HTTP results, and cleanup. Separate demonstrated, configured,
inferred, and unsupported behavior. Start from a clean environment, record
source/image provenance, and rehearse the entire causal sequence without
recording. Preserve every failed attempt and its diagnosis.

Then:

1. Build live HTML/CSS slides, including “What This Demo Proves”, topology,
   responsibility boundaries, causal sequence, results, limitations, and summary.
2. Use Playwright for real browser navigation and controls at 1920x1080.
3. Show traffic generation and changing runtime state live.
4. Open the exact current trace in Jaeger or the configured trace backend.
5. Generate continuous text-to-speech narration that explains waits and causal
   ownership. Whisper transcribes the narration; it is not the voice generator.
6. Validate caption timing, overlap, terminology, and safe placement.
7. Assemble H.264/AAC media with FFmpeg.
8. Validate dimensions, codecs, audio presence, black frames, captions,
   checksums, secrets, provenance, and evidence manifest.
9. Clean up only resources created by this run.

Do not use screenshots as substitutes for live browser behavior, select stale
traces, discard inconvenient requests, weaken assertions, expose secrets, or
commit/publish unless explicitly authorized. Return the final media path,
evidence path, exact results, failed attempts, limitations, and cleanup status.
