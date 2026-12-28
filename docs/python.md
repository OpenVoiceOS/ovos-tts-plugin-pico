# Use from Python

<!-- agent-hint
covers: direct calls of PicoTTS with a language or a voice
source: ovos_tts_plugin_pico/__init__.py
generated: no
verify: python3 docs/check_examples.py
see: docs/voices.md
-->

This page shows calls of the plugin class without OpenVoiceOS.
You need one of the [synthesis programs](programs.md).

## A language or a voice for one sentence

```python
from ovos_tts_plugin_pico import PicoTTS

tts = PicoTTS(config={"lang": "en-US"})
tts.get_tts("Hallo Welt", "hallo.wav", lang="de-DE")
tts.get_tts("hello world", "hello.wav", voice="en-GB")
```

`get_tts` selects the voice in this order:

1. The `voice` argument, when it is not empty and not `default`.
2. The voice of the `lang` argument.
3. The voice that the plugin took when it loaded.

Start the `lang` value with a lower-case language code, such as `de-DE` or `de-de`.
For a language without a voice, the plugin uses the third choice.

## synth

The `synth` method of the base class adds a cache.
The cache and the synthesis program use the same voice.
You can select a voice by language or pass a specific voice:

```python
audio, phonemes = tts.synth("Hallo Welt", lang="de-DE")
audio, phonemes = tts.synth("Hello", lang="en-US", voice="en-GB")
```

## Language check

The plugin factory of `ovos-plugin-manager` checks the language and the program.
It raises `ValueError` for a language that has no voice.
A direct call of `PicoTTS` does not check the language.
With such a language and no `voice`, the plugin gives the program the word `default` as the voice.

---

[← Prev](programs.md) · [Home](index.md) · [Next →](docker.md)
