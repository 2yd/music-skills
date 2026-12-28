# Production diagnostics

## Align the arrangement

- Mark clear transients near the start, middle, and end. A constant error suggests an offset. Steady drift suggests a tempo mismatch. Errors limited to particular subdivisions suggest swing, anticipation, or delay. For N quarter notes separated by T seconds, estimate `BPM = 60 * N / T`. Resolve half-time and double-time candidates against snare placement and phrasing.
- Map accents, ghost notes, gaps, fills, and variations between repeats. Separate vocal bleed and reverb tails from note events. Verify the fundamental against neighboring notes and harmonic spacing before trusting the strongest peak.
- Choose a short loop that exposes the problem. Keep enough pre-roll and tail to hear the boundaries. If pitch or duration is unclear, render the part dry. Change one layer at a time so EQ does not mask timing errors.

## Diagnose by symptom

| Symptom | Checks and adjustments |
| --- | --- |
| Kick sounds weak or clicky | Inspect the first 10 ms, the next 10-80 ms, and the low tail separately. Set pitch envelope descent, body decay, and `osc.retrigger: true` before adding noise, `saturate`, `transient` shaper, or oversampled `clipper`. Check cancellation and masking with the bass playing. |
| Drums sound mechanical | Compare at least two bars of accent placement, ghost strokes, and open and closed hats. Build multi-pad kits in `drum_rack` with `choke_group` / `choke_fade_ms` on hats and route `velocity` nodes to filter cutoff, noise level, or decay. Protect the lead from unintended cuts. |
| Bass lacks weight or definition | Separate the stable mono foundation from distorted mid and high layers (`split_drive` or `multiband_drive`). Use `duck` sidechain recovery after kicks, `ott` / `clipper` for upper-harmonic density on small speakers, and verify `sub_mono_safe` plus DC offset. |
| Lead sounds thin or rigid | Compare odd and even harmonics at attack and sustain. Try `super_saw` or `super_pulse` (`pulse_width`), `osc.sync_in` hard sync, `key_track` and `velocity` modulation, per-note `"slide": true` with `"slide_only": true`, and `chorus` / `phaser` / `ott`. For intermittent level drops, inspect `retrigger`, voice stealing, and sidechain activity. |
| Metallic detail sounds like hiss | Distinguish moving sidebands from fixed resonances. Try `fm_osc`, `osc.sync_in`, `phaser`, or `bitcrush` for moving peaks. Excite `modal_bank` or `comb` with brief noise for fixed resonances. Set spacing and decay before drive and damping. |
| Mix sounds wide but shallow | Keep a dry center (`image` / `width` with mono low end). Adjust `room` (`fdn`/`conv`) early tail, pre-delay, return filtering, `chorus`, and `delay` sends separately. Raise sends at phrase endings or in gaps, then check mono. |
| Transition feels loose | Mark the last full hit, the gap, and the next downbeat. Use existing synth layers for short repeats, pitch bends, filter motion, and tail cuts. Align the silence before adding effects. |
| Synth graph gets repetitive or bloated | Extract reusable oscillator/filter/saturation blocks into top-level `subgraphs` and instantiate them across `modular` tracks and `drum_rack` pads with `$input` and `$param` bindings. |

## Choose what drives a change

Choose the control by what should trigger the change. A note envelope follows an attack, timeline automation follows the arrangement, and a sidechain responds to another signal. Test a passage where the two candidate triggers diverge, such as a missing or displaced hit. Check retrigger behavior on overlapping notes.

## Select a take

Match loudness and check adjacent phrases. If band averages agree but the sound differs, inspect energy per beat, attack-to-sustain balance, rests, stereo placement, and movement. Compare phrases separately so opposite errors cannot cancel. If the limiter repeatedly flattens drum attacks, adjust envelopes and peaks upstream. Choose headroom for the intended delivery format. Avoid copying clipping, DC offset, or abnormal loudness.

In StemDesk `stack` implementations that draw oscillator phase per note from a shared seeded sequence, changing earlier note counts can alter later waveforms. Compare events and settings separately from the rendered waveform, then listen at the edit boundaries.
