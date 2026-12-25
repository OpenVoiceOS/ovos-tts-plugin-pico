# Docker image

<!-- agent-hint
covers: the container image that serves the plugin with ovos-tts-server
source: Dockerfile, docker-compose.yml, .github/workflows/docker.yml
generated: no
verify: python3 docs/check_examples.py
see: README.md
-->

The [Dockerfile](../Dockerfile) serves the plugin with [ovos-tts-server](https://github.com/OpenVoiceOS/ovos-tts-server) on port 9666.
The image holds `pico2wave`, so the server makes audio with no network connection and no API key.

## Build and run

Run these commands in a clone of the repository:

```bash
docker build -t pico-tts .
docker run -p 9666:9666 pico-tts
```

Then ask the server for a sentence:

```bash
curl "http://localhost:9666/synthesize/hello%20world" --output hello.wav
```

`http://localhost:9666/status` shows the plugin, the languages and the configured voice.

## Voice

The `PICO_VOICE` build argument sets the voice of the image.
The default is `en-US`.
The values are the six [voices](voices.md).

```bash
docker build --build-arg PICO_VOICE=de-DE -t pico-tts .
```

For one request, the `voice` parameter selects a different voice:

```bash
curl "http://localhost:9666/synthesize/Hallo%20Welt?voice=de-DE" --output hallo.wav
```

The `lang` parameter does not change the voice.
[Issue #46](https://github.com/OpenVoiceOS/ovos-tts-plugin-pico/issues/46) tracks this limit.

## Published image

A push to the `dev` branch builds `ghcr.io/openvoiceos/ovos-tts-plugin-pico:dev` and publishes it.

```bash
docker run -p 9666:9666 ghcr.io/openvoiceos/ovos-tts-plugin-pico:dev
```

[docker-compose.yml](../docker-compose.yml) names the `latest` tag.
A push to the `dev` branch does not publish that tag.
To run the image of the `dev` branch with this file, change `latest` to `dev`.
To run your own build with this file, replace the `image:` line with `build: .`.

---

[← Prev](python.md) · [Home](index.md)
