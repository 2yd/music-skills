#!/usr/bin/env python3
# /// script
# requires-python = ">=3.10"
# dependencies = ["numpy>=1.23"]
# ///
"""Local evidence for transcription. Candidate fundamentals are not a score."""
import argparse
import csv
import math
import os
from pathlib import Path
import shutil
import subprocess

try:
    import numpy as np
except ModuleNotFoundError as exc:
    if exc.name != "numpy":
        raise
    raise SystemExit("NumPy is missing. Use a Python environment with NumPy or uv run --script probe.py ...") from None

SR = 24000
NAMES = "C C# D D# E F F# G G# A A# B".split()


def decode(path, start, seconds, channel, ffmpeg):
    path = path.expanduser().resolve(strict=True)
    if not path.is_file():
        raise ValueError("Expected a local audio file")
    cmd = [ffmpeg, "-nostdin", "-v", "error", "-protocol_whitelist", "file", "-i", str(path)]
    if start > 0:
        cmd += ["-ss", str(start)]
    cmd += ["-map", "0:a:0", "-t", str(seconds),
            "-ac", "2", "-ar", str(SR), "-f", "f32le", "pipe:1"]
    p = subprocess.run(cmd, capture_output=True)
    if p.returncode:
        raise ValueError(p.stderr.decode(errors="replace")[:300])
    a = np.frombuffer(p.stdout, dtype="<f4").reshape(-1, 2).astype(float)
    if len(a) < SR * .08 or not np.isfinite(a).all():
        raise ValueError("Empty, too short or invalid audio")
    a -= a.mean(0)
    if channel == "stereo":
        return a
    l, r = a.T
    return {"mid": (l+r)/2, "side": (l-r)/2, "left": l, "right": r}[channel][:, None]


def db(x):
    return 20 * np.log10(np.maximum(1e-7, x))


def pitch(f, a4):
    n = 69 + 12 * math.log2(f / a4)
    m = round(n)
    return f"{NAMES[m%12]}{m//12-1}", m, round(100*(n-m), 1)


def spectral_peaks(x, win, nfft, lo=20.0, hi=11000.0):
    spec = np.fft.rfft((x - x.mean(0)) * win[:, None], n=nfft, axis=0)
    amp = 2 * np.sqrt(np.mean(abs(spec) ** 2, axis=1)) / win.sum()
    f_lo = max(20.0, lo * 0.85)
    f_hi = min(SR / 2 - 50.0, hi * 10.5)
    ids = np.flatnonzero((amp[1:-1] > amp[:-2]) & (amp[1:-1] >= amp[2:])) + 1
    freqs = ids * SR / nfft
    ids = ids[(freqs >= f_lo) & (freqs <= f_hi)]
    if not len(ids):
        return np.empty(0), np.empty(0)
    band_max = amp[ids].max()
    ids = ids[amp[ids] > max(1e-6, band_max * 0.004)]
    if not len(ids):
        return np.empty(0), np.empty(0)
    f_ids = ids * SR / nfft
    in_fund = ids[(f_ids >= lo * 0.9) & (f_ids <= hi * 1.1)]
    top_band = ids[np.argsort(-amp[ids])[:60]]
    top_fund = in_fund[np.argsort(-amp[in_fund])[:24]]
    ids = np.unique(np.concatenate([top_band, top_fund]))
    ids = ids[np.argsort(-amp[ids])[:64]]
    l, c, r = np.log(np.maximum(amp[ids[None, :] + np.arange(-1, 2)[:, None]], 1e-12))
    d = 0.5 * (l - r) / np.minimum(l - 2 * c + r, -1e-12)
    return (ids + d) * SR / nfft, np.exp(c - 0.25 * (l - r) * d)


def fundamentals(freq, amp, lo, hi, resolution):
    """Fit harmonic families; permit missing f0 with coprime partials."""
    if not len(freq):
        return []
    in_reg = np.flatnonzero((freq >= lo * 0.9) & (freq <= hi * 1.1))
    seed_idx = np.unique(np.concatenate([np.arange(min(32, len(freq))), in_reg[:20]]))
    guesses = (freq[seed_idx, None] / np.arange(1, 7)).ravel()
    guesses = guesses[(guesses >= lo) & (guesses <= hi)]
    if not len(guesses):
        return []
    h = np.arange(1, 11)
    target = guesses[:, None] * h
    errors = abs(target[:, :, None] - freq)
    idx = errors.argmin(axis=2)
    residual = np.take_along_axis(errors, idx[..., None], axis=2)[..., 0]
    tol = np.minimum(guesses[:, None]*.30, np.maximum(resolution*.48, target*.011))
    match = np.where(residual < tol, amp[idx]*np.exp(-1.4*(residual/tol)**2), 0.)
    match[match < .065*match.max(axis=1, keepdims=True)] = 0
    # Prefer strong low partials but allow a louder second harmonic.
    weights = match**.67 / h**.48
    scores = weights.sum(1)
    candidates = []
    for j in np.argsort(-scores):
        if scores[j] <= 0:
            break
        present = h[match[j] > 0]
        if np.gcd.reduce(present) != 1:
            continue
        if match[j, 0] == 0:
            if len(present) < 2 or present.min() > 3:
                continue
            scores[j] *= .80
        f = np.average(freq[idx[j]] / h, weights=weights[j])
        candidates.append((scores[j], f, present, set(idx[j, match[j] > 0])))
    selected = []
    for item in sorted(candidates, key=lambda z: -z[0]):
        score, f, partials, used = item
        if any(abs(1200*math.log2(f/q[1])) < 44 or (used <= q[3] and 1 in q[2]) for q in selected):
            continue
        selected.append(item)
        if len(selected) == 3:
            break
    return selected


