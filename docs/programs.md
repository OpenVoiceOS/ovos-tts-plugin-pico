# Synthesis programs

<!-- agent-hint
covers: the three programs, their order, their command lines, and the failure cases
source: ovos_tts_plugin_pico/__init__.py
generated: no
verify: python3 docs/check_examples.py
see: docs/python.md
-->

The plugin makes no audio itself: it runs a program on the device.
This page tells you which program it runs and what to check when you get no audio.

## Order

The plugin searches the `PATH` when it loads.
It uses the first program of this table that it finds.
No configuration key selects the program.

| Order | Program | Command |
|---|---|---|
| 1 | `nanotts` | `nanotts -v <voice> -o <wav_file> <text>` |
| 2 | `pico2wave` | `pico2wave -l <voice> -w <wav_file> <text>` |
| 3 | `pico-tts` | `pico-tts -l <voice>` |

`pico-tts` reads the text from its standard input and writes raw audio to its standard output.
The plugin puts this audio in a WAV file of 16 kHz, 16 bits and one channel.

## No program

When the plugin finds no program, it raises `RuntimeError` with the message `pico2wave/pico-tts executable not found`.
Install a program, then restart OpenVoiceOS.

## No audio

The plugin does not check the exit status of the program.
When the program fails, the plugin reports no error of its own.
Run the command of the table in a terminal, with your voice and a short text.

## Text

The plugin declares no SSML tags.
OpenVoiceOS removes SSML tags from a reply before the synthesis.
The plugin has no key for the speed or the pitch.

---

[← Prev](voices.md) · [Home](index.md) · [Next →](python.md)
