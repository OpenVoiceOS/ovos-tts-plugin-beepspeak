# AGENTS.md

A TTS plugin for OpenVoiceOS that turns text into R2D2-style beeps.
It is one class and a directory of WAV files.

## Map

| Path | What it holds |
| :--- | :--- |
| `ovos_tts_plugin_beepspeak/__init__.py` | `BeepSpeak` (a `ConcatTTS`), `BeepSpeakValidator`, `BeepSpeakTTSPluginConfig` |
| `ovos_tts_plugin_beepspeak/res/droid/` | One WAV file for each character, and `silence01.wav` to `silence07.wav` |
| `ovos_tts_plugin_beepspeak/version.py` | The version block that the release workflows write |
| `pyproject.toml` | Dependencies and the `opm.tts` and `opm.tts.config` entry points |
| `Dockerfile`, `docker-compose.yml` | The ovos-tts-server image on port 9666 |
| The README, `docs/` | User documentation. `docs/check_examples.py` checks it against the code |

`ConcatTTS` and `TTS` are in `ovos-plugin-manager` (`ovos_plugin_manager/templates/tts.py`).
`ConcatTTS.concat` builds the `sox` command line, so read it before you change `rate` or `channels`.

## Setup

```bash
uv venv
uv pip install --python .venv/bin/python --prerelease=allow -e .
```

The `sox` program must be on the `PATH` to synthesize.

## Checks

The repository has no test suite. The workflows in `.github/workflows/` run these checks on a pull request:

| Workflow | What it runs |
| :--- | :--- |
| `build-tests.yml` | `uv build` and an install of the wheel, with no tests (`test_path` is empty) |
| `lint.yml` | `ruff check . --exclude _gh_automations` (report only) and actionlint (a finding fails the job) |
| `opm-check.yml` | The plugin entry point check |
| `repo-health.yml` | Required files and the version block |
| `license_check.yml`, `pip_audit.yml` | Dependency licenses and known vulnerabilities |
| `release-preview.yml` | A preview of the next version |
| `docker.yml` | An image build, when the pull request changes a file in its `paths` list |

Local commands:

```bash
uv build
uvx ruff check .
python3 docs/check_examples.py
```

## Rules

- Do not edit `version.py` by hand. Keep its `START_VERSION_BLOCK` and `END_VERSION_BLOCK` markers.
- Give each pull request title a conventional commit prefix. The release workflows use it.
- `readme` in `pyproject.toml` must name the README file that exists. setuptools gives only a warning for a missing file, and the PyPI page then has no description.
- Run `python3 docs/check_examples.py` after you change a default, a sound file, the Docker files or a table.
