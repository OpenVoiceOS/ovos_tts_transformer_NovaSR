"""Compare the documented names and values with the source. Standard library only."""
import ast
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PLUGIN = (ROOT / "ovos_tts_transformer_NovaSR" / "__init__.py").read_text()
SETUP = (ROOT / "setup.py").read_text()
README = (ROOT / "README.md").read_text()
PAGE = (ROOT / "docs" / "audio-processing.md").read_text()

nodes = list(ast.walk(ast.parse(PLUGIN)))
calls = [n for n in nodes if isinstance(n, ast.Call) and isinstance(n.func, ast.Attribute)]
keywords = {k.arg: k.value.value for n in calls for k in n.keywords
            if isinstance(k.value, ast.Constant)}
init = next(n for n in nodes if isinstance(n, ast.FunctionDef) and n.name == "__init__")
defaults = dict(zip([a.arg for a in init.args.args][-len(init.args.defaults):],
                    [d.value for d in init.args.defaults]))
half = next(n.value.value for n in nodes
            if isinstance(n, ast.Assign) and getattr(n.targets[0], "id", None) == "half")
default_sr = next(n.args[1].value for n in calls
                  if n.func.attr == "get" and n.args[0].value == "sr")
skip_sr = next(n.comparators[0].value for n in nodes
               if isinstance(n, ast.Compare) and getattr(n.left, "id", None) == "sr")
old, new = next([a.value for a in n.args] for n in calls if n.func.attr == "replace")

group = next(v for k, v in zip(*[(d.keys, d.values) for d in ast.walk(ast.parse(SETUP))
                                  if isinstance(d, ast.Dict)][0])
             if k.value == "opm.transformer.tts")
entry_point, target = group.value.split("=")
class_name = target.split(":")[1]


def rows(text, heading):
    section = text.split(f"## {heading}\n", 1)[1].split("\n## ", 1)[0]
    table = [line for line in section.splitlines() if line.startswith("|")][2:]
    cells = [[cell.strip() for cell in line.strip("|").split("|")] for line in table]
    return [[re.sub(r"^`([^`]*)`$", r"\1", cell) for cell in row] for row in cells]


errors = []


def same(what, documented, source):
    print(f"{what}: documented {documented!r}, source {source!r}")
    if documented != source:
        errors.append(what)


same("fixed values", dict(rows(PAGE, "Fixed values")), {
    "Priority": str(defaults["priority"]),
    "Half precision (`half`)": str(half),
    "Input sample rate when the context has no `sr`": str(default_sr),
    "Context `sr` that skips the file": str(skip_sr),
    "Output sample rate": str(keywords["sample_rate"]),
    "Output sample width in bytes": str(keywords["sample_width"]),
})

paths = rows(PAGE, "Output path")
same("output paths", [out for _, out in paths], [src.replace(old, new) for src, _ in paths])

for name, text in (("README.md", README), ("audio-processing.md", PAGE)):
    for block in re.findall(r"```json\n(.*?)```", text, re.S):
        section = json.loads(block)["tts_transformers"]
        names = [k for k in section if k != "order"] + section.get("order", [])
        same(f"plugin names in {name}", sorted(set(names)), [entry_point])

example = re.search(r"```python\n(.*?)```", README, re.S).group(1)
same("example import", re.search(r"^from (\S+) import (\S+)$", example, re.M).groups(),
     (target.split(":")[0], class_name))
call = re.search(r'transform\("([^"]+)"\)', example).group(1)
same("example output", re.search(r"print\(path\)  # (\S+)", example).group(1),
     call.replace(old, new))
same("README priority", re.search(r"has priority `(\d+)`", README).group(1),
     str(defaults["priority"]))

print("FAIL: " + ", ".join(errors) if errors else "OK")
sys.exit(1 if errors else 0)