def tones(x, a):
    seconds = len(x)/SR
    step = 60/a.bpm/a.div if a.bpm else (a.hop_ms or 25)/1000
    width = a.window_ms/1000 if a.window_ms else min(.18, step*.87) if a.bpm else .092
    size = min(len(x), max(240, round(width*SR)))
    win = np.blackman(size)
    nfft = 1 << (size*4-1).bit_length()
    for i in range(math.ceil(seconds/step-1e-6)):
        # Beat cells use the interior, free-running traces use frame centres.
        t = (i+.5)*step
        if t > seconds:
            break
        at = max(0, min(len(x)-size, round(t*SR-size/2)))
        y = x[at:at+size]
        level = float(db(np.sqrt(np.mean(y*y))))
        f, p = spectral_peaks(y, win, nfft, a.low, a.high)
        cand = fundamentals(f, p, a.low, a.high, SR/size) if level > a.floor else []
        row = dict(sec=round(a.start+(at+size/2)/SR, 5),
                   beat=round(i/a.div, 5) if a.bpm else "", rms=round(level, 1),
                   flags="", note="", midi="", cents="", hz="", partials="", alt="", peaks="")
        if cand:
            score, hz, partials, _ = cand[0]
            name, midi, cents = pitch(hz, a.a4)
            flags = []
            if 1 not in partials:
                flags.append("missing")
            if any(1 not in c[2] and c[0] > .69*score for c in cand[1:]):
                flags.append("virtual-alt")
            if len(cand) > 1 and cand[1][0] > .80*score:
                flags.append("tie")
            if max(p[list(cand[0][3])]) < .21*p[0]:
                flags.append("buried")
            if hz*size/SR < 4:
                flags.append("short")
            row.update(flags="+".join(flags), note=name, midi=midi, cents=cents, hz=round(hz, 2),
                       partials=".".join(map(str, partials)),
                       alt=" ".join(f"{pitch(k,a.a4)[0]}@{v/score:.2f}"
                                    for v,k,_,_ in cand[1:] if v/score > .28))
        row["peaks"] = " ".join(f"{v:.1f}/{db(g):.0f}" for v,g in zip(f[:6], p[:6]))
        yield row


