"""Compare the tables and the examples of the pages with the source files.

Reads the sources as text, as an AST and as WAV headers. Imports no package code.
"""
import ast
import json
import pathlib
import re
import sys
import tomllib
import wave

ROOT = pathlib.Path(__file__).resolve().parent.parent
README = next(n for n in ("README.md", "Readme.md") if (ROOT / n).is_file())
PACKAGE = ROOT / "ovos_tts_plugin_beepspeak"
SAMPLES = PACKAGE / "res" / "droid"
PAGES = {name: (ROOT / name).read_text(encoding="utf-8")
         for name in (README, "docs/index.md", "docs/sounds.md", "docs/server.md")}

errors = []


def check(label, documented, actual):
    print(f"compared {label}: {actual}")
    if documented != actual:
        errors.append(f"{label}: the page says {documented!r}, the source says {actual!r}")


def table(page, first_header):
    """Body rows of the table whose first header cell is `first_header`."""
    rows, inside = [], False
    for line in PAGES[page].splitlines():
        cells = [c.strip() for c in line.strip().strip("|").split("|")]
        if line.startswith("|") and cells[0] == first_header:
            inside = True
        elif not line.startswith("|"):
            inside = False
        elif inside and not set(cells[0]) <= set(":- "):
            rows.append(cells)
    if not rows:
        errors.append(f"{page}: no table with the header {first_header!r}")
    return rows


tree = ast.parse((PACKAGE / "__init__.py").read_text(encoding="utf-8"))
plugin = next(n for n in tree.body if isinstance(n, ast.ClassDef) and n.name == "BeepSpeak")
init = next(n for n in plugin.body if getattr(n, "name", "") == "__init__")

# config keys and defaults
defaults = {}
for node in ast.walk(init):
    if (isinstance(node, ast.Call) and isinstance(node.func, ast.Attribute)
            and node.func.attr == "get" and ast.unparse(node.func.value) == "self.config"):
        key, default = node.args
        if isinstance(default, ast.Constant):
            defaults[key.value] = str(default.value)
        else:  # join(dirname(__file__), "res", "droid")
            defaults[key.value] = "/".join(a.value for a in default.args[1:])
documented = {r[0].strip("`"): re.search(r"`([^`]*)`", r[1]).group(1).strip('"')
              for r in table(README, "Key")}
check("config keys and defaults", documented, defaults)

# entry point name in every mycroft.conf block
entry_points = tomllib.loads((ROOT / "pyproject.toml").read_text())["project"]["entry-points"]
name = next(iter(entry_points["opm.tts"]))
for page, text in PAGES.items():
    for block in re.findall(r"```json\n(.*?)```", text, re.S):
        tts = json.loads(block)["tts"]
        check(f"{page} module name", tts["module"], name)
        unknown = sorted(set(tts[name]) - set(defaults))
        check(f"{page} unknown config keys", unknown, [])
    for imported in re.findall(r"from ovos_tts_plugin_beepspeak import (\w+)", text):
        classes = [n.name for n in tree.body if isinstance(n, ast.ClassDef)]
        check(f"{page} imported class", imported in classes, True)

# time_step range
bounds = sorted({n.comparators[0].value for n in ast.walk(init)
                 if isinstance(n, ast.Compare) and isinstance(n.comparators[0], ast.Constant)})
for page in (README, "docs/sounds.md"):
    said = re.search(r"range (\d\.\d) to (\d\.\d)", PAGES[page])
    check(f"{page} time_step range", [float(v) for v in said.groups()] if said else None, bounds)

# characters and sound files
method = next(n for n in plugin.body if getattr(n, "name", "") == "beep_speak")
valid = next(ast.literal_eval(n.value) for n in method.body
             if isinstance(n, ast.Assign) and n.targets[0].id == "valid")
with_file = sorted(p.name.removesuffix("_beep.wav") for p in SAMPLES.glob("*_beep.wav"))
silences = sorted(p.name for p in SAMPLES.glob("silence*.wav"))
marks = {r[0]: re.findall(r"`([^`]+)`", r[0]) for r in table("docs/sounds.md", "Character")}
marks = [m for m in marks.values() if m and all(len(c) == 1 and not c.isalnum() for c in m)]
check("punctuation with a sound file", sorted(marks[0]) if marks else None,
      sorted(c for c in with_file if not c.isalnum()))
