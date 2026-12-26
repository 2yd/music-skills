#!/usr/bin/env python3
"""Convert reviewed constant-tempo event CSV to SMF type 1. Beats = quarter notes."""
import argparse
import csv
import struct
from pathlib import Path

PPQ = 960


def vlq(n):
    if not 0 <= n <= 0x0fffffff:
        raise ValueError("MIDI delta out of range")
    b = [n & 127]
    while n >= 128:
        n >>= 7
        b.insert(0, 128 | (n & 127))
    return bytes(b)


def chunk(kind, body):
    return kind + struct.pack(">I", len(body)) + body


def meta(kind, text):
    return bytes([255, kind]) + vlq(len(text)) + text


def track(events):
    buf = bytearray()
    prev = 0
    for tick, _, data in sorted(events):
        buf.extend(vlq(tick-prev) + data)
        prev = tick
    return chunk(b"MTrk", buf + b"\x00\xff\x2f\x00")


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("csv", type=Path)
    p.add_argument("--bpm", type=float, required=True)
    p.add_argument("--meter", default="4/4")
    p.add_argument("--bend-range", type=int, default=2,
                   help="Pitch bend range in semitones (1..48, default 2)")
    p.add_argument("-o", "--out", type=Path, required=True)
    a = p.parse_args()
    num, den = map(int, a.meter.split("/"))
    if not (0 < num < 256 and den in (1,2,4,8,16,32) and 20 <= a.bpm <= 400
            and 1 <= a.bend_range <= 48):
        p.error("Invalid meter, BPM, or bend range")
    max_cents = a.bend_range * 100
    tempo = round(60_000_000/a.bpm).to_bytes(3, "big")
    meter = bytes([num, den.bit_length()-1, 24, 8])
    parts = [track([(0,0,meta(81,tempo)),(0,1,meta(88,meter))])]
    groups = {}
    skipped = 0
    with a.csv.open(encoding="utf-8-sig", newline="") as src:
        rows = csv.DictReader(src)
        fields = set("track channel beat duration midi velocity status".split())
        if not fields.issubset(rows.fieldnames or []):
            raise ValueError("Expect reviewed CSV with " + ", ".join(sorted(fields)))
        for row in rows:
            if row["status"] in ("review","omit"):
                skipped += 1
                continue
            if row["status"] != "ok":
                raise ValueError(f"Unknown status on line {rows.line_num}")
            name = row["track"].strip()
            ch, note, vel = (int(row[k]) for k in ("channel","midi","velocity"))
            start, length = (float(row[k]) for k in ("beat","duration"))
            end = round((start+length)*PPQ)
            tick = round(start*PPQ)
            if not (name and 1 <= ch <= 16 and 0 <= note <= 127 and 1 <= vel <= 127
                    and start >= 0 and end > tick):
                raise ValueError(f"Invalid event on line {rows.line_num}")
            groups.setdefault((name,ch-1), []).append((tick,end,note,vel,(row.get("bend") or "").strip()))
    if not groups:
        raise ValueError("No reviewed notes")
    channels = set()
    for (name, ch), notes in groups.items():
        if ch in channels:
            raise ValueError("Use a distinct MIDI channel for each track")
        channels.add(ch)
        events = [(0,0,meta(3,name.encode()))]
        bent = any(n[-1] for n in notes)
        if bent:
            if ch == 9:
                raise ValueError("Use an independent pitched channel for bends")
            # Pitch bend sensitivity (+/- bend_range semitones), then deselect RPN.
            for j,(control,value) in enumerate([(101,0),(100,0),(6,a.bend_range),(38,0),(101,127),(100,127)]):
                events.append((0,1+j,bytes([176+ch,control,value])))
        ends = {}
        for tick,end,key,velocity,curve in sorted(notes):
            if tick < ends.get(key,0):
                raise ValueError(f"{name}: overlapping same pitch {key} at tick {tick}")
            if bent and tick < max(ends.values(),default=0):
                raise ValueError(f"{name}: polyphonic overlap on track with pitch bends")
            ends[key] = end
            events.extend([(tick,12,bytes([144+ch,key,velocity])),(end,8,bytes([128+ch,key,0]))])
            if curve:
                prev = -1
                for pair in curve.split("|"):
                    offset,cents = map(float,pair.split(":"))
                    t = tick + round(PPQ*offset)
                    if not (0 <= offset and tick <= t < end and t > prev and -max_cents <= cents <= max_cents):
                        raise ValueError(f"{name}: invalid bend point (limit +/-{max_cents} cents; raise --bend-range)")
                    v = max(0, min(16383, round(8192+8192*cents/max_cents)))
                    events.append((t,10,bytes([224+ch,v & 127,v >> 7])))
                    prev = t
                events.append((end,9,bytes([224+ch,0,64])))
        parts.append(track(events))
    header = chunk(b"MThd", struct.pack(">HHH", 1, len(parts), PPQ))
    with a.out.open("xb") as out:
        out.write(header + b"".join(parts))
    print("tracks", len(groups), "notes", sum(map(len,groups.values())), "skipped", skipped)


if __name__ == "__main__":
    try:
        main()
    except (ValueError, TypeError, OverflowError, OSError) as exc:
        raise SystemExit(str(exc))
