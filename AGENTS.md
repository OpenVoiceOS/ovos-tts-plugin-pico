# AGENTS.md: ovos-tts-plugin-pico

An OpenVoiceOS text-to-speech plugin that runs `nanotts`, `pico2wave` or `pico-tts` on the device.

## Map

| Path | Holds |
|---|---|
| `ovos_tts_plugin_pico/__init__.py` | `PicoTTS`, `PicoTTSValidator`, `PicoTTSPluginConfig`, `get_voice_from_lang` |
| `ovos_tts_plugin_pico/version.py` | The version, written by the release workflows |
| `pyproject.toml` | Metadata, dependencies, the `opm.tts` and `opm.tts.config` entry points |
| `test/test_tts.py`, `test/test_validator.py` | Unit tests of the voice mapping, the synthesis and the validator |
| `test/end2end/test_tts_intelligibility.py` | Speech is synthesised, transcribed and compared with the input |
| `test/license_tests.py` | A license check of the dependencies, which no workflow runs |
| `Dockerfile`, `docker-compose.yml` | The plugin in `ovos-tts-server` on port 9666 |
| `docs/` | User documentation and `check_examples.py` |

## Setup

```bash
sudo apt-get install libttspico-utils
uv venv
uv pip install --python .venv/bin/python --prerelease=allow -e '.[test]'
```

## Test and lint

```bash
# .github/workflows/tts-intelligibility.yml (push and pull request to dev)
TTS_MAX_WER=0.5 .venv/bin/python -m pytest test/end2end/test_tts_intelligibility.py
# .github/workflows/lint.yml
ruff check
# no workflow runs the unit tests; test_tts.py needs a synthesis program
.venv/bin/python -m pytest test/test_tts.py test/test_validator.py
# documentation against the source
python3 docs/check_examples.py
```

`.github/workflows/build-tests.yml` builds and installs the package and runs no tests.
`.github/workflows/opm-check.yml` checks that `ovos-plugin-manager` detects the plugin.

## Rules

- `validate_lang` raises `ValueError` for a language other than de, en, es, fr and it (`test_validator.py`).
- `validate_connection` raises `RuntimeError` only when all three programs are missing (`test_validator.py`).
- `get_voice_from_lang` maps `en-gb` and `en-uk` to `en-GB` (`test_tts.py`).

For each change:

- A change of a voice, a key, a program or the Dockerfile default needs the matching page in `docs/`.
- Do not edit `version.py`. The release workflows set it.
- Work on a branch from `dev` and open the pull request against `dev`. `master` holds stable releases.
- Use conventional commit messages.
