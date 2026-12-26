# Mastering and delivery

Establish the intended medium, delivery format, and any explicit loudness or peak limits. If none are specified, preserve the musical priorities and report measured results. A reference master does not supply a delivery specification.

## Find the limiting stage

Use a dense section, a sparse section, and their transition when available. Compare the premaster, the signal entering the final limiter, and the output at matched monitoring levels. Keep an untouched render for checking actual delivery levels.

- If attacks flatten before the limiter, inspect clipping, saturation, or compression upstream. More limiter headroom cannot restore lost detail.
- If isolated events drive the limiter disproportionately, check whether a local source edit is in scope. For a stereo-only master, compare reduced drive against a targeted correction and listen for changes outside the problem event.
- If a quiet section appears too loud after processing, compare the section-to-section level difference and release across the boundary. Integrated loudness can hide this change.
- If peaks or low-end readings seem inconsistent with the material, check DC offset, very low frequency content, channel polarity, and the measurement window before acting.

## Verify the file

Measure the exported file at its delivery sample rate. Check duration, channel count, start and end, loudness, and true peak using a meter that supports the requested metric. If lossy delivery matters, inspect a decoded copy of the intended encode. Distinguish encoded overshoots from clipping in the source.

When reducing to integer bit depth, check whether the final conversion already applies dither. Avoid stacking it at multiple stages. Keep a higher-precision working master when useful. For a seamless loop, check the wrap point. For a standalone ending, verify the tail instead.

Report any target that could not be checked. Do not infer listening quality from a clean meter report.
