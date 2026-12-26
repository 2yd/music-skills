# Production diagnostics

## Align the arrangement

- Mark clear transients near the start, middle, and end. A constant error suggests an offset. Steady drift suggests a tempo mismatch. Errors limited to particular subdivisions suggest swing, anticipation, or delay. For N quarter notes separated by T seconds, estimate `BPM = 60 * N / T`. Resolve half-time and double-time candidates against snare placement and phrasing.
- Map accents, ghost notes, gaps, fills, and variations between repeats. Separate vocal bleed and reverb tails from note events. Verify the fundamental against neighboring notes and harmonic spacing before trusting the strongest peak.
- Choose a short loop that exposes the problem. Keep enough pre-roll and tail to hear the boundaries. If pitch or duration is unclear, render the part dry. Change one layer at a time so EQ does not mask timing errors.

## Diagnose by symptom

| Symptom | Checks and adjustments |
| --- | --- |
| Kick sounds weak or clicky | Inspect the first 10 ms, the next 10-80 ms, and the low tail separately. Set pitch descent, body decay, and phase before adding noise, saturation, or clipping. Check cancellation and masking with the bass playing. |
| Drums sound mechanical | Compare at least two bars of accent placement, ghost strokes, and open and closed hats. Give ghost notes their own shell, wire noise, and envelope. Use retriggers, short fades, or drum bus gates for chopped breaks. Protect the lead from unintended cuts. |
| Bass lacks weight or definition | Separate the stable mono foundation from the distorted mid and high layers. Check phase near the crossover, recovery after kicks, and whether upper harmonics convey the root on small speakers. Rule out DC offset first. |
| Lead sounds thin or rigid | Compare odd and even harmonics at the attack and sustain. Check pulse width, detuning, filter envelope, glide boundaries, legato, grace notes, and vibrato onset. For intermittent level drops, inspect oscillator phase resets, voice stealing, and sidechain activity. |
| Metallic detail sounds like hiss | Distinguish moving sidebands from fixed resonances. Try FM, ring modulation, or noninteger ratios for moving peaks. Excite modal or comb filters with brief noise for fixed peaks. Set spacing and decay before drive and damping. |
| Mix sounds wide but shallow | Keep a dry center. Adjust early reflections, pre-delay, return filtering, and stereo differences separately. Raise sends at phrase endings or in gaps, then check mono. |
| Transition feels loose | Mark the last full hit, the gap, and the next downbeat. Use existing synth layers for short repeats, pitch bends, filter motion, and tail cuts. Align the silence before adding effects. |

## Select a take

Match loudness and check adjacent phrases. If band averages agree but the sound differs, inspect energy per beat, attack-to-sustain balance, rests, stereo placement, and movement. Compare phrases separately so opposite errors cannot cancel. If the limiter repeatedly flattens drum attacks, adjust envelopes and peaks upstream. Choose headroom for the intended delivery format. Avoid copying clipping, DC offset, or abnormal loudness.
