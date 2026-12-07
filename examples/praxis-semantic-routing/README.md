# Praxis semantic routing production

Seven intro slides followed by a narrated dashboard walkthrough. The dashboard
is an interactive replay of one previously qualified Kind run. Its controls
compare saved requests. They do not send new traffic.

From the Traffic Theater root:

```bash
npm ci
npm run validate -- examples/praxis-semantic-routing/production.yaml
python3 examples/praxis-semantic-routing/scripts/build-deck.py
node examples/praxis-semantic-routing/scripts/render-slides.mjs
node examples/praxis-semantic-routing/scripts/generate-tts.mjs
```

The last command previews the narration inputs without a network call. When
ready to produce audio, set `OPENAI_API_KEY` in the environment and add
`--generate`. The script writes separate WAV clips and a checksum manifest.
Voice and model can be set with `VOICE_NAME` and `VOICE_MODEL`; use the same
voice across all scenes. Review the audio against the scripts and generate
timed captions from the finished audio before assembly. Keep generated audio,
recordings, and temporary files outside Git.

In the sibling Praxis Tracing checkout, start
`praxis-semantic-routing/scripts/serve.sh`. Then run
`node examples/praxis-semantic-routing/playwright/rehearse.mjs`. Rehearsal
verifies the four scenes without recording. For recording, hold each view
while its corresponding paragraph in `narration/dashboard.txt` plays. The
intro narration files map one-to-one to slide numbers. Rendered slides reserve
space at the bottom for captions. Suggested sequence:

1. Play slides 01–07 with the matching narration.
2. Open the replay dashboard at the Fact lookup view.
3. Select Proof FULL, then Proof latest turn, while retaining the visible
   final user question.
4. Select Streaming proof and point to the separate receipt and event timings.
5. End on the dashboard's recorded-evidence label.

Before recording verify that all three comparison cases and the separate stream
come from the same source-locked run. The comparison shows classifier evidence
and exact backend attribution. It does not establish production authorization,
generation quality, or general multi-turn classification accuracy.

## Offline recording package

After rendering the slides, run `python3 scripts/prepare-offline-audio.py`
and `./scripts/build-intro.sh` from this example directory. FFmpeg with
`flite` and `ffprobe` are required. The intro MP4 contains the seven slides,
spoken narration, and a soft English caption track. In
`generated/offline-narration/`, pair `dashboard.wav` with `dashboard.srt`.
Use `manifest.json` for paragraph timestamps and clip checksums. For the
prepared offline take, use the dashboard paragraph start times in the manifest
and click **Replay request** at the start of each paragraph.

If you choose the optional hosted voice, generate updated timings and captions
from the new audio before using the cue sheet.