def rhythm(x, a):
    # A shared time axis for low drums, body and bright transients.
    n, hop = 960, 120
    w = np.hanning(n)[:, None]
    bins = np.fft.rfftfreq(n, 1/SR)
    bands = [np.where((bins >= lo) & (bins < hi))[0] for lo,hi in
             [(30,160), (160,2500), (2500,11000)]]
    prev = 0
    flux = []
    for start in range(0, len(x)-n+1, hop):
        s = abs(np.fft.rfft(x[start:start+n]*w, axis=0)).mean(1)
        cur = np.log1p(s)
        d = np.maximum(0, cur-prev)
        flux.append([np.linalg.norm(d[j]) for j in bands])
        prev = cur
    raw = np.array(flux)
    raw[0] = 0
    strength = raw / np.maximum(.01, np.maximum(raw.max(axis=0)*.14, np.percentile(raw, 97, axis=0)))
    env = np.max(strength, axis=1)
    dt = hop/SR
    if len(x) >= 4*SR and np.any(env):
        z = np.maximum(0, env-np.median(env))
        ac = np.fft.irfft(abs(np.fft.rfft(z, n=2*len(z)))**2)
        ac /= max(1e-9, ac[0])
        peaks = [i for i in range(2, min(len(z)//2, int(1.1/dt)))
                 if 55 <= 60/(i*dt) <= 220 and ac[i-1] < ac[i] >= ac[i+1]]
        tempos = []
        for i in sorted(peaks, key=lambda i: -ac[i]):
            if ac[i] < .06:
                break
            frac = .5*(ac[i-1]-ac[i+1])/min(-1e-9, ac[i-1]-2*ac[i]+ac[i+1])
            bpm = 60/((i+frac)*dt)
            if all(abs(bpm-u) > 3 for u in tempos):
                tempos.append(round(bpm, 2))
            if len(tempos) == 4:
                break
        print("pulse_BPM_candidates", *tempos)
    hits = []
    blocked = np.zeros(len(env), dtype=bool)
    for i in np.argsort(-env):
        if env[i] < max(.34, np.median(env)*1.6, env.max()*.079):
            break
        if not blocked[i] and env[i] >= env[max(0,i-3):i+4].max():
            hits.append(i)
            blocked[max(0,i-7):i+8] = True
    # Align the spectral increase with a nearby rising edge in 1 ms RMS.
    ms = SR//1000
    energy = np.mean(x[:len(x)//ms*ms].reshape(len(x)//ms,-1)**2, axis=1)
    smooth = np.sqrt(np.convolve(energy, np.ones(4)/4, "valid"))
    change = smooth[4:] - smooth[:-4]
    for i in sorted(hits):
        t = (i*hop+n/2)/SR
        left = max(0, round(t*1000)-10-4)
        right = min(len(change), round(t*1000)+17-4)
        if right > left and change[left:right].max() > .08*smooth[left:right].mean():
            t = (left + int(np.argmax(change[left:right])) + 4)/1000
        beat = t*a.bpm/60 if a.bpm else None
        offset = (beat-round(beat*a.div)/a.div)*60000/a.bpm if a.bpm else None
        yield dict(sec=round(a.start+t, 4), beat=round(beat,4) if a.bpm else "",
                   offset_ms=round(offset,1) if a.bpm else "",
                   low=round(float(strength[i,0]),2), body=round(float(strength[i,1]),2),
                   high=round(float(strength[i,2]),2))


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("mode", choices=["tones","rhythm"])
    p.add_argument("audio", type=Path)
    p.add_argument("--ffmpeg", default=os.getenv("FFMPEG_BIN") or "ffmpeg",
                   help="FFmpeg executable (defaults to FFMPEG_BIN or PATH)")
    p.add_argument("--start", type=float, default=0)
    p.add_argument("--seconds", type=float, default=8)
    p.add_argument("--channel", choices=["stereo","left","right","mid","side"], default="stereo")
    p.add_argument("--bpm", type=float)
    p.add_argument("--div", type=int, default=4)
    p.add_argument("--window-ms", type=float)
    p.add_argument("--hop-ms", type=float)
    p.add_argument("--low", type=float, default=60)
    p.add_argument("--high", type=float, default=1800)
    p.add_argument("--floor", type=float, default=-65)
    p.add_argument("--a4", type=float, default=440)
    p.add_argument("--rows", type=int, default=8)
    p.add_argument("-o", "--out", type=Path, required=True)
    a = p.parse_args()
    if not (0 < a.seconds <= 120 and 0 <= a.start < 1e7 and 18 <= a.low < a.high <= 11000
            and 0 <= a.rows <= 32 and 1 <= a.div <= 32 and 300 <= a.a4 <= 500
            and (a.bpm is None or 20 <= a.bpm <= 400)
            and (a.window_ms is None or 10 <= a.window_ms <= 1000)
            and (a.hop_ms is None or 2 <= a.hop_ms <= 500)):
        p.error("Invalid parameter range. Use excerpts up to 120 s, rows 0..32.")
    if a.hop_ms and (a.bpm or a.mode == "rhythm"):
        p.error("--hop-ms is for ungridded tones only")
    ffmpeg = shutil.which(a.ffmpeg)
    if ffmpeg is None:
        p.error("FFmpeg unavailable. Set --ffmpeg, FFMPEG_BIN, or PATH.")
    if a.out.exists():
        raise FileExistsError(f"Output already exists: {a.out}")
    x = decode(a.audio, a.start, a.seconds, a.channel, ffmpeg)
    if len(x)/SR < a.seconds-.01:
        print("excerpt_seconds", round(len(x)/SR,4))
    fields = (
        ["sec", "beat", "rms", "flags", "note", "midi", "cents", "hz", "partials", "alt", "peaks"]
        if a.mode == "tones"
        else ["sec", "beat", "offset_ms", "low", "body", "high"]
    )
    rows = list(tones(x, a) if a.mode == "tones" else rhythm(x, a))
    with a.out.open("x", encoding="utf8", newline="") as file:
        writer = csv.DictWriter(file, fieldnames=fields)
        writer.writeheader()
        if a.rows and rows:
            print(*fields, sep=" | ")
        for idx, row in enumerate(rows, 1):
            writer.writerow(row)
            if idx <= a.rows:
                print(*row.values(), sep=" | ")
    print("rows", len(rows), a.out)


if __name__ == "__main__":
    try:
        main()
    except (ValueError, OSError) as e:
        raise SystemExit(str(e))
