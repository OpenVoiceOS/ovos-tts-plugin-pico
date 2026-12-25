# ovos-tts-plugin-pico

<!-- agent-hint
covers: what the plugin does, install, configuration keys, one Python example
source: ovos_tts_plugin_pico/__init__.py, pyproject.toml
generated: no
verify: python3 docs/check_examples.py
see: docs/index.md
-->

This [OpenVoiceOS](https://github.com/OpenVoiceOS) text-to-speech plugin speaks with [PicoTTS](https://github.com/ihuguet/picotts).
A program on the device makes the audio, so it needs no network connection and no API key.
It has voices for German, English, Spanish, French and Italian.

## Install

```bash
uv pip install --prerelease=allow ovos-tts-plugin-pico
```

Run this command in the environment that runs OpenVoiceOS, then restart OpenVoiceOS.
The `--prerelease=allow` flag is necessary, because these pages describe prerelease code.
The stable release 0.0.3.post1 runs only `pico2wave`.

The plugin also needs one of three programs: `nanotts`, `pico2wave` or `pico-tts`.
On Ubuntu or a Raspberry Pi, these packages give `pico2wave`:

```bash
sudo apt-get install libttspico0 libttspico-utils
```

You can also build the engine from [source](https://github.com/ihuguet/picotts).

## Configuration

Set the plugin in `mycroft.conf`:

```json
{
  "tts": {
    "module": "ovos-tts-plugin-pico",
    "ovos-tts-plugin-pico": {}
  }
}
```

The two keys below go in the `ovos-tts-plugin-pico` block.

| Key | Default | Effect |
|---|---|---|
| `voice` | from `lang` | Selects the voice: `de-DE`, `en-GB`, `en-US`, `es-ES`, `fr-FR` or `it-IT`. |
| `lang` | the global `lang` | Sets the default voice. |

The configured language must be German, English, Spanish, French or Italian.
With a different language, the plugin does not load, also when you set `voice`.

A request in a different language does not change the voice.
OpenVoiceOS speaks the reply with the configured voice.
[Issue #46](https://github.com/OpenVoiceOS/ovos-tts-plugin-pico/issues/46) tracks this limit.

## Example

```python
from ovos_tts_plugin_pico import PicoTTS

tts = PicoTTS(config={"lang": "en-US"})
wav_file, phonemes = tts.get_tts("hello world", "hello.wav")
```

`wav_file` is the path that you gave.
`phonemes` is `None`, because the plugin returns no phonemes.

## Documentation

| Page | What you get there |
|---|---|
| [Voices and languages](docs/voices.md) | The voice that each language gets, and which voice speaks. |
| [Synthesis programs](docs/programs.md) | The program that the plugin runs, and what to check when you get no audio. |
| [Use from Python](docs/python.md) | Calls with a language or a voice. |
| [Docker image](docs/docker.md) | The plugin as an HTTP server in a container. |
| [TTS plugins in the OVOS technical manual](https://openvoiceos.github.io/beta-technical-manual/tts-plugins/) | How to select a TTS plugin and change the voice. |

## License

Apache-2.0. See [LICENSE](LICENSE).
