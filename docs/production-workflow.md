# Production workflow

1. Define the behavior and non-goals.
2. Describe the real topology and ownership boundaries.
3. Define baseline, transition, and recovery gates.
4. Start from a clean runtime and collect provenance.
5. Rehearse the complete causal sequence without recording.
6. Preserve and classify failed attempts.
7. Record live Playwright scenes only after rehearsal passes.
8. Generate narration from versioned source text.
9. Transcribe narration with Whisper and review timing.
10. Assemble video, audio, slides, and captions with FFmpeg.
11. Review the claims against machine-readable evidence.
12. Validate codecs, dimensions, audio, captions, secrets, and checksums.
13. Tear down scoped runtime resources and record the result.

Readiness checks must not generate unmeasured traffic. Trace lookup must use an
exact request or trace identity and wait for indexing rather than selecting a
recent unrelated trace.
