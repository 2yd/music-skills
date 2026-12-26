"""Check that relocated skills work outside both Codex and the repository."""
import csv
import json
import math
import os
from pathlib import Path
import re
import shutil
import struct
import subprocess
import sys
import tempfile
import wave


def main():
    repo = Path(__file__).resolve().parents[1]
    source = repo / "skills"
    manifest = json.loads((repo / "plugin.json").read_text(encoding="utf-8"))
    prompts = manifest.get("suggestedPrompts", [])
    if not (1 <= len(prompts) <= 3):
        raise ValueError(f"plugin.json suggestedPrompts must have 1..3 entries, got {len(prompts)}")
    with tempfile.TemporaryDirectory() as tmp:
        root = Path(tmp)
        task = root / "task files"
        task.mkdir()
        tools = root / "agent tools" / "audio"
        shutil.copytree(source, tools)
        env = os.environ.copy()
        for var in ("CODEX_HOME", "STEMDESK_BIN", "FFMPEG_BIN", "PYTHONPATH"):
            env.pop(var, None)
        home = root / "empty home"
        home.mkdir()
        env.update(HOME=str(home), USERPROFILE=str(home), PYTHONNOUSERSITE="1")
        for path in tools.rglob("*"):
            if path.suffix in {".md", ".py", ".yaml"}:
                body = path.read_text(encoding="utf-8")
                for token in ("/Users/", "/home/", ".gemini/", ".codex/", "CODEX_HOME"):
                    if token in body:
                        raise ValueError(f"{path.name} depends on a local layout: {token}")
            if path.name == "SKILL.md":
                body = path.read_text(encoding="utf-8")
                for rel in re.findall(r"\]\((references/[^)]+)\)", body):
                    if not (path.parent / rel).is_file():
                        raise ValueError(f"{path}: broken reference link {rel}")

        def run(script, *args, overrides=None):
            return subprocess.check_output(
                [sys.executable, str(script), *args], cwd=task,
                env={**env, **(overrides or {})}, text=True)

        def binary(var, name):
            found = shutil.which(os.getenv(var) or name)
            if not found:
                raise SystemExit(f"Set {var} or put {name} on PATH.")
            return str(Path(found).absolute())

        ffmpeg = binary("FFMPEG_BIN", "ffmpeg")
        desk = binary("STEMDESK_BIN", "desk")
        audio = "steady tone.wav"
        with wave.open(str(task / audio), "wb") as out:
            out.setparams((1, 2, 24000, 0, "NONE", "NONE"))
            out.writeframes(b"".join(struct.pack("<h", round(9500 * math.sin(
                2 * math.pi * 440 * i / 24000))) for i in range(36000)))
        masked = "masked mix.wav"
        with wave.open(str(task / masked), "wb") as out:
            out.setparams((1, 2, 24000, 0, "NONE", "NONE"))
            out.writeframes(b"".join(struct.pack("<h", round(
                22000 * math.sin(2 * math.pi * 55 * i / 24000)
                + 1800 * math.sin(2 * math.pi * 523.25113 * i / 24000)
            )) for i in range(24000)))
        silence = "silence.wav"
        with wave.open(str(task / silence), "wb") as out:
            out.setparams((1, 2, 24000, 0, "NONE", "NONE"))
            out.writeframes(b"\x00\x00" * 24000)
        transcribe = tools / "transcribe-music" / "scripts"
        compare = tools / "stemdesk" / "scripts" / "compare.py"
        env["PATH"] = ""
        run(transcribe / "probe.py", "tones", audio, "--start", "0.25", "--seconds", "1",
            "--rows", "0", "--ffmpeg", ffmpeg, "-o", "pitch.csv",
            overrides={"FFMPEG_BIN": "invalid"})
        with (task / "pitch.csv").open(encoding="utf-8") as f:
            rows = list(csv.DictReader(f))
            assert rows and all(r["midi"] == "69" for r in rows)
        # Band-aware peak extraction: quiet C5 lead survives loud 55 Hz sub masker
        run(transcribe / "probe.py", "tones", masked, "--low", "300", "--high", "1200",
            "--seconds", "1", "--rows", "0", "--ffmpeg", ffmpeg, "-o", "masked.csv")
        with (task / "masked.csv").open(encoding="utf-8") as f:
            mrows = list(csv.DictReader(f))
            assert mrows and all(r["midi"] == "72" for r in mrows), mrows[:3]
            assert all("buried" not in r["flags"] for r in mrows), mrows[:3]
        # Zero-hit rhythm still writes a valid headered CSV
        run(transcribe / "probe.py", "rhythm", silence, "--seconds", "1", "--rows", "0",
            "--ffmpeg", ffmpeg, "-o", "quiet.csv")
        with (task / "quiet.csv").open(encoding="utf-8") as f:
            reader = csv.DictReader(f)
            assert reader.fieldnames == ["sec", "beat", "offset_ms", "low", "body", "high"]
            assert list(reader) == []
        (task / "events.csv").write_text(
            "track,channel,beat,duration,midi,velocity,status,bend\n"
            "lead,1,0,1,69,96,ok,0:0|0.5:700\n"
            "pad,2,0,1,60,80,ok,   \n", encoding="utf-8")
        # Default +/-2 semitone range rejects 700c bend; --bend-range 12 accepts it
        bad = subprocess.run(
            [sys.executable, str(transcribe / "score.py"), "events.csv",
             "--bpm", "120", "-o", "reject.mid"],
            cwd=task, env=env, capture_output=True, text=True)
        assert bad.returncode != 0 and not (task / "reject.mid").exists()
        run(transcribe / "score.py", "events.csv", "--bpm", "120", "--bend-range", "12",
            "-o", "result.mid")
        assert (task / "result.mid").read_bytes().startswith(b"MThd")
        args = (audio, audio, "--ref-start", "0.25", "--mix-start", "0.25", "--seconds", "1")
        by_env = run(compare, *args, overrides={"STEMDESK_BIN": desk, "FFMPEG_BIN": ffmpeg})
        by_flags = run(compare, *args, "--desk", desk, "--ffmpeg", ffmpeg,
                       overrides={"STEMDESK_BIN": "invalid", "FFMPEG_BIN": "invalid"})
        assert by_env == by_flags
        if Path(desk).stem == "desk" and Path(ffmpeg).stem == "ffmpeg":
            env["PATH"] = os.pathsep.join([str(Path(desk).parent), str(Path(ffmpeg).parent)])
            assert run(compare, *args) == by_env
            run(transcribe / "probe.py", "rhythm", audio, "--seconds", "1",
                "--rows", "0", "-o", "pulse.csv")
        baseline, mix = map(json.loads, by_env.splitlines())
        assert baseline["lufs_i"] == mix["lufs_i"] and not any(mix["matched_dB"].values())
        print("PASS: relocated analysis, masking isolation, wide bends, tool overrides, and mix comparison")


if __name__ == "__main__":
    main()
