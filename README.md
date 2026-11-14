# Traffic Theater

Traffic Theater is an evidence-first toolkit for creating narrated technical
demonstrations from live browser interactions. It combines Playwright, editable
HTML/CSS slides, text-to-speech narration, Whisper transcription, FFmpeg
assembly, and machine-readable evidence validation.

The central rule is simple: rehearse the complete causal story before
recording. A polished video never substitutes for missing runtime evidence.

## Workflow

```text
Define proof contract
  -> rehearse live behavior
  -> capture Playwright browser scenes
  -> insert HTML slides
  -> generate narration audio
  -> transcribe narration with Whisper
  -> assemble and caption with FFmpeg
  -> validate media, evidence, and checksums
```

Rehearsal proves that the requested narrative matches the deployed algorithm.
Recording captures the browser only after those gates pass. Assembly combines
the live WebM, audio, slides, and captions. Validation checks both the media
file and the claims it presents.

## Prerequisites

- Node.js 20 or newer and npm;
- Playwright and a matching Chromium installation;
- FFmpeg and ffprobe;
- an OpenAI API key only when generating new narration or transcription;
- the application, tracing UI, and deployment assets for the chosen example.

Run the local checks with:

```bash
npm ci
./scripts/doctor.sh
npm test
```

## Quick start

Copy the production template, configure the application-specific URLs and
proof gates, then run the phases explicitly:

```bash
cp -R templates/production examples/my-demo
$EDITOR examples/my-demo/production.yaml
./scripts/rehearse.sh examples/my-demo
./scripts/record.sh examples/my-demo
./scripts/generate-narration.sh examples/my-demo
./scripts/generate-captions.sh examples/my-demo
./scripts/assemble.sh examples/my-demo
./scripts/validate-media.sh examples/my-demo
./scripts/checksums.sh examples/my-demo
```

The scripts fail when a production file is missing or when a required evidence
gate is not present. They do not create traffic until the example's own
rehearsal script says the environment is ready.

## Configuration and structure

See [docs/architecture.md](docs/architecture.md) and
[docs/production-workflow.md](docs/production-workflow.md). A production file
declares the browser, scenes, narration, evidence gates, output format, and
redaction rules. Example-specific orchestration stays inside its example;
shared helpers receive configuration rather than product-specific constants.

## Narration, captions, and media

Text-to-speech generates narration audio. Whisper transcribes that narration
and supplies synchronized caption timing; Whisper is not the voice generator.
The pipeline preserves the narration source, transcription output, terminology
corrections, and final SRT. FFmpeg assembles H.264 video and AAC audio, with a
caption-safe lower third reserved by the slide templates.

Use `OPENAI_API_KEY`, `VOICE_MODEL`, `VOICE_NAME`, `WHISPER_MODEL`,
`BROWSER_CHANNEL`, `FFMPEG_PATH`, and `OUTPUT_DIR` as environment configuration.
Prerecorded audio and captions are also supported, so the OpenAI API is not a
mandatory dependency for reviewing or assembling an existing production.

### Amazon Polly narration

Amazon Polly can be used as an alternative voice generator. For example,
Polly's male `Stephen` voice is available as an `en-US` neural voice:

```bash
aws polly synthesize-speech \
  --voice-id Stephen \
  --engine neural \
  --output-format mp3 \
  --text file://examples/my-demo/narration/narration.txt \
  examples/my-demo/narration/polly.mp3

ffmpeg -y -i examples/my-demo/narration/polly.mp3 \
  -ar 44100 -ac 1 examples/my-demo/narration/narration.wav
```

Use the resulting `narration.wav` with the normal caption and assembly steps.
Polly has per-request text limits, so split long narration at scene or
paragraph boundaries, synthesize each part, and concatenate the audio before
running Whisper. Keep the narration text unchanged when replacing a voice so
the existing proof language and reviewable source remain stable. The AWS CLI
uses the host's configured AWS credentials; do not place credentials in an
example or repository file.

## Evidence and provenance

Every example separates directly demonstrated behavior from configured
behavior, inference, and limitations. Record source revisions, dirty-diff
hashes, image IDs or digests, commands, runtime configuration, request IDs,
trace IDs, failed attempts, and teardown status. Never place tokens, kubeconfigs,
private certificates, authorization headers, or local absolute paths in the
repository.

See [docs/evidence-and-provenance.md](docs/evidence-and-provenance.md) and
[docs/troubleshooting.md](docs/troubleshooting.md).

## Creating a new demo with an AI coding agent

Start with [templates/prompts/create-demo-task.md](templates/prompts/create-demo-task.md).
It asks the agent to inspect the real deployment, establish hard proof gates,
rehearse before recording, correlate exact traces, preserve failed attempts,
and report overclaims. Use
[templates/prompts/review-demo.md](templates/prompts/review-demo.md) for an
independent review before publication.

## Examples

These examples are product-specific reference packages. They contain reusable
recording patterns and sanitized source assets, not private runtime artifacts:

- [Weighted provider distribution](examples/weighted-provider-distribution/)
  — statistical weighted selection with a declared sample and tolerance.
- [llm-d pool routing flip](examples/llmd-pool-routing-flip/)
  — pressure, metric observation, rank change, overlay reload, and route
  migration.
- [GLB ingress consistent hash](examples/glb-ingress-consistent-hash/)
  — session-keyed ingress placement, withdrawal remapping, recovery, and exact
  Jaeger correlation.
- [Grid × Dynamo Frontend signals](examples/grid-dynamo-signals/)
  — an editable five-slide introduction, historical UI narration, and a
  read-only Playwright scope check.

The examples were developed against the [Praxis Grid research spike](https://github.com/praxis-proxy/grid/issues/31).

The following is an example output from this technique:

https://github.com/user-attachments/assets/ab6b3166-7ddc-4b4f-999e-b4fbeede8c7c