check("accepted punctuation without a file", sorted(marks[1]) if len(marks) > 1 else None,
      sorted(set(valid) - set(with_file)))
check("letters and digits with a file", "".join(c for c in with_file if c.isalnum()),
      "0123456789ABCDEFGHIJKLMNOPQRSTUVWXYZ")
total = re.search(r"holds (\d+) sound files", PAGES["docs/index.md"])
check("number of sound files", int(total.group(1)) if total else None, len(with_file) + len(silences))

# the sentence_to_files example
sentence = re.search(r'sentence_to_files\("([^"]*)"\)', PAGES["docs/sounds.md"]).group(1)
files = ["silence01.wav" if c == " " else f"{c.upper()}_beep.wav" for c in sentence]
said = re.search(r"`files` holds the paths of (.*?), in that order", PAGES["docs/sounds.md"]).group(1)
check("sentence_to_files example", re.findall(r"`([^`]+)`", said), files)

# pause lengths and sample rates
rate, channels = int(defaults["rate"]), int(defaults["channels"])
rows = []
for index, filename in enumerate(silences, start=1):
    with wave.open(str(SAMPLES / filename)) as wav:
        frames, file_rate, file_channels = wav.getnframes(), wav.getframerate(), wav.getnchannels()
    # SoX gets -c and -r for each input, so it reads the samples with those values
    rows.append([f"`{index / 10}`", f"`{filename}`", f"{frames / file_rate:.2f} s",
                 f"{frames * file_channels / channels / rate:.2f} s"])
check("pause table", table("docs/sounds.md", "`time_step`"), rows)

rates, speech_channels, silence_channels = set(), set(), set()
for path in SAMPLES.glob("*.wav"):
    with wave.open(str(path)) as wav:
        rates.add(wav.getframerate())
        (silence_channels if path.name.startswith("silence") else speech_channels).add(wav.getnchannels())
said = re.search(r"sample rates of (\d+), (\d+) and (\d+) Hz", PAGES["docs/sounds.md"])
check("sample rates", [int(v) for v in said.groups()] if said else None, sorted(rates))
check("channels (character files, silence files)", (speech_channels, silence_channels), ({1}, {2}))

# the voice list that ovos-plugin-manager reads
config = next(n.value for n in tree.body
              if isinstance(n, ast.Assign) and n.targets[0].id == "BeepSpeakTTSPluginConfig")
langs = ast.literal_eval(config.generators[0].iter)
voices = [ast.literal_eval(v.values[0]) for v in config.value.elts]
said = re.search(r"one voice, `(\w+)`, under the language `(\w+)`", PAGES["docs/sounds.md"])
check("voice list", [[said.group(1)], [said.group(2)]] if said else None, [voices, langs])

# server: port and image tags
dockerfile = (ROOT / "Dockerfile").read_text()
port = re.search(r"^EXPOSE (\d+)", dockerfile, re.M).group(1)
server = PAGES["docs/server.md"]
check("ports in docs/server.md", sorted(set(re.findall(r"(?:localhost:|-p )(\d+)", server))), [port])
workflow = (ROOT / ".github" / "workflows" / "docker.yml").read_text()
pushed = set(re.findall(r"type=raw,value=(\w+)", workflow))
for page, text in PAGES.items():
    for tag in re.findall(r"ghcr\.io/openvoiceos/ovos-tts-plugin-beepspeak:(\w+)", text):
        check(f"{page} image tag pushed by docker.yml", tag in pushed, True)
compose = (ROOT / "docker-compose.yml").read_text()
tag = re.search(r"image: \S+:(\w+)", compose).group(1)
said = re.search(r"names the `(\w+)` tag", server)
check("tag in docker-compose.yml", said.group(1) if said else None, tag)

for error in errors:
    print("FAIL", error, file=sys.stderr)
print(f"differences: {len(errors)}")
sys.exit(1 if errors else 0)
