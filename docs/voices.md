# Voices and languages

<!-- agent-hint
covers: the six voices, the voice of each language, and the choice of voice for a sentence
source: ovos_tts_plugin_pico/__init__.py
generated: no
verify: python3 docs/check_examples.py
see: docs/python.md
-->

This page tells you which voice the plugin uses.
The plugin knows six voice names:
`de-DE`, `en-GB`, `en-US`, `es-ES`, `fr-FR` and `it-IT`.

## Voice of each language

When you set no `voice`, the plugin derives it from the configured language.

| Language | Voice |
|---|---|
| pt-PT | not supported |
| pt-BR | not supported |
| es-CO | `es-ES` |
| fr-FR | `fr-FR` |
| it-IT | `it-IT` |
| de-DE | `de-DE` |
| nl-NL | not supported |
| da-DK | not supported |
| kab | not supported |
| hi-IN | not supported |
| bn-IN | not supported |
| mwr | not supported |
| en-GB | `en-GB` |
| en-US | `en-US` |
| es-ES | `es-ES` |

Every German, Spanish, French or Italian tag gets the one voice of its language.
An English tag that contains `gb` or `uk` gets `en-GB`.
Every other English tag gets `en-US`.

## Which voice speaks

The plugin reads the voice one time, when it loads.
It takes the `voice` key.
When the key is empty or `default`, it derives the voice from the configured language.
The plugin does not check the value of `voice`.

For each sentence, an explicit voice has priority over the requested language.
If the voice is missing, empty or `default`, the plugin selects the voice for the requested language.
If a message is available and the caller omits `lang`, the session language supplies the requested language.
If the request has no language or the language has no Pico voice, the plugin uses the configured voice.

## Voices that the plugin advertises

The plugin lists one voice configuration for each of `de`, `en`, `es`, `fr` and `it`.
Tools of `ovos-plugin-manager` read this list from the `opm.tts.config` entry point.
Each configuration has the gender `female`, the `offline` mark and the priority 60.

---

[Home](index.md) · [Next →](programs.md)
