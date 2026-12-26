# Music Skills

Two agent skills for working with local audio. Each skill includes a SKILL.md entry point, focused references, and command-line tools.

| Skill | Use it for | Requirements |
| --- | --- | --- |
| [transcribe-music](skills/transcribe-music/SKILL.md) | Map beats, inspect pitch and harmonics, review notes by part, and export MIDI | Python 3.10+, NumPy, FFmpeg. MIDI export uses only the standard library. |
| [stemdesk](skills/stemdesk/SKILL.md) | Edit arrangements, design synth patches, compare mixes, and render stems | [StemDesk](https://github.com/2yd/StemDesk). The comparison script also needs Python 3 and FFmpeg. |

## Install

Copy the complete directory of each desired skill from [skills](skills) into your agent's skill directory. Each skill is self-contained. Preserve its file layout and resolve scripts relative to the loaded SKILL.md. Run them from a writable task directory.

For Codex, ask the agent to install `skills/transcribe-music` and `skills/stemdesk` from `https://github.com/2yd/music-skills`. Start a new session after installation.

## Dependencies

Use Python 3.10 or later. The commands below assume the repository root and a Python launcher named `python`. Substitute your interpreter as needed.

- **Transcription** uses NumPy and FFmpeg. With an activated virtual environment, run `python -m pip install "numpy>=1.23"`. Alternatively, `uv run --script skills/transcribe-music/scripts/probe.py --help` uses the dependency declared in the script. The first run may require network access. MIDI export has no third-party dependencies.
- **Production** uses the [StemDesk CLI](https://github.com/2yd/StemDesk). Comparing audio also requires FFmpeg. The comparison script uses only the Python standard library.

Install the native executables for the target OS. Resolve tools in this order, with the first available configuration taking precedence.

| Tool | Per command | Environment variable | PATH fallback |
| --- | --- | --- | --- |
| FFmpeg | `--ffmpeg` | `FFMPEG_BIN` | `ffmpeg` |
| StemDesk | `--desk` in compare.py | `STEMDESK_BIN` | `desk` |

Pass the executable path, including its filename. Quote paths with spaces. Use the host shell's environment syntax. Keep machine-specific values outside the skills.

## Check a new installation

With both tools available and NumPy installed, run `python tests/portable.py` from the repository root. It copies the skills to a temporary location, starts with an empty home directory, and tests synthetic audio analysis, MIDI export, and matched comparison from a separate workspace.

## Example requests

- `$transcribe-music` Check the bass part in the attached recording from 0:12 to 0:28. Flag uncertain octaves and export confirmed notes as MIDI.
- `$stemdesk` Compare the first eight bars of my project against the local reference. Test two kick settings and render the selected mix with stems.

Audio analysis runs locally. The tools return measurements and file paths. Keep source recordings, projects, and rendered audio outside this repository.
