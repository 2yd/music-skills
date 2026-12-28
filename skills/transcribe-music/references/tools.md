# Local analysis and score export

Resolve `K` from the directory containing the loaded transcription SKILL.md, regardless of agent or install location. Set `P` to a Python 3.10+ interpreter. Use a writable task directory and fresh output files. Substitute the actual audio paths, times, and tempo. Examples use POSIX shell syntax. On Windows, pass the same arguments using the host shell or a subprocess argument list.

Probe requires NumPy and FFmpeg. Check the selected interpreter with `"$P" -c "import numpy"`. If unavailable, use an environment with NumPy or replace `"$P" "$K/scripts/probe.py"` with `uv run --script "$K/scripts/probe.py"`. The latter can download dependencies on first use. Set `FFMPEG_BIN` or pass `--ffmpeg` if FFmpeg is outside PATH. MIDI export uses only the Python standard library.

```sh
mkdir -p work
"$P" "$K/scripts/probe.py" rhythm "$audio" --start "$start" --seconds "$length" -o work/hits.csv
```

## Rhythm and alignment

Use at least four seconds for pulse estimates, preferably 8 to 16 bars. Each call accepts up to 120 seconds. Overlap windows for longer recordings. The detector finds increases in spectral energy and refines timing against millisecond energy changes. Autocorrelation suggests pulse rates. Infer meter and the downbeat separately. Recalculate tempo across several comparable hits. Window boundaries can hide attacks, so include pre-roll when checking an important onset. Very close hits may merge.

Supply `--bpm` and `--div` to measure quarter-note beats from the excerpt start and offsets from the nearest grid position. Positive offsets are late. The `low`, `body`, and `high` columns measure normalized transient strength per band. Assign drum identities separately. Compare corresponding positions across repeats to distinguish recurring hits, fills, and kicks masked by bass. Compare timing errors under straight and triplet grids before quantizing swing.

## Pitch and individual parts

```sh
"$P" "$K/scripts/probe.py" tones "$audio" --start "$downbeat" --seconds "$length" --bpm "$bpm" --div 4 --low 180 --high 1600 --rows 4 -o work/lead.csv
"$P" "$K/scripts/probe.py" tones "$audio" --start "$downbeat" --seconds "$length" --bpm "$bpm" --div 2 --low 32 --high 230 --window-ms 145 --channel mid --rows 0 -o work/bass.csv
"$P" "$K/scripts/probe.py" tones "$audio" --start "$detail" --seconds 1.5 --hop-ms 8 --window-ms 48 --rows 0 -o work/trace.csv
```

- **Grid.** `--div` sets cells per quarter note. Use 2 for eighths, 4 for sixteenths, 3 for eighth-note triplets, and 6 for sixteenth-note triplets. `beat` marks the relative left edge of the cell. `sec` gives the absolute center of the analysis window. Determine the actual onset independently.
- **Continuous traces.** Omit `--bpm` and use `--hop-ms` to inspect slides and ornaments. Aim for at least four fundamental cycles per window. Lengthen windows for bass and shorten them near boundaries to avoid mixing adjacent notes.
- **Channels and tuning.** `stereo` combines spectral energy across channels. `mid` uses their sum and `side` their difference. Centered vocals, bass, or leads may vanish in the side signal. Check isolated candidates against left and right. Set tuning with `--a4` in Hz and the silence threshold with `--floor` in dBFS.
- **Evidence.** `peaks` lists local frequency/amplitude pairs in Hz and dB extracted within the register's harmonic support band (`[low * 0.85, high * 10.5]`, while reserving candidate slots inside `[low, high]` so out-of-band bass or cymbals do not crowd out the target part). The script uses a Blackman window, parabolic peak interpolation, and harmonic-family ranking across partials 1 through 10. `partials` lists harmonic numbers supporting the leading candidate. `alt` lists other candidates with relative scores. These scores do not establish probabilities or chord membership.
- **Flags.** `missing` indicates an absent fundamental. `virtual-alt` marks an alternative inferred from upper partials. `tie` indicates close scores, `buried` weak supporting peaks relative to the active band peak, and `short` too few cycles. Review unflagged events too.
- **Dense mixes (optional local stem separation).** If `tie`/`buried` flags cluster and `mid`/`side` cannot separate vocals, drums, bass, and lead, run a local stem separator (such as `demucs`) into a temporary scratch folder and feed the separated stems into `probe.py`. Use separated stems strictly for measurement and transcription—never import them into DAW tracks, samplers, wavetables, impulse responses, or deliverables.

Noise can yield a top candidate. Check continuity and independent harmonic motion before assigning notes. Synchronous peaks at a fixed integer ratio suggest one harmonic family. Distinct releases or independent motion in another phrase suggest separate parts. A perfect fifth and a missing fundamental can be ambiguous in a single window.

For slides, trace `1200 * log2(current_Hz / initial_Hz)` in cents without rounding each frame to a note. Align the rhythm results with this trace to check repeated pitches. Preserve one event with bend data if pitch oscillates without a fresh attack.

## Reviewed events and MIDI

Merge stable intervals and determine attacks and releases before preparing a separate event CSV. Never feed frame-level analysis directly to the score exporter. Use this header.

```csv
track,channel,beat,duration,midi,velocity,status,bend
```

- Express `beat` and `duration` in quarter notes. Shift the origin earlier to accommodate pickups without negative times.
- Assign each track a distinct channel from 1 to 16. Reserve channel 10 for drums.
- Set `status` to `ok`, `review`, or `omit`. Only `ok` events are exported. Keep extra evidence columns for review.
- Leave `bend` empty or enter ordered pairs of beat offset from onset and cents, such as `0:0|0.125:50|0.25:0`. Default range is +/-200 cents (`--bend-range 2`); pass `--bend-range 12` (up to `48` semitones) for wider 808 or lead slides. Tracks with bends must be monophonic.

```sh
"$P" "$K/scripts/score.py" work/events.csv --bpm "$bpm" --meter "$meter" --bend-range 2 -o work/checked.mid
```

The exporter writes SMF type 1 at 960 PPQ with fixed tempo and meter, setting RPN pitch-bend sensitivity to `--bend-range`. For changing tempo or meter, use a writer that supports the corresponding events. Verify exported and skipped counts, bend resets, and the final timestamp. For StemDesk format 2, use `vel = round(velocity / 127, 3)`. Preserve reviewed bend offsets as note-relative `bend` points with `"unit": "beats"` on supported versions. For selective glide between notes on monophonic modular patches, check `slide_only` and `glide_ms`. Keep reference audio out of the project.
