# ovos-tts-plugin-beepspeak

<!-- agent-hint
covers: what the plugin does, the install steps, the configuration keys and one Python example
source: ovos_tts_plugin_beepspeak/__init__.py, pyproject.toml
generated: no
verify: python3 docs/check_examples.py
see: docs/index.md
-->

A text-to-speech plugin for [OpenVoiceOS](https://github.com/OpenVoiceOS) that speaks in R2D2-style beeps instead of words.
It builds the audio from one sound file for each letter and digit of the text.
The sound files are part of the package, and the plugin makes no network request.
It is a TTS plugin for [ovos-plugin-manager](https://github.com/OpenVoiceOS/ovos-plugin-manager).

## Install

The plugin runs the `sox` program (SoX) to join the sound files.
Install SoX with the package manager of your system. On Debian:

```bash
sudo apt-get install sox
```

Then install the plugin in the environment that runs OpenVoiceOS, and restart OpenVoiceOS.
PyPI holds only alpha releases of this package, so the command allows prereleases.

```bash
uv pip install --prerelease=allow ovos-tts-plugin-beepspeak
```

## Configuration

Put this in `mycroft.conf`:

```json
{
  "tts": {
    "module": "ovos-tts-plugin-beepspeak",
    "ovos-tts-plugin-beepspeak": {
      "time_step": 0.1
    }
  }
}
```

All keys are optional.

| Key | Default | Effect |
| :--- | :--- | :--- |
| `time_step` | `0.1` | Selects the silence file for each space. The plugin limits the value to the range 0.1 to 0.7. |
| `sounds` | `res/droid` in the package | The directory that holds the sound files. |
| `rate` | `"16000"` | The sample rate in Hz that SoX gets for each input file and for the output. Give a string. |
| `channels` | `"1"` | The channel count that SoX gets for each input file and for the output. Give a string. |
| `voice` | `r2d2` | A label. It does not select the sound files. |
| `lang` | `en-us` | The language label of the engine. It does not change the audio. |

The `time_step` value is not the length of the pause in seconds. [Sounds](docs/sounds.md) gives the lengths.

## Example

```python
from ovos_tts_plugin_beepspeak import BeepSpeak

tts = BeepSpeak(config={})
tts.get_tts("hello world", "hello.wav")
```

`get_tts` writes `hello.wav` and returns the file name and the phoneme data.
This plugin has no phoneme data, so the second value is `None`.

## Documentation

| Page | What you get there |
| :--- | :--- |
| [Sounds](docs/sounds.md) | Which characters make a sound, how long the pauses are, and how to use your own sound files |
| [Server and container](docs/server.md) | The droid voice over HTTP, with Docker or with ovos-tts-server |
| [TTS plugins, OVOS technical manual](https://openvoiceos.github.io/beta-technical-manual/tts-plugins/) | How to select a TTS plugin in OpenVoiceOS |

## Credits

JarbasAi is the author.
Part of the code was synchronized from `chatterbox-droid-tts` 0.0.1a1, a fork under the chatterbox repositories.

## License

Apache-2.0, as `pyproject.toml` declares.
