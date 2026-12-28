# CLI and local comparison

Set `D` to the release executable and `project` to the project path. For a new project, choose a starting point with `"$D" examples` or import user-selected stems with `init`. Use format 2 and stable track and FX IDs. Discover parameters on demand with `list instruments`, `list nodes`, `list fx`, `describe instrument.drum_rack`, `describe node.osc`, or `describe compress attack`. Reuse repeated modular building blocks across `modular` tracks and `drum_rack` pads via top-level `subgraphs` (expanded at compile time).

## Translating reviewed transcription events

When converting a reviewed `events.csv` from `transcribe-music` into StemDesk format 2:

- Convert MIDI `velocity` (`1..127`) to normalized `vel` (`0..1`, e.g. `round(velocity / 127, 3)`).
- For a scoop or turn within one note, preserve the contour when the installed schema supports per-note `bend`. For example, `{"beat":2,"dur":1,"key":69,"vel":0.75,"bend":{"unit":"beats","points":[{"time":0,"cents":-100},{"time":0.125,"cents":0}]}}` reaches the target an eighth of a beat after onset. Use `"unit":"seconds"` for fixed-time motion. For selective glide from a preceding note, use `"slide":true` with modular `slide_only` and `glide_ms`.
- If only bends differ, try one patch with per-note curves. Preserve independent routing, check overlapping voices and shared FX, and remove any redundant pitch modulation that would apply the bend twice.
- Group pure-synthesis drums into one `drum_rack` track (per-pad `modular` graphs, `choke_group` / `choke_fade_ms` for open/closed hats, and named step-grid lanes matching pad `name`).

## Iterate on a short excerpt

These examples use the built-in `sidechain` project. Substitute actual IDs, parameters, and fresh output directories. Bar numbers start at 1 and the upper bound is exclusive. Use the same range for each take. Omit `--fast-range` when delays, reverb, or sidechain history affect the cut.

```sh
"$D" get "$project" tracks.Pad.fx.pump.depth
"$D" render "$project" --preview --bars 1..2 --focus Pad -o base
"$D" batch-ab "$project" --bars 1..2 --focus Pad --variants '[{"tracks.Pad.fx.pump.depth":6},{"tracks.Pad.fx.pump.depth":10}]' -o trials
```

`batch-ab` leaves the project unchanged. Each pair plays the baseline first. To apply the selected value, assign `result.rev` from `get` to `rev`. A successful `iterate` writes the project. Use it only on an authorized file or working copy. On `REV_CONFLICT`, reread the affected paths before retrying.

```sh
"$D" iterate "$project" --if-rev "$rev" --bars 1..2 --focus Pad --edit '{"tracks.Pad.fx.pump.depth":6}' --compare base -o next
"$D" report next --compare base
```

Request the report only when you need more detail. Use `--no-cache` for isolated tests and reuse the cache during iterative work. Diagnose disk usage with `cache stats` and `explain-cache`. Sibling projects share a cache.

When copying a passage into a standalone project, shift note starts and song-time automation by the same origin. Preserve the value at the cut and check ramps crossing it. Leave note-relative bend times and `note_time` envelopes unchanged. With `render --bars`, keep the original timeline intact.

## Compare aligned excerpts

Run from the task workspace. Set `K` to the directory containing the loaded StemDesk SKILL.md and `P` to the available Python 3.10+ interpreter. Resolve audio paths from the workspace. The script finds FFmpeg and StemDesk via PATH. Override either with `FFMPEG_BIN` or `STEMDESK_BIN`, or pass `--ffmpeg` or `--desk` for one invocation. Specify both offsets and duration in seconds. In 4/4, duration is `bars * 240 / BPM`. Adjust for other meters. Multiple mix paths may follow the reference and share a mix offset.

```sh
"$P" "$K/scripts/compare.py" "$ref" "$mix" --desk "$D" --ref-start "$start" --mix-start 0 --seconds "$duration"
```

The first row describes the reference. Mixes follow in input order. `matched_dB` is the loudness-matched mix level minus the reference level per band. Positive values mean a stronger band in the mix. `width_delta` includes only absolute differences of at least 0.05. Use these readings to guide investigation. Check for DC offset, clipping, and silence before matching levels. Temporary floating-point WAVs are for analysis only and are removed on exit.

## Finish

```sh
"$D" render "$project" -o final
"$D" view "$project" -o player.html
```

Generate the player only when useful. Deliver `final/mix.wav`. Keep `final/tracks` and `final/buses` separate to prevent double counting. Nonlinear bus and master processing can keep summed tracks from reproducing the master. For loops, check `render --help` and distinguish an exact bar-length export from a render with tails.
