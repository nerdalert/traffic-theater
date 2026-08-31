# Implementation task: Grid regional failover and multi-cloud burst video v2.1

Produce the final narrated presentation for the existing Grid cloud-burst demo.
This is a media, documentation, and packaging task. Do not change routing,
quota, Grid, Praxis, cloud-provider, or live-cluster behavior to make the video
easier to narrate.

## Workspaces

| Component | Branch | Path |
|---|---|---|
| Traffic Theater | `feat/reusable-recording-toolkit` | `/home/ubuntu/praxxis/ai-grid/prs/cloud-burst-v1-poc/traffic-theater` |
| Experimental demo | `grid-cloud-burst` | `/home/ubuntu/praxxis/ai-grid/prs/cloud-burst-v1-poc/experimental` |
| Tracing UI | `burst-routing-v1` | `/home/ubuntu/praxxis/ai-grid/prs/multi-quota-odin-thor-loki/praxis-tracing` |
| Praxis AI | `burst-routing-v1-running` | `/home/ubuntu/praxxis/ai-grid/prs/cloud-burst-v1-poc/ai` |
| Grid | `burst-routing-v1-running` | `/home/ubuntu/praxxis/ai-grid/prs/cloud-burst-v1-poc/grid` |
| Praxis core | `burst-routing-v1` | `/home/ubuntu/praxxis/ai-grid/prs/cloud-burst-v1-poc/praxis` |

Source recording:

`/home/ubuntu/praxxis/ai-grid/ai-files/grid-burst-v2.1.mp4`

OpenAI key file:

`/home/ubuntu/rhoai/oai-key`

Never print, commit, log, or copy the key into an artifact.

## Authoritative production material

Start with:

- `examples/grid-cloud-burst/production.yaml`
- `examples/grid-cloud-burst/slides/deck-text.md`
- `examples/grid-cloud-burst/narration/live-demo-timeline.md`
- `examples/grid-cloud-burst/narration/*.txt`
- `examples/grid-cloud-burst/slides/*.html`
- `examples/grid-cloud-burst/scripts/*.sh`

The current working tree contains intentional, uncommitted preparation for v2.1.
Review and preserve it. Do not reset, stash, or overwrite it.

## Required presentation

Render a professional 1920x1080 deck followed by the supplied live recording and
an outro. Keep the existing restrained visual language, but ensure typography,
spacing, topology lines, and card alignment are presentation quality.

Required slide order:

1. Architecture and control-plane/request-path separation.
2. Pressure-aware local-first overflow.
3. Independent admission, grouping, placement, and overflow policies.
4. Resilient failover and multi-cloud overflow.
5. Sliding-window soft token governance.
6. A concise "what this demonstration shows" slide immediately before the live
   recording. Add this slide if it is not yet present. Cover local balancing,
   single-backend failover, site fallback, Azure/OpenAI overflow, queue-pressure
   admission, recovery, shared sliding windows, soft allocations, and exact
   provider attribution. Do not call these capabilities "new" and do not list
   missing features.
7. The 213.233-second live recording.
8. A results/outro slide.

The topology slide must make the progression visually obvious:

`two consumer gateways -> east/west provider sites -> four local backends -> Azure/OpenAI external group`

Do not use ASCII topology. Use polished HTML/CSS cards and connectors.

## Exact live timing

Treat `narration/live-demo-timeline.md` as a hard synchronization contract. The
live audio must be exactly 213.233 seconds and aligned to those source-relative
windows. Do not generate one long narration file and stretch it across the
recording. Split the live script into cue files, synthesize each independently,
and place each cue at its specified start time. Shorten wording or adjust the
TTS speed within a conservative range when a cue exceeds its window; never let
speech spill into the next visible action.

Use OpenAI `tts-1-hd`, voice `alloy`, WAV output. Keep speech natural and calm.
Use the API key only from `/home/ubuntu/rhoai/oai-key`. Record audio durations and
cue placement in a machine-readable manifest.

The final presentation must have:

- exactly one second of silence before the first spoken word;
- no artificial silence at the start of the live recording;
- the final spoken sentence exactly:
  "This concludes our demonstration of Grid regional failover, multi-cloud
  overflow, pressure-aware routing, and distributed token governance.";
- at least one full second of silence after that sentence.

## Required technical interpretation

