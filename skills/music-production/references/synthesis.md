# Source and patch design

Decide what the listener should follow through the phrase. A stable pitch with a changing surface and a moving pitch with a stable surface call for different controls. If a usable patch exists, keep its current behavior available for comparison.

## Identify the motion

Compare the beginning, sustain, and release of a note. Then inspect a different pitch or velocity. In a full mix, a spectral peak may belong to another part. Use a more exposed occurrence before attributing it to the patch.

| Observation | Discriminating check | Design option if supported |
| --- | --- | --- |
| Brightness follows note height | Track peak frequencies relative to the fundamental across notes. Compare with a fixed filter bypassed. | For a stable harmonic pattern, explore oscillator shape, pulse width, or key tracking. For a fixed spectral envelope, shape the filter separately. |
| Metallic components move with pitch | Compare peak spacing in Hz and in ratios to the played pitch. Check whether the peaks remain after the attack. | For proportional motion, try a ratio-based modulator. For fixed ringing after a burst, try a short excitation into tuned resonances. |
| Some retriggers sound hollow | Repeat the same note with constant velocity. Check layers separately and summed, then compare overlapping and detached notes. | Address phase relationships only if the loss occurs on summing. If it persists in solo, inspect voice allocation, envelopes, and modulation. |
| The sound changes on connected notes | Compare detached and overlapping versions with the same pitch and duration. | Link glide or envelope retriggering to the playing mode if the distinction matters. |
| Bright patch sounds thin, plastic, or harsh | Bypass distortion/bit-reduction and static upper EQ separately at matched level; compare note attack vs sustain and solo vs stacked layers. | Separate harmonic density (oversampled saturation or complementary upper layers) from resonant spikes, aliasing, or redundant unison fighting in the same band. |

A spectrum rarely identifies a particular synthesizer or algorithm. Offer a way to produce the behavior without claiming the source used it.

## Shape a playable control

For an evolving edge, hold pitch and level steady while varying one source of complexity. In FM, test modulation depth before changing ratios. In a resonator patch, shorten the excitation to hear the decay independently. For drive, compensate output level and check whether the attack disappears as the sustain thickens.

Map the useful range to a performance control. Try a quiet note, a loud note, a repeated note, and a register change when relevant. Keep instability that serves the phrase. Remove a layer if bypassing it leaves the intended character intact and improves control.
