# Grid × Dynamo Frontend signals

This reusable package describes six introduction slides, a recorded UI
walkthrough, and an exit slide for the Dynamo Frontend signal-routing
dashboard. The canonical dashboard and editable media sources live in
[`nerdalert/praxis-tracing/grid-dynamo-signals`](https://github.com/nerdalert/praxis-tracing/tree/main/grid-dynamo-signals).

The [video](https://github.com/user-attachments/assets/932431ef-2f57-455e-b847-c6785fc46784)
starts with all three pools ready and idle. It samples requests across Pool A,
Pool B, and the remote pool, applies direct Mocker pressure to Pool B and the
remote pool, and shows new Gateway requests favoring unpressured Pool A after
Grid receives fresh Frontend active-request metrics. After pressure stops, a
final sample reaches all three pools again. The observed shift does not imply
equal traffic share.

## Evidence status

The supplied UI recording is historical. Its run badge is
`20261108T214611Z`; its LIVE badges describe that capture time only. The saved
qualification used Grid commit
`0fc905dfae058e5c54ddebdc384e345fbfecc1a4`, source-state SHA-256
`c7bc7a45c371ea7503dda53ef39cee65700d359921f3f9dbafaed9840ff91df2`, and the
Dynamo planner image digest recorded in `evidence-manifest.json`. This package
does not claim a current deployment or qualify the newer source.

The recording shows Pool B and the Remote Pool at the configured comparison
reference, an observed Site Gateway request sample, recovery, and its final
attributed responses. It does not prove GPU performance, model quality,
weighted-share precision, or live SWIM behavior. The four-request comparison
reference is not a queue limit or measured capacity. Pressure is started by a
presenter from a pool card; the Playwright rehearsal below is read-only.

## Rehearse a fresh environment

With the current dashboard provisioned and ready at `DEMO_URL` (default
`http://127.0.0.1:4177`), install Traffic Theater's dependencies and run its
read-only Playwright gate:

```bash
npm ci
DEMO_URL=http://127.0.0.1:4177 \
  ./scripts/rehearse.sh examples/grid-dynamo-signals
```

The gate checks the three pool cards, the two-row Hub candidate view, and the
three-row Site Gateway candidate view. It takes a local baseline screenshot
and does not generate pressure or requests. It is a layout/readiness check, not
the full routing qualification. Use the dashboard's presenter runbook for
manual pressure and request actions; preserve the resulting fresh evidence
before making live claims.

## Reuse the media contract

`production.yaml` declares the editable slide deck, UI walkthrough, exit
slide, and narration sources. The historical screen recording is deliberately
omitted from Git; supply a
recording you are authorized to use at `source/grid-dynamo-v1.mp4` before
assembling a video. Do not treat the historical manifest as evidence for that
new recording. Keep generated media local until it has been reviewed.

The current local preview uses AI-generated speech and word-timed captions.
Its MP4 and raw recorded UI remain outside both source repositories. The
caption transcription model and its support horizon are documented in the
Praxis Tracing source package.
