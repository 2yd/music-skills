---
name: stemdesk
description: Use the StemDesk CLI to work on local music projects. Apply when editing user-provided accompaniment or drops, designing synth patches, composing original sections, resuming sessions, mixing, automating arrangements, comparing takes, or exporting stems. Skip for theory questions and song recommendations.
---

# StemDesk

## Start or resume

- Identify the project, its generator if present, the reference interval, BPM, meter, bar count, and requested deliverables. For analysis alone, leave the project unchanged. Before editing an existing project, render a baseline and isolate the problem.
- Set `STEMDESK_BIN` to the release executable or use `desk` on PATH. Query `check`, specific paths with `get`, and parameters with `list` / `describe` (`drum_rack`, `subgraphs`, modular nodes, and built-in FX). Read source only when the CLI cannot explain the behavior.
- For instrumental work, synthesize sounds by default. Keep reference recordings out of tracks, wavetables, impulse responses, freezes, and deliverables. Use them only for measurement and listening. Never approximate a reference by dumping frame-by-frame STFT/FFT spectral peaks or residual noise envelopes into dense short notes ("Black MIDI" / additive resynthesis, such as frequency-band sine clouds with frame-level microtonal detuning or per-frame noise pulses): every track must represent a coherent, editable, playable instrument or drum part whose timbre comes from synthesis and FX, and must make musical sense when soloed. When editing existing music, work from the material the user provided. Do not reconstruct missing copyrighted passages. Where vocals mask the accompaniment, continue the established backing rhythm or leave space. Avoid doubling the vocal line with a lead. For original music, write new motifs and rhythms.

Resolve bundled files relative to this SKILL.md. Run commands from the task workspace. Set `project` to the local project path. If `desk` is missing, check for a release build in the trusted StemDesk checkout identified by the task. Otherwise report the missing [StemDesk CLI](https://github.com/2yd/StemDesk). Do not guess a checkout location. The examples use POSIX shell syntax. On other platforms pass each argument separately, preserving spaces.

```sh
D="${STEMDESK_BIN:-desk}"
"$D" check "$project"
"$D" get "$project" bpm
```

`get` reads only explicitly stored fields. Look up defaults with `describe`. Use `show --help` to locate an unfamiliar subtree.

## Produce and verify

1. Align the first clear downbeat and check for drift at the end. Separate pickups and the previous phrase's tail from the target. Compare equal-length windows at corresponding points in each phrase.
2. Establish rhythm, pitch, and rests before refining timbre, space, and transitions. Check each change in solo and in the mix. For deeper timbre, dynamics, or reference-matching decisions, pair with `music-production` if available, then map changes to StemDesk using [Production diagnostics](references/production.md).
3. Test one hypothesis per pass. Use `batch-ab` for independent alternatives and `iterate` to apply the selected edit. Match loudness, inspect changes against the same baseline, and check for regressions. See [CLI and local comparison](references/cli.md).
4. Perform one full render. Check duration, tails, clipping, low-end mono compatibility, and warnings. Deliver the editable project and WAV. Include the generator, stems, or offline player when requested. If a generator owns the project, verify that rerunning it reproduces the final settings.

## Keep context small

- Process audio locally. Use attached audio or native audio input for listening. For local files, prefer short relevant excerpts via `nodeRepl.emitAudio` when available. Base64, byte arrays, and data URLs are allowed inside the tool to construct native audio. Return only the audio block for the clip. Never paste or print the payload into prompts, tool-call text, stdout, logs, errors, or text results. Return key measurements, deltas, and paths. Keep full projects, HTML, waveforms, reports, and schemas out of context.
- Avoid repeated uploads. If native listening is unavailable, provide a local A/B and state that the assessment is measurement-only. Playback alone does not establish that the model heard the audio.
- For work spanning sessions, keep a compact `session.json` in the working directory. Record project and generator paths, revision, reference path and interval, tempo, meter, constraints, selected take, open issues, and next step. Store paths relative to the workspace where possible. Rebind external assets on a new host. Verify paths and revision on resume. Prefer current files over stale notes. Exclude audio, conversation text, and the session file itself from deliverables.
