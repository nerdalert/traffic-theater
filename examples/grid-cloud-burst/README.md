# Grid cloud-burst — narrated recording

This example assembles one presentation from professional intro cards, the recorded
live demo, and an outro card. It demonstrates local-first routing, token governance,
queue-pressure admission, external burst routing, and recovery.

The recording uses a Kubernetes deployment with multiple consumer gateways, local
inference-simulation providers, a shared token ledger, and an external-provider
fallback path. The narration avoids vendor-specific names and describes only the
routing and quota behavior visible in the recording.

## Presentation flow

1. **Architecture card** — Praxis Grid Intelligent Overflow Routing and the separation
   between the control plane and the fast request path.
2. **Reactive burst card** — rebalance local capacity before using external capacity.
3. **Independent policies card** — separate admission, grouping, placement, burst
   amount, and overflow destination.
4. **Resilient failover card** — backend, site, and multi-cloud provider progression.
5. **Soft token limits card** — distributed quota governance independent from routing.
6. **Demonstration scope card** — the capabilities and evidence shown next.
7. **Live recording** — the supplied `grid-burst-v2.1.mp4`, with narration aligned
   to the visible UI sequence.
8. **Outro card** — the completed control-plane/data-plane story and the no-hot-path
   control-plane property.

The presentation has a one-second silent lead-in and one-second silent tail. The
generated narration is rendered with the `tts-1-hd` speech model and `alloy` voice.

## Architecture shown

```text
Kubernetes provider health and metrics
                |
                v
          Grid control plane
  discover -> observe -> admit -> group
       -> place -> burst -> publish
                |
                v
       versioned routing snapshot
                |
                v
        request gateway
 authenticate -> token policy -> snapshot
       -> affinity -> local selection
                |
                v
        selected provider gateway
                |
                v
          inference backend
```

Grid computes policy asynchronously. The gateway uses an accepted immutable snapshot
on the request path. There is no request-time call to Grid, Kubernetes, metrics
systems, or inference schedulers.

The policy layers remain separate:

```text
hard constraints
  -> admission
  -> grouping and locality
  -> local placement weights
  -> burst amount
  -> external-provider distribution
  -> local request selection
```

Token governance is independent from routing. The shared ledger follows the
principal and logical service across consumer gateways and provider changes. Soft
allocation can report over-allocation while allowing a request to complete; hard
enforcement remains a separate policy choice.

## Build the presentation

From this example directory:

```bash
./scripts/render-slides.sh
./scripts/generate-audio.sh
./scripts/assemble-presentation.sh
```

The scripts require `ffmpeg`, a Chromium-compatible browser for rendering cards,
and `OPENAI_API_KEY` in the environment. The key is used only by the local
audio-generation
script and is never written to the repository.

The final artifact is written to `output/grid-cloud-burst-narrated.mp4`.

For a reusable starting point, see [prompts/create-demo.md](prompts/create-demo.md).

Generated media is ignored by the repository's media rules. The source recording
must be supplied at `source/grid-burst-v2.1.mp4` before running the assembly scripts.

## Source recording

The source recording is kept at `source/grid-burst-v2.1.mp4`. It is intentionally
treated as the live-demo segment; the assembly script does not alter its content.

The source is 213.233 seconds. Live narration must follow the bounded cue windows
in [narration/live-demo-timeline.md](narration/live-demo-timeline.md). This includes
an explicit distinction between a Praxis quota denial, which has no provider hop,
and the Azure-attributed HTTP 429 in the recording, which is an upstream Azure
service rate limit.

## Validation

The assembly script checks the source duration, card dimensions, audio presence,
final
duration, and the one-second silent lead-in/tail. Review the final video for narration
alignment before publishing the example.

The current local validation passed:

- Playwright rendered and reviewed all five cards and ten timestamps in the final
  video at 1920×1080.
- Source recording duration target: 213.233 seconds.
- Live narration is assembled from timestamped cues and must not cross visible
  action boundaries.
- The final file contains H.264 video and stereo AAC audio.
- The measured lead-in silence is approximately one second and the outro tail is
  approximately one second or longer.

The slide copy is preserved in [slides/deck-text.md](slides/deck-text.md), so the
spoken explanation and the visible bullet cards can be reviewed together.
