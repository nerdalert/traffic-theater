# Troubleshooting

- **Element not found:** inspect the live DOM and wait for the application-ready
  marker; do not replace a missing control with a fabricated result panel.
- **UI not ready:** separate Kubernetes readiness from application serving and
  overlay acceptance.
- **Trace indexing delay:** poll by exact request or trace ID with a deadline.
- **Wrong trace:** require current-run timestamps and expected services or
  attributes before opening Jaeger.
- **Port-forward failure:** capture the child process, poll `try_wait`, and
  force-kill after a bounded deadline.
- **Silent audio:** inspect the audio stream and RMS/volume, not only its
  existence.
- **Caption overlap:** run the overlap checker and regenerate cues.
- **Scene dimensions:** render every slide at the configured viewport.
- **FFmpeg failure:** inspect the first failing input independently with ffprobe.
- **Missing fonts:** use a documented installed font or package the licensed
  font; never silently substitute clipped text.
- **Stale runtime:** use fresh clusters, unique run IDs, and scoped teardown.
- **Contradictory proof:** stop, report the algorithm actually deployed, and
  revise the narrative or implementation before recording again.
