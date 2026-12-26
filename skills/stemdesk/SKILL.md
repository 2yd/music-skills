---
name: stemdesk
description: Use the StemDesk CLI to work on local music projects. Apply when editing user-provided accompaniment or drops, designing synth patches, composing original sections, resuming sessions, mixing, automating arrangements, comparing takes, or exporting stems. Skip for theory questions and song recommendations.
---

# StemDesk

## Start or resume

- Identify the project, its generator if present, the reference interval, BPM, meter, bar count, and requested deliverables. For analysis alone, leave the project unchanged. Before editing an existing project, render a baseline and isolate the problem.
- Set `STEMDESK_BIN` to the release executable or use `desk` on PATH. Query `check`, specific paths with `get`, and parameters with `describe`. Read source only when the CLI cannot explain the behavior.
- For instrumental work, synthesize sounds by default. Keep reference recordings out of tracks, wavetables, impulse responses, freezes, and deliverables. Use them only for measurement and listening. When editing existing music, work from the material the user provided. Do not reconstruct missing copyrighted passages. Where vocals mask the accompaniment, continue the established backing rhythm or leave space. Avoid doubling the vocal line with a lead. For original music, write new motifs and rhythms.

Set `project` to the local project path.

```sh
D="${STEMDESK_BIN:-desk}"
"$D" check "$project"
"$D" get "$project" bpm
```

`get` reads only explicitly stored fields. Look up defaults with `describe`. Use `show --help` to locate an unfamiliar subtree.

## Produce and verify

1. Align the first clear downbeat and check for drift at the end. Separate pickups and the previous phrase's tail from the target. Compare equal-length windows at corresponding points in each phrase.
2. Establish rhythm, pitch, and rests before refining timbre, space, and transitions. Check each change in solo and in the mix. Consult [Production diagnostics](references/production.md) for specific symptoms.
3. Test one hypothesis per pass. Use `batch-ab` for independent alternatives and `iterate` to apply the selected edit. Match loudness, inspect changes against the same baseline, and check for regressions. See [CLI and local comparison](references/cli.md).
4. Perform one full render. Check duration, tails, clipping, low-end mono compatibility, and warnings. Deliver the editable project and WAV. Include the generator, stems, or offline player when requested. If a generator owns the project, verify that rerunning it reproduces the final settings.

## Keep context small

- Process audio locally. Never send audio to the model as Base64, byte arrays, or data URLs through scripts, shells, or tools. Return key measurements, deltas, and paths. Keep full projects, HTML, waveforms, reports, and schemas out of context.
- Prefer audio attached by the user. If listening is necessary, use native audio input that accepts local files and choose the shortest representative excerpt. Avoid repeated uploads. If no such input is available, provide a local A/B and state that the assessment is measurement-only. Playback alone does not establish that the model heard the audio.
- For work spanning sessions, keep a compact `session.json` in the working directory. Record project and generator paths, revision, reference path and interval, tempo, meter, constraints, selected take, open issues, and next step. Verify paths and revision on resume. Prefer current files over stale notes. Exclude audio, conversation text, and the session file itself from deliverables.
