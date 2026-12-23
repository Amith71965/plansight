"""Validate repository-local links and correspondence of Archify assets."""

import json
import re
from pathlib import Path
from xml.etree import ElementTree

root = Path(__file__).resolve().parents[1]
documents = ("README.md", "WORKFLOW.md", "ROADMAP.md", "media/README.md",
             "docs/dataset/README.md", "docs/dataset/verification.md")
for name in documents:
    file = root / name
    for ref in re.findall(r'(?:\]\(|src="|srcset=")([^")\s]+)', file.read_text(encoding="utf-8")):
        if ref.startswith(("https://", "http://", "#")):
            continue
        target = (file.parent / ref.split("#")[0]).resolve()
        if not target.is_relative_to(root) or not target.exists():
            raise SystemExit(f"Broken link in {file.name}: {ref}")
for name in ("system", "training", "pilot"):
    diagram = root / "docs" / "diagrams"
    spec = json.loads((diagram / f"{name}.archify.json").read_text(encoding="utf-8"))
    svg = ElementTree.parse(diagram / f"{name}.svg")
    html = (root / "docs" / "interactive" / f"{name}.html").read_text(encoding="utf-8")
    image = (diagram / f"{name}.png").read_bytes()
    if not image.startswith(b"\x89PNG\r\n\x1a\n") or len(image) < 1024:
        raise SystemExit(f"Missing PNG for {name}")
    for kind, key in (("components", "node"), ("connections", "edge")):
        for item in spec[kind]:
            attr = f'data-{key}-id'
            nodes = svg.findall(f'.//*[@{attr}="{item["id"]}"]')
            if not nodes or f'{attr}="{item["id"]}"' not in html:
                raise SystemExit(f'{name}: missing {key} {item["id"]}')
            if nodes[0].get(f'data-{key}-label') != item["label"]:
                raise SystemExit(f'{name}: stale label for {item["id"]}')
print("Documentation links and Archify components verified.")
