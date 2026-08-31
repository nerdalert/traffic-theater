# Grid cloud-burst v2.1 narration timeline

Source: `source/grid-burst-v2.1.mp4`

Verified source duration: `00:03:33.233` at 1920x1080, 30 fps.

The final live-demo audio must be exactly 213.233 seconds. Use the cue windows
below rather than stretching one continuous TTS track. A cue may finish early;
preserve the remaining silence in that window. Never allow speech to cross into
the next cue's visible action.

| Source time | Visible action | Narration purpose |
|---|---|---|
| 00:00-00:04 | Request intelligence overview | Introduce live evidence and two consumer gateways. |
| 00:04-00:12 | Scroll into the topology | Explain local pairs, regional provider gateways, Azure and OpenAI overflow routes. |
| 00:12-00:35 | Application cards, request rows, rolling-window plots | Explain three independent sliding-window quotas, fixed reservation, reconciliation, and shared Valkey state. |
| 00:35-00:44 | Request history and topology return | Explain row-level consumer, admission, provider gateway, and exact backend attribution. |
| 00:44-01:22 | Local vLLM backends are progressively disabled | Explain site-local survivor behavior, then cross-site Grid failover. Traffic continues from the accepted overlay while health changes converge. |
| 01:22-02:20 | Requests continue; external routes appear; providers are restored | Explain final-group multi-cloud overflow and provider-specific attribution. Explicitly state that the visible Azure HTTP 429 is returned by Azure, not by the Praxis quota layer. Contrast it with a Praxis quota denial, which has no provider hop. Explain soft quota and rolling expiry while waiting for transitions. |
| 02:20-02:35 | Metrics reset and topology returns healthy | Explain recovery and local providers rejoining after a new overlay is accepted. |
| 02:35-03:05 | Queue pressure is applied; topology and request rows show cloud routes | Explain runtime queue-signal update, admission changing to `existing_only`, smooth serving from the old accepted overlay during convergence, then Azure/OpenAI selection for new requests. Grid is not on the request hot path. |
| 03:05-03:20 | Pressure clears and local request rows return | Explain hysteresis/recovery and continuity of the same sliding-window ledger across route changes. |
| 03:20-03:33.233 | Request explorer and trace/provider evidence | Close the live portion with request-level path evidence and trace inspection. Do not speak the final presentation closing sentence here; that belongs on the outro slide. |

Required interpretation of HTTP 429:

- `quota denied`, `no provider hop`: a Praxis quota decision before routing.
- Azure route/provider attribution followed by HTTP 429: Azure's upstream service
  rate limit. Do not describe it as Praxis enforcement or as a routing failure.

Audio boundaries:

- The presentation begins with one second of silence before title narration.
- The live recording itself begins without an additional lead-in.
- The outro ends with: "This concludes our demonstration of Grid regional
  failover, multi-cloud overflow, pressure-aware routing, and distributed token
  governance."
- Preserve at least one full second of silence after that sentence.