Narration must clearly distinguish responsibilities:

- Grid observes health and pressure, computes admission/locality/group policy,
  and publishes versioned overlays.
- Praxis gateways select and forward from the accepted local snapshot.
- Grid is not on the request hot path and does not enforce token quota.
- Praxis AI applies reservation and reconciliation; Valkey shares sliding-window
  state across gateway processes.
- Soft allocation can remain served while visibly over allocation.
- A failed backend is withdrawn; a pressured healthy backend becomes restricted
  for new work. These are different transitions.
- Local failover order is site-local survivor, healthy remote Grid site, then
  the external provider group.
- Azure OpenAI and OpenAI are separate external routes in the same overflow group.

The recording contains an Azure-attributed HTTP 429. Explicitly say this is an
upstream Azure service rate limit, not Praxis quota enforcement. A Praxis quota
denial ends before provider routing and has no provider hop. Do not blur these
two 429 sources.

Continue useful explanation during visible waits. Discuss accepted-snapshot
continuity, health convergence, pressure admission, sliding-window expiry,
reservation reconciliation, and provider attribution. Do not invent cost,
token-type, or trace evidence that the UI does not show.

## Assembly implementation

1. Copy the source recording to the ignored path
   `examples/grid-cloud-burst/source/grid-burst-v2.1.mp4` without modifying the
   original file.
2. Update the assembly pipeline to support timestamped live cue placement using
   FFmpeg `adelay`/`amix` or an equivalent deterministic method.
3. Keep slide narration independent so slide durations follow their audio.
4. Render every slide with Playwright at exactly 1920x1080.
5. Assemble H.264 video and stereo AAC audio at 30 fps.
6. Generate SRT captions from the final approved narration and cue timings. The
   SRT must match the audible words and contain no caption during the required
   leading/trailing silence.
7. Preserve source/video/audio durations, SHA-256 digests, TTS model/voice/speed,
   and cue timings in the evidence manifest.

## Experimental demo packaging

Update only the cloud-burst demo under:

`/home/ubuntu/praxxis/ai-grid/prs/cloud-burst-v1-poc/experimental/demos/grid-cloud-burst`

The README should replace the previous video reference once the v2.1 attachment
URL is available. Until then, use a clearly marked placeholder and do not delete
the existing published URL. Update its summary, capability table, topology,
failure order, pressure behavior, Azure/OpenAI provider group, Azure 429 note,
sliding-window/soft-quota explanation, and reproducibility instructions.

Confirm the checked-in manifests cover:

- two consumer gateways;
- east and west provider gateways;
- four local llm-d inference simulators;
- Azure east/west provider routes;
- OpenAI east/west provider routes;
- shared Valkey quota state;
- provider health and queue metrics;
- optional OTel/Jaeger components;
- required Secrets as references only, never values;
- immutable or explicitly overridden images.

Do not fabricate a single all-in-one manifest if the demo intentionally uses an
ordered manifest set. Document the apply order and branch/image provenance.

Review the six listed development branches and report which commits/images the
README must reference. Do not rebase, force-push, or modify AI/Grid/Praxis code
for a media task. If a branch is dirty, preserve it and report the state.

## Validation

Run the Traffic Theater tests and media validators. Then use Playwright and
FFmpeg/ffprobe to verify:

- every slide is 1920x1080 and free from overflow or clipped text;
- the added failover/multi-cloud and capability-summary slides are readable;
- source duration is exactly 213.233 seconds within container precision;
- every live narration cue begins and ends inside its assigned window;
- the Azure 429 explanation overlaps the visible Azure/provider-error portion;
- narration describes local failover while backends visibly withdraw;
- narration describes pressure only when pressure is being applied/observed;
- final A/V is synchronized and contains no abrupt cuts;
- one-second opening silence and at least one-second closing silence exist;
- the closing sentence is audible and complete;
- SRT timing matches the final audio;
- no API key or credential appears in files, logs, captions, metadata, or Git diff.

Capture screenshots for every slide and at least one frame from each live cue
window. Review them visually. Stop and correct any mismatch; do not merely note
it.

## Final report

Report files changed, generated artifact paths, exact durations, cue manifest,
TTS settings, validation results, branch/image provenance, README changes, and
remaining publication steps. Do not commit or push until the completed video,
slides, audio, captions, manifests, and README diff have been reviewed.
