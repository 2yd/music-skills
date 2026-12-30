---
name: music-production
description: Use for creative or technical decisions about sound design, arrangement, mixing, mastering, or the audible differences between takes. Applies across DAWs. Skip for transcription alone, file conversion, routine rendering, or CLI operation without a production decision.
---

# Music production

Work in the user's existing tools. Follow the requested scope. A critique calls for findings. A specified edit calls for that edit. A creative brief allows choices within its constraints. A request for advice grants no permission to change files.

## Start with the material

Identify the intended effect, where it matters, and what should survive the change. Use the user's descriptions as goals. Treat proposed causes as hypotheses. Do not rank takes by version name, genre label, or a previous verdict.

For an existing passage, identify a specific observation in the material before consulting a guide. Locate it in time or in the signal path. Distinguish what was heard, what was measured, and what remains uncertain. If evidence is missing, offer a conditional test or a creative proposal. Never claim a listening result from measurements alone.

## Make a decision

- **For a diagnosis**, consider a plausible competing explanation when the cause is unclear. Choose a reversible check whose outcomes would lead to different actions. If the prediction fails, drop the unsupported explanation. Check whether the same evidence would support the decision with the labels reversed.
- **For a new sound or arrangement**, choose a musical role and a perceptible gesture. Build a playable first version. Judge it in the phrase where it has to work. Preserve intentional irregularities and any qualities the user wants to keep.
- **For a comparison**, include the original as a valid outcome. Control playback level and musical context. Check another passage when the change affects more than the test excerpt. If a change helps one goal at another's expense, state that tradeoff.

Keep simple requests simple. Stop when the requested effect holds, further changes lack evidence, or the remaining choice is a matter of taste. When macroscopic averages match a reference but an audible texture or groove gap remains, inspect finer exposed evidence—onset shapes, micro-gaps, soloed harmonics, or transitions—before concluding there is nothing left to fix. Report the decision, the most relevant evidence, and any unverified limitation.

## Optional references

Read only the guide that helps with the current decision. Open another only if the evidence points elsewhere. Examples are possible tests, never default settings or mandatory processing chains.

- [Source and patch design](references/synthesis.md) — oscillator timbre, harmonic harshness, saturation, and playable controls.
- [Kick and bass interaction](references/kick-and-bass.md) — low-end phase collisions, tail handoffs, and small-speaker translation.
- [Attacks, releases, and groove](references/transient-design.md) — onset timing vs tone, micro-gaps, and repeated-hit feel.
- [Depth, movement, and stereo](references/spatial-design.md) — distance cues, reverb blur, mono collapse, and send vs return cuts.
- [Balance, masking, and dynamics](references/mixing.md) — level hierarchy, spectral vs timing overlap, and bus/master compression.
- [Arrangement and automation](references/arrangement.md) — section contrast, drop arrivals, fills, and gain/filter moves.
- [Mastering and delivery](references/mastering.md) — finding the limiting stage, headroom, and final file verification.
- [Reference comparison](references/reference-matching.md) — level-matched comparisons and diagnosing mismatches beyond band averages.
- [Style conventions](references/style.md) — only when the user asks about a style or its conventions.

Process audio locally. Keep full reports and session data local. Use attached audio or native audio input for listening. For local files, prefer short relevant excerpts via `nodeRepl.emitAudio` when available. Base64, byte arrays, and data URLs are allowed inside the tool to construct native audio. Return only the audio block for the clip. Never paste or print the payload into prompts, tool-call text, stdout, logs, errors, or text results. Keep any working notes specific to the current project.
