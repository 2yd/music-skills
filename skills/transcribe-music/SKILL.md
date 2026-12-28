---
name: transcribe-music
description: Transcribe and verify music from user-provided recordings, local audio files, or stems. Use for tempo and beat mapping, melody, bass, inner voices, chords, drums, pitch bends, MIDI correction, numbered notation, staff notation, and per-part note tables. Skip for synthesis or mixing alone.
---

# Music transcription

Identify the recording, time range, requested parts, and output format. Work only from musical material the user supplied. Flag unresolved passages. For a single note or rhythm question, give the finding and its evidence without producing a full score.

## Work phrase by phrase

1. **Map time.** Keep absolute timestamps and choose a clear downbeat as the local origin. Leave room on both sides of the excerpt. Estimate tempo from transient intervals. Test half-time and double-time against accent cycles, chord changes, and drum fills to locate bar lines and infer meter. For N quarter notes across T seconds, use `BPM = 60 * N / T`. Check the middle and end. Correct a constant offset at the origin and cumulative drift in the tempo. Investigate isolated deviations for syncopation, swing, triplets, or tempo changes. Preserve pickups before the first full bar.
2. **Separate parts.** Prefer available stems. In a dense mix, begin with the clearest phrase for each part and cross-check left, right, mid, and side. If dense vocals, drums, or distortion still mask the target part, local stem separation may be used strictly for temporary measurement—never import separated audio into a DAW or deliverable. A line in the side signal can also come from panning or stereo effects. Check both channels and compare attacks and intervals across repeats before counting another voice. Track bass, melody, inner voices, and drums independently. Restrict candidate fundamentals by register while retaining harmonic evidence inside that register's harmonic band. For loops, solve one complete call and response, then check each repeat for changes.
3. **Resolve pitch.** Follow several integer-related peaks over time. The loudest peak may be the second harmonic. Test half, nominal, and double frequency using odd harmonics, adjacent frames, register, and repeated phrases. Estimate global tuning from several steady notes and preserve local bends. For chords, trace independent voices and use the sounding bass, thirds, and sevenths to infer inversions and omissions. Preserve chromatic passing tones.
4. **Locate boundaries.** Distinguish attack, sustain, release, and effect tails. Shorten windows around changes. For repeated notes, look for renewed energy, transients, and harmonic restarts. Trace pitch continuously through legato. Distinguish echoes, vibrato, slides, grace notes, and new attacks before merging frames into events. Preserve supported timing nuances.
5. **Verify.** Check the event table against peaks, rests, and attacks in each occurrence. Reject frame-by-frame spectral-peak dumps (dense equal-hop microtonal note clouds, disjoint frequency-band sine tracks, or per-frame noise-envelope pulses): every transcribed track must correspond to a genuine, playable musical voice or drum part that holds up when auditioned solo. When listening is available, check the dry part slowly, at full speed, and in the mix. Prioritize octave jumps, weak beats, phrase endings, and event counts. For MIDI corrections, report the location, existing value, proposed value, and evidence.
6. **Deliver.** Provide the requested reviewed event table, MIDI, numbered notation, or MusicXML. Preserve timing and bends in performance exports. For readable notation, quantize by beat group and handle ties and pickups. Verify bar durations, written versus sounding pitch, start, end, and exported event count. Give timestamps and alternatives for unresolved notes. Mark silence only when supported.

## Local tools

Resolve bundled files relative to this SKILL.md. Run scripts from the task workspace. Use a Python 3.10+ interpreter with NumPy for analysis, or run `uv run --script` with the path to `scripts/probe.py` to use its declared dependency. Locate FFmpeg via PATH, `FFMPEG_BIN`, or `--ffmpeg`. MIDI export requires only Python. See the tool reference for setup and arguments.

- See [Analysis and export](references/tools.md) for commands, fields, and failure modes. Use `scripts/probe.py rhythm` for pulse and `tones` for beat cells or continuous traces. Skip tempo detection when the grid is known. Export reviewed events with `scripts/score.py`.
- Keep spectra, audio, and frame-level CSV files local. Return concise evidence for the requested interval. Never send audio to the model as Base64, byte arrays, or data URLs. Use attached audio or native audio input for listening. State when conclusions rely on measurements alone.
- Use C4 = MIDI 60. Spell notes according to the key. Internally, one beat is a quarter note. Specify the conversion to the conducting pulse in compound meter.
