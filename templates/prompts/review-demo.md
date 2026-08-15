# Independent demo review

Review this technical demonstration and its evidence package:

- project: `<PROJECT_NAME>`
- production: `<PRODUCTION_FILE>`
- recording: `<VIDEO_FILE>`
- evidence: `<EVIDENCE_DIRECTORY>`

Verify:

- the topology and responsibility boundaries are architecturally accurate;
- the requested behavior is actually demonstrated end to end;
- baseline, state change, and recovery gates are machine-verifiable;
- source, dirty-diff, image, and runtime provenance is complete;
- each trace is correlated to the exact current request;
- narration matches the observed browser state and does not overclaim;
- captions are synchronized, non-overlapping, readable, and technically correct;
- media resolution, codecs, audio, and checksums are valid;
- no secrets, tokens, local paths, private hosts, or credentials are exposed;
- the demo is reproducible from documented commands;
- cleanup is scoped and complete;
- configured or inferred behavior is not presented as directly demonstrated.

Report blocking findings first, then high/medium/low findings, with exact file,
timestamp, request, or trace references. Do not approve a polished recording
when a causal transition is absent.
