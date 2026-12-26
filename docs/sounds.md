# Sounds

<!-- agent-hint
covers: the sound for each character, the pause lengths and custom sound files
source: ovos_tts_plugin_beepspeak/__init__.py, ovos_tts_plugin_beepspeak/res/droid
generated: no
verify: python3 docs/check_examples.py
see: index.md, server.md
-->

This page says which sound the plugin plays for each character.
It also says how to use your own sound files.

```python
from ovos_tts_plugin_beepspeak import BeepSpeak

tts = BeepSpeak(config={})
files, phonemes = tts.sentence_to_files("R2 D2")
```

`files` holds the paths of `R_beep.wav`, `2_beep.wav`, `silence01.wav`, `D_beep.wav` and `2_beep.wav`, in that order.
`phonemes` is `None`.

## Characters

The plugin reads the text one character at a time.
A lower case letter and an upper case letter give the same sound.
The plugin adds no pause between two characters. Only a space adds a silence file.

| Character | Result with the sound files of the package |
| :--- | :--- |
| `A` to `Z` | The sound of the letter |
| `0` to `9` | The sound of the digit |
| `!` `+` `-` | The sound of the mark |
| Space | One silence file |
| `?` `.` `*` | No sound and no warning, because the package has no file for them |
| All other characters | No sound, and a warning in the log |

A letter with an accent, such as `é`, is in the last row. The plugin does not replace it with `e`.

A text such as `?` has no sound file and no space. SoX then gets no input file, and the synthesis fails.

## Pause lengths

The `time_step` value selects one of seven silence files.
The plugin limits the value to the range 0.1 to 0.7.
It cuts the value to one decimal place, so `0.25` selects the same file as `0.2`.

The plugin gives SoX the `channels` and `rate` values before each input file.
SoX uses these values in place of the values in the file header.
With the default values, SoX reads each file as 16000 Hz mono.
Thus the pause in the output is longer than the `time_step` value.

| `time_step` | Silence file | Length in the file header | Length in the output, default `rate` and `channels` |
| :--- | :--- | :--- | :--- |
| `0.1` | `silence01.wav` | 0.10 s | 0.55 s |
| `0.2` | `silence02.wav` | 0.20 s | 1.10 s |
| `0.3` | `silence03.wav` | 0.30 s | 1.65 s |
| `0.4` | `silence04.wav` | 0.40 s | 2.21 s |
| `0.5` | `silence05.wav` | 0.58 s | 3.20 s |
| `0.6` | `silence06.wav` | 0.60 s | 3.31 s |
| `0.7` | `silence07.wav` | 1.29 s | 7.12 s |

`check_examples.py`, in this directory, computes the two length columns from the file headers and the default values.

## Speed and pitch

The sound files of the package have sample rates of 11025, 22050 and 44100 Hz.
The character files are mono, and the silence files are stereo.
The `rate` value applies to every file, so it changes the speed and the pitch of the output.
A higher value gives shorter and higher sounds.

## Voice list

The plugin gives ovos-plugin-manager one voice, `r2d2`, under the language `en`.
The audio does not depend on the language.

## Use your own sound files

Set `sounds` to a directory. The plugin reads these file names from it:

- `A_beep.wav` to `Z_beep.wav`, with an upper case letter
- `0_beep.wav` to `9_beep.wav`
- `!_beep.wav`, `+_beep.wav`, `-_beep.wav`, `?_beep.wav`, `._beep.wav` and `*_beep.wav`
- `silence01.wav` to `silence07.wav`

A character or a space whose file is missing adds nothing to the output.

Use mono WAV files with one sample rate, and set `rate` to that rate. SoX then keeps their speed.

```json
{
  "tts": {
    "module": "ovos-tts-plugin-beepspeak",
    "ovos-tts-plugin-beepspeak": {
      "sounds": "/home/user/my_beeps",
      "rate": "22050"
    }
  }
}
```

---

[Home](index.md) · [Next →](server.md)
