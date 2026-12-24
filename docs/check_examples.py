#!/usr/bin/env python3
"""Compare the tables and names of the docs pages with the source files.

Reads the sources as text and as an AST. Imports only the standard library.
The shell and Python blocks are not run: they need a synthesis program,
Docker or a server. The Python blocks are parsed against the source.
"""
import ast
import json
import re
import sys
import tomllib
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
errors = []


def read(path):
    return (ROOT / path).read_text(encoding="utf-8")


def same(what, documented, source):
    print(f"compared {what}: {source}")
    if documented != source:
        errors.append(f"{what}: docs {documented!r}, source {source!r}")


def rows(page, header):
    """Cells of the table of `page` whose header row starts with `header`."""
    lines = read(page).splitlines()
    start = next(i for i, l in enumerate(lines) if l.startswith(f"| {header} |"))
    out = []
    for line in lines[start + 2:]:
        if not line.startswith("|"):
            break
        out.append([c.strip() for c in line.strip("|").split("|")])
    return out


def ticked(text):
    return re.findall(r"`([^`]+)`", text)


def blocks(page, lang):
    return re.findall(rf"^```{lang}\n(.*?)^```", read(page), re.S | re.M)


tree = ast.parse(read("ovos_tts_plugin_pico/__init__.py"))
top = {n.name: n for n in tree.body if isinstance(n, (ast.FunctionDef, ast.ClassDef))}
methods = {c: {n.name: n for n in top[c].body if isinstance(n, ast.FunctionDef)}
           for c in ("PicoTTS", "PicoTTSValidator")}

# the six voices
voices = next(ast.literal_eval(n.value)
              for n in ast.walk(methods["PicoTTSValidator"]["validate_lang"])
              if isinstance(n, ast.Assign) and n.targets[0].id == "voices")
returned = {n.value.value for n in ast.walk(top["get_voice_from_lang"])
            if isinstance(n, ast.Return)}
same("voices returned by get_voice_from_lang", sorted(voices), sorted(returned))
key_rows = {ticked(r[0])[0]: r for r in rows("README.md", "Key")}
same("README voice row", ticked(key_rows["voice"][2]), voices)
intro = read("docs/voices.md").split("## Voice of each language")[0]
same("voices.md voice list", [v for v in ticked(intro) if v in voices], voices)
same("README keys", sorted(key_rows), ["lang", "voice"])
derived = next(ast.unparse(n.value) for n in ast.walk(methods["PicoTTS"]["__init__"])
               if isinstance(n, ast.Assign) and ast.unparse(n.targets[0]) == "self.voice")
same("source of the default voice", derived, "get_voice_from_lang(self.lang)")
same("README voice default", key_rows["voice"][1], "from `lang`")
# ovos-plugin-manager sets this default, so no file of this repository holds it
same("README lang default", key_rows["lang"][1], "the global `lang`")

# language -> voice, from the prefix tests of get_voice_from_lang
prefixes, english, gb_marks = {}, (), []
for branch in top["get_voice_from_lang"].body:
    prefix = branch.test.args[0].value
    if isinstance(branch.body[0], ast.Return):
        prefixes[prefix] = branch.body[0].value.value
    else:
        inner = branch.body[0]
        gb_marks = [v.left.value for v in inner.test.values]
        english = (inner.body[0].value.value, inner.orelse[0].value.value)
        prefixes[prefix] = None
supported = {v.split("-")[0] for v in voices}


def voice_of(tag):
    primary = tag.split("-")[0]
    if primary not in supported:
        return "not supported"
    if prefixes[primary] is None:
        return english[0] if any(m in tag.lower() for m in gb_marks) else english[1]
    return prefixes[primary]


for language, voice in rows("docs/voices.md", "Language"):
    same(f"voice of {language}", voice.strip("`"), voice_of(language))
same("marks of British English",
     ticked(re.search(r"tag that contains (.*?) gets", read("docs/voices.md"))[1]), gb_marks)

# the advertised configurations
config = next(n.value for n in tree.body
              if isinstance(n, ast.Assign) and n.targets[0].id == "PicoTTSPluginConfig")
advertised = ast.literal_eval(config.generators[0].iter)
page = read("docs/voices.md")
listed = re.search(r"one voice configuration for each of (.*?)\.\n", page)[1]
same("advertised languages", sorted(ticked(listed)), sorted(advertised))
meta_node = dict(zip((k.value for k in config.value.elts[0].keys), config.value.elts[0].values))
meta = {k.value: v.value for k, v in zip(meta_node["meta"].keys, meta_node["meta"].values)
        if isinstance(v, ast.Constant)}
stated = re.search(r"gender `(\w+)`, the `(\w+)` mark and the priority (\d+)", page)
same("advertised gender and priority", (stated[1], int(stated[3])),
     (meta["gender"], meta["priority"]))
same("offline mark", meta[stated[2]], True)

# the programs, their order and their command lines
init = methods["PicoTTS"]["__init__"]
programs = {n.targets[0].attr: n.value.args[0].value for n in ast.walk(init)
            if isinstance(n, ast.Assign) and isinstance(n.value, ast.Call)
            and getattr(n.value.func, "id", "") == "find_executable"}
chain = next(n for n in methods["PicoTTS"]["get_tts"].body
             if isinstance(n, ast.If) and isinstance(n.test, ast.Attribute))
