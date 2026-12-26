# Server and container

<!-- agent-hint
covers: the Docker image, the compose file, ovos-tts-server flags and HTTP routes
source: Dockerfile, docker-compose.yml, .github/workflows/docker.yml
generated: no
verify: python3 docs/check_examples.py
see: index.md, sounds.md
-->

This page shows how to serve the droid voice over HTTP with [ovos-tts-server](https://github.com/OpenVoiceOS/ovos-tts-server).

## Run the container

```bash
docker run -p 9666:9666 ghcr.io/openvoiceos/ovos-tts-plugin-beepspeak:dev
```

In a second terminal, get the audio of one word:

```bash
curl -o hello.wav http://localhost:9666/synthesize/hello
```

The image holds SoX, the plugin with its sound files, and ovos-tts-server.
The server starts with `--cache` and listens on port 9666.
The `docker` workflow pushes the `dev` tag from the `dev` branch.

## Build the image

```bash
git clone https://github.com/OpenVoiceOS/ovos-tts-plugin-beepspeak
cd ovos-tts-plugin-beepspeak
docker build -t ovos-tts-plugin-beepspeak .
docker run -p 9666:9666 ovos-tts-plugin-beepspeak
```

The `BEEP_VOICE` build argument sets the `voice` key. This key does not change the audio.

## Compose

`docker-compose.yml` names the `latest` tag. The `docker` workflow pushes this tag from the `master` branch and not from the `dev` branch.
Before a stable release, the registry can have no `latest` tag.
When the tag is missing, change the `image` line to `ghcr.io/openvoiceos/ovos-tts-plugin-beepspeak:dev` or to the name of your own build.
Then start the container:

```bash
docker compose up
```

The compose file checks the health of the container with the `/status` route.

## Change a setting in the container

The image reads `/home/ovos/.config/mycroft/mycroft.conf`.
To change a key, mount your own file there. Keep the `tts` block from the [README](https://github.com/OpenVoiceOS/ovos-tts-plugin-beepspeak#configuration).

```bash
docker run -p 9666:9666 -v "$PWD/mycroft.conf:/home/ovos/.config/mycroft/mycroft.conf:ro" ghcr.io/openvoiceos/ovos-tts-plugin-beepspeak:dev
```

## Run the server without Docker

Install SoX first. Then install the plugin and the server, and start the server:

```bash
uv pip install --prerelease=allow ovos-tts-plugin-beepspeak ovos-tts-server
ovos-tts-server --engine ovos-tts-plugin-beepspeak --cache
```

| Flag | Default | Effect |
| :--- | :--- | :--- |
| `--engine` | none | The name of the TTS plugin |
| `--host` | `0.0.0.0` | The address that the server listens on |
| `--port` | `9666` | The port |
| `--cache` | off | Keeps the audio cache across restarts |

## Routes

| Route | It returns |
| :--- | :--- |
| `GET /status` | The plugin name, the language and the `voice` value |
| `GET /synthesize/{utterance}` | The audio as a WAV file |
| `GET /v2/synthesize?utterance=...` | The audio as a WAV file |

The server also has routes that are compatible with other TTS services, ElevenLabs among them.
The [ovos-tts-server README](https://github.com/OpenVoiceOS/ovos-tts-server#readme) lists them.

---

[← Prev](sounds.md) · [Home](index.md)
