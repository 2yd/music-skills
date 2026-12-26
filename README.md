# Music Skills

Two agent skills for working with local audio. Each skill includes a SKILL.md entry point, focused references, and command-line tools.

| Skill | Use it for | Requirements |
| --- | --- | --- |
| [transcribe-music](skills/transcribe-music/SKILL.md) | Map beats, inspect pitch and harmonics, review notes by part, and export MIDI | Python 3.10+, NumPy, FFmpeg. MIDI export uses only the standard library. |
| [stemdesk](skills/stemdesk/SKILL.md) | Edit arrangements, design synth patches, compare mixes, and render stems | [StemDesk](https://github.com/2yd/StemDesk). The comparison script also needs Python 3 and FFmpeg. |

## Install in Codex

Ask Codex to install either skill from its directory, or use the bundled installer for both.

```sh
C="${CODEX_HOME:-$HOME/.codex}"
python3 "$C/skills/.system/skill-installer/scripts/install-skill-from-github.py" \
  --repo 2yd/music-skills --path skills/transcribe-music skills/stemdesk
```

Start a new session after installation. Other agents can load either skill directory directly. Keep its references and scripts alongside SKILL.md.

## Set up local tools

Install FFmpeg and make sure `ffmpeg` is on PATH. For transcription, use a Python environment with NumPy or create the dedicated environment used in the examples.

```sh
P="${CODEX_HOME:-$HOME/.codex}/skill-envs/transcribe-music"
python3 -m venv "$P"
"$P/bin/python" -m pip install numpy
```

For production, put `desk` on PATH or set `STEMDESK_BIN` to the absolute path of the StemDesk release executable.

## Example requests

- `$transcribe-music` Check the bass part in the attached recording from 0:12 to 0:28. Flag uncertain octaves and export confirmed notes as MIDI.
- `$stemdesk` Compare the first eight bars of my project against the local reference. Test two kick settings and render the selected mix with stems.

Audio analysis runs locally. The tools return measurements and file paths. Keep source recordings, projects, and rendered audio outside this repository.