order = []
while True:
    order.append((chain.test.attr, chain.body[0].value.func.attr))
    if not isinstance(chain.orelse[0], ast.If):
        attr = (set(programs) - {a for a, _ in order}).pop()
        order.append((attr, chain.orelse[0].value.func.attr))
        break
    chain = chain.orelse[0]

NAMES = {"voice": "<voice>", "wav_file": "<wav_file>", "sentence": "<text>"}
commands = []
for attr, method in order:
    argv = next(n.args[0] for n in ast.walk(methods["PicoTTS"][method])
                if isinstance(n, ast.Call) and getattr(n.func, "attr", "") in ("call", "Popen"))
    words = [programs[a.attr] if isinstance(a, ast.Attribute)
             else a.value if isinstance(a, ast.Constant)
             else NAMES[a.id] for a in argv.elts]
    commands.append([str(len(commands) + 1), programs[attr], " ".join(words)])
same("programs table",
     [[r[0], r[1].strip("`"), r[2].strip("`")] for r in rows("docs/programs.md", "Order")],
     commands)

params = next(ast.literal_eval(n.args[0]) for n in ast.walk(methods["PicoTTS"]["get_picotts"])
              if isinstance(n, ast.Call) and getattr(n.func, "attr", "") == "setparams")
wav = re.search(r"WAV file of (\d+) kHz, (\d+) bits and (\w+) channel", read("docs/programs.md"))
same("pico-tts WAV format", (int(wav[1]) * 1000, int(wav[2]) // 8, {"one": 1}[wav[3]]),
     (params[2], params[1], params[0]))

message = next(n.exc.args[0].value for n in ast.walk(init) if isinstance(n, ast.Raise))
same("error message", re.search(r"with the message `(.*?)`", read("docs/programs.md"))[1], message)

# entry points and the configuration block
entry_points = tomllib.loads(read("pyproject.toml"))["project"]["entry-points"]
module = list(entry_points["opm.tts"])[0]
for block in blocks("README.md", "json"):
    tts = json.loads(block)["tts"]
    same("mycroft.conf module", tts["module"], module)
    same("mycroft.conf block", tts[module], {})
same("opm.tts.config group", "opm.tts.config" in entry_points, True)

# the container
dockerfile = read("Dockerfile")
port = re.search(r"^EXPOSE (\d+)", dockerfile, re.M)[1]
docker = read("docs/docker.md")
same("ports in docker.md", set(re.findall(r"(?:localhost:|-p |:)(\d{4})\b", docker)) |
     set(re.findall(r"on port (\d+)", docker)), {port})
same("PICO_VOICE default", re.search(r"The default is `(.*?)`", docker)[1],
     re.search(r"^ARG PICO_VOICE=(\S+)", dockerfile, re.M)[1])
same("server engine", f'"--engine", "{module}"' in dockerfile, True)
workflow = read(".github/workflows/docker.yml")
same("dev image tag", "value=dev,enable=${{ github.ref == 'refs/heads/dev' }}" in workflow, True)
same("latest image tag of master", "value=latest,enable=${{ github.ref == 'refs/heads/master' }}" in workflow, True)
same("published image in docker.md",
     set(re.findall(r"ghcr\.io/([\w/-]+:[\w.-]+)", docker)), {f"openvoiceos/{module}:dev"})
same("compose image tag", re.search(r"docker-compose\.yml\) names the `(\w+)` tag", docker)[1],
     re.search(r"image: \S+:(\S+)", read("docker-compose.yml"))[1])

# the Python examples name things that exist in the source
get_tts_args = [a.arg for a in methods["PicoTTS"]["get_tts"].args.args]
package = entry_points["opm.tts"][module].split(":")[0]
# ovos-plugin-manager defines synth, so no file of this repository holds it
callable_names = {"PicoTTS", "get_tts", "synth"}
for name in ("README.md", "docs/python.md"):
    for block in blocks(name, "python"):
        for node in ast.walk(ast.parse(block)):
            if isinstance(node, ast.ImportFrom):
                same(f"{name} import", (node.module, [a.name for a in node.names if a.name in top]),
                     (package, [a.name for a in node.names]))
            if isinstance(node, ast.Call):
                called = getattr(node.func, "attr", getattr(node.func, "id", ""))
                same(f"{name} call of {called}", called in callable_names, True)
                for k in node.keywords:
                    if called != "PicoTTS":
                        same(f"{name} {called} keyword", k.arg if k.arg in get_tts_args else None, k.arg)
                    if k.arg == "voice":
                        same(f"{name} {called} voice", k.value.value in voices, True)

# the names in the shell commands
project = tomllib.loads(read("pyproject.toml"))["project"]["name"]
same("installed package", re.findall(r"^uv pip install .*?(\S+)$", read("README.md"), re.M), [project])
build_arg = re.search(r"^ARG (\w+)=", dockerfile, re.M)[1]
same("build argument", set(re.findall(r"--build-arg (\w+)=|`(\w+)` build argument", docker)),
     {(build_arg, ""), ("", build_arg)})

print("NOT_RUN: the bash blocks (install, Docker, server) and the python blocks "
      "(they need a synthesis program)")
for error in errors:
    print("DIFFERENT", error)
print(f"differences: {len(errors)}")
sys.exit(1 if errors else 0)
