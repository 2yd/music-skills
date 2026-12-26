# Music Skills

Three agent skills for music transcription, production decisions, and hands-on work with local audio.

| Skill | Use it for | Requirements |
| --- | --- | --- |
| [transcribe-music](skills/transcribe-music/SKILL.md) | Map beats, inspect pitch and harmonics, review notes by part, and export MIDI | Python 3.10+, NumPy, FFmpeg. MIDI export uses only the standard library. |
| [stemdesk](skills/stemdesk/SKILL.md) | Edit arrangements, design synth patches, compare mixes, and render stems | [StemDesk](https://github.com/2yd/StemDesk). The comparison script also needs Python 3 and FFmpeg. |
| [music-production](skills/music-production/SKILL.md) | Evaluate sound design, arrangement, mix, and mastering decisions across DAWs | No required software |

## Install

Each skill under [skills](skills) is self-contained. Preserve its directory layout, resolve scripts relative to the loaded `SKILL.md`, and run them from a writable task directory.

- **Antigravity (plugin, recommended):** clone this repository into `~/.gemini/config/plugins/music-skills` (uses root [plugin.json](plugin.json) to bundle all three skills) and enable `music-skills` in Customizations, or copy individual skill folders into `~/.gemini/config/skills/` or `<repo>/.agents/skills/`.
- **Codex:** ask the agent to install `skills/transcribe-music`, `skills/stemdesk`, and `skills/music-production` from `https://github.com/2yd/music-skills`, then start a new session.
- **Other agents:** copy `skills/transcribe-music`, `skills/stemdesk`, and `skills/music-production` into the host's skill directory.

## Dependencies

The music-production guides work without Python or a specific DAW. For the command-line tools, use Python 3.10 or later. The commands below assume the repository root and a Python launcher named `python`. Substitute your interpreter as needed.

- **Transcription** uses NumPy and FFmpeg. With an activated virtual environment, run `python -m pip install "numpy>=1.23"`. Alternatively, `uv run --script skills/transcribe-music/scripts/probe.py --help` uses the dependency declared in the script. The first run may require network access. MIDI export has no third-party dependencies.
- **StemDesk** uses the [StemDesk CLI](https://github.com/2yd/StemDesk). Comparing audio also requires FFmpeg. The comparison script uses only the Python standard library.

Install the native executables for the target OS. Resolve tools in this order, with the first available configuration taking precedence.

| Tool | Per command | Environment variable | PATH fallback |
| --- | --- | --- | --- |
| FFmpeg | `--ffmpeg` | `FFMPEG_BIN` | `ffmpeg` |
| StemDesk | `--desk` in compare.py | `STEMDESK_BIN` | `desk` |

Pass the executable path, including its filename. Quote paths with spaces. Use the host shell's environment syntax. Keep machine-specific values outside the skills.

## Check a new installation

With both tools available and NumPy installed in the active environment (note: `portable.py` isolates `HOME` and sets `PYTHONNOUSERSITE=1`, so user-site installs are intentionally ignored), run:

```sh
uv run --with "numpy>=1.23" tests/portable.py
# or, inside a virtual environment with NumPy installed:
python tests/portable.py
```

It copies the skills to a temporary location, starts with an empty home directory, and tests synthetic audio analysis (including out-of-band masking and silent-audio rhythm handling), wide pitch-bend MIDI export, and matched mix comparison from a separate workspace.

## Example requests

- `$transcribe-music` Check the bass part in the attached recording from 0:12 to 0:28. Flag uncertain octaves and export confirmed notes as MIDI.
- `$stemdesk` Compare the first eight bars of my project against the local reference. Test two kick settings and render the selected mix with stems.
- `$music-production` Assess why the lead loses definition in the chorus. Suggest a reversible test and leave the project unchanged.

Audio analysis runs locally. The tools return measurements and file paths. Keep source recordings, projects, and rendered audio outside this repository.
