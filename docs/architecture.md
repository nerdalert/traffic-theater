# Architecture

Traffic Theater keeps the application under test separate from the recording
pipeline:

```text
Application and deployment
  -> live runtime and evidence
Playwright
  -> browser scenes and real interaction
HTML/CSS
  -> editable explanatory slides
Text-to-speech
  -> narration audio
Whisper
  -> transcription and caption timing
FFmpeg
  -> final media
Validation
  -> media, evidence, and checksum gates
```

The toolkit does not decide whether an application behavior is correct. Each
production defines that contract and its evidence gates. The recorder must stop
when the requested story contradicts the deployed behavior.
