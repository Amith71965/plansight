"""Build the small, public synthetic pilot from independent project seeds."""
import argparse
from collections import Counter
from hashlib import sha256
import json
from pathlib import Path
import random
import tempfile

from .audit import audit, read_manifest

WIDTH, HEIGHT = 1200, 800
FROZEN = Path(__file__).resolve().parents[1] / "docs/dataset"
# Split assignments precede all geometry, scan simulation and crop generation.
# One test project reuses a familiar glyph style, two use a new one.
PROJECTS = (
    ("train", 101, "round"), ("train", 207, "square"), ("train", 315, "round"),
    ("train", 403, "square"), ("train", 511, "round"), ("train", 623, "square"),
    ("train", 745, "round"), ("validation", 1081, "diamond"),
    ("validation", 1095, "diamond"), ("test", 2011, "round"),
    ("test", 2053, "bar"), ("test", 2099, "bar"),
)
USES = ["train", "evaluate", "screenshot", "demo"]
CLASSES = ("light", "receptacle", "switch")
EXCLUDE = [{"kind": "legend", "box": [960, 0, WIDTH, 700]},
           {"kind": "title_block", "box": [0, 700, WIDTH, HEIGHT]}]


def encoded(data):
    return (json.dumps(data, sort_keys=True, separators=(",", ":")) + "\n").encode()


def glyph(kind, style, x, y, reference=False):
    shape = {
        "round": '<circle r="13"/>', "square": '<rect x="-12" y="-12" width="24" height="24"/>',
        "diamond": '<path d="M0 -14L14 0L0 14L-14 0Z"/>',
        "bar": '<rect x="-14" y="-8" width="28" height="16"/>',
    }[style]
    detail = {"light": "M-9 -9L9 9M-9 9L9 -9", "receptacle": "M-4 -14V14M4 -14V14",
              "switch": "M-8 8L8 -8M3 -8H8V-3"}[kind]
    role = "reference" if reference else "fixture"
    return (f'<g data-{role}="{kind}" transform="translate({x} {y})">'
            f'{shape}<path d="{detail}"/></g>')


def sheet(seed, style, noisy):
    """Draw one plan twice with identical layout and annotation coordinates."""
    rng = random.Random(seed)
    partition = rng.randrange(354, 580)
    corridor = rng.randrange(274, 410)
    pen = rng.choice((2, 3))
    ink = "#485564" if noisy else "#16283b"
    paper = "#eeeae0" if noisy else "#fafaf6"
    elements = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {WIDTH} {HEIGHT}" '
                f'width="{WIDTH}" height="{HEIGHT}">',
                f'<rect width="1200" height="800" fill="{paper}"/>',
                f'<g fill="none" stroke="{ink}" stroke-width="{pen}">',
                '<path d="M20 20H1180V780H20ZM960 20V700M20 700H1180"/>',
                f'<path stroke-width="9" d="M58 58H918V652H58Z M{partition} 58V652 '
                f'M58 {corridor}H147m72 0H736m72 0H918"/>']
    annotations = []
    for door in (147, 736):
        elements.append(f'<path d="M{door} {corridor}v-72a72 72 0 0 1 72 72"/>')
    for x1, x2 in ((58, partition), (partition, 918)):
        for y1, y2 in ((58, corridor), (corridor, 652)):
            cx, cy = (x1 + x2)//2, (y1 + y2)//2
            # A room annotation and a circular callout act as distractors.
            elements.append(f'<circle cx="{cx}" cy="{cy}" r="20"/>')
            elements.append(f'<path stroke-width="1" d="M{x1+24} {y1+32}H{x2-24}"/>')
            if seed == 745:  # Negative sheet with a populated legend.
                continue
            left, right = x1 + rng.randint(64, 90), x2 - rng.randint(62, 90)
            positions = [("light", left, cy), ("light", right, cy)]
            if x2-x1 > 366 and rng.randrange(2):
                positions.append(("light", cx, y2-51))
            if rng.randrange(4):
                positions.append(("receptacle", cx, y1+32))
            if rng.randrange(3):
                positions.append(("switch", x1+32, y2-39))
            elements.append(f'<path stroke-dasharray="9 4" stroke-width="1.5" '
                            f'd="M{left} {cy}Q{cx} {cy-93} {right} {cy}"/>')
            if seed % 3:
                elements.append(f'<path stroke-width="1" d="M{left-35} {cy+37}l70 -74"/>')
            for kind, x, y in positions:
                elements.append(glyph(kind, style, x, y))
                annotations.append({"class": kind, "box": [x-17, y-17, x+17, y+17]})
    for i, kind in enumerate(CLASSES):
        elements.append(glyph(kind, style, 1000, 158 + i*80, True))
    elements.append(f'</g><g font-family="monospace" fill="{ink}" font-size="18">')
    for i, kind in enumerate(CLASSES):
        elements.append(f'<text x="1034" y="{164+i*80}">{kind.upper()}</text>')
    elements.extend(['<text x="986" y="85" font-size="24">SYMBOLS</text>',
                     '<text x="56" y="750" font-size="25">E-101   /   LEVEL 01</text>',
                     '<text x="872" y="750">SYNTHETIC DRAWING</text></g>'])
    if noisy:
        noise = random.Random(seed+10000)
        dots = "".join(f"M{noise.randrange(WIDTH)} {noise.randrange(HEIGHT)}h2" for _ in range(600))
        elements.append(f'<path d="{dots}" stroke="#594f42" stroke-width="2" opacity=".45"/>')
    elements.append("</svg>")
    return "".join(elements), {"instances": annotations, "exclude": EXCLUDE}


def contact_sheet(samples):
    parts = ['<svg xmlns="http://www.w3.org/2000/svg" width="1600" height="696" '
             'viewBox="0 0 1600 696"><rect width="1600" height="696" fill="#071723"/>',
             '<text x="56" y="74" fill="#e2f4f6" font-family="sans-serif" font-size="36">'
             'One layout, two renderings</text>',
             '<text x="1544" y="72" text-anchor="end" fill="#66dfca" '
             'font-family="monospace" font-size="21">SYNTHETIC   /   TRAIN</text>']
    for i, (page, svg) in enumerate(samples):
        name = page["sheet_id"]
        parts.append(f'<g data-sheet="{name}" transform="translate({56+i*768} 120)">'
                     f'<g transform="scale(.6)">{svg}</g>'
                     f'<text y="529" font-family="monospace" font-size="23" fill="#d1e4ed">'
                     f'{name}   /   {page["scan_type"].upper()}</text></g>')
    return "".join(parts) + "</svg>\n"


def build(root):
    root.mkdir(parents=True, exist_ok=False)
    rows, samples, assets = [], [], {}
    for split, seed, style in PROJECTS:
        project = f"syn-{seed}"
        for noisy in (False, True):
            name = project + ("-grain" if noisy else "-clean")
            svg, labels = sheet(seed, style, noisy)
            image, annotation = svg.encode(), encoded(labels)
            (root / f"{name}.svg").write_bytes(image)
            (root / f"{name}.json").write_bytes(annotation)
            row = {
                "project_id": project, "revision_group": project, "duplicate_group": project,
                "synthetic_parent": project, "sheet_id": name, "page": 1,
                "width": WIDTH, "height": HEIGHT, "source": f"{name}.svg",
                "sha256": sha256(image).hexdigest(), "label_sha256": sha256(annotation).hexdigest(),
                "permission_id": "original-v1", "permitted_uses": USES,
                "label_version": "fixture-v1", "label_source": "plansight.pilot/v1",
                "split": split, "scan_type": "simulated" if noisy else "synthetic",
                "style_family": style, "legend": True,
            }
            rows.append(row)
            assets[row["sha256"]] = row["label_sha256"]
            if split == "train" and len(samples) < 2:
                samples.append((row, svg))
    (root / "manifest.jsonl").write_bytes(b"".join(map(encoded, rows)))
    (root / "rights.json").write_bytes(encoded({"original-v1": {"uses": USES, "assets": assets}}))
    (root / "contact.svg").write_text(contact_sheet(samples), encoding="utf-8")
    (root / "summary.json").write_bytes(encoded(verify(root)))


def verify(root):
    rows = read_manifest(root / "manifest.jsonl")
    report = audit(rows, json.loads((root / "rights.json").read_bytes()))
    counts = Counter()
    for row in rows:
        name = row["sheet_id"]
        if not name.isascii() or not name.replace("-", "").isalnum() or row["source"] != name+".svg":
            raise ValueError("unexpected pilot asset name")
        for suffix, key in ((".svg", "sha256"), (".json", "label_sha256")):
            content = (root / (name+suffix)).read_bytes()
            if sha256(content).hexdigest() != row[key]:
                raise ValueError(f"checksum mismatch for {name}{suffix}")
            if suffix == ".json":
                counts.update(a["class"] for a in json.loads(content)["instances"])
    return {**report, "instances_including_pairs": dict(counts)}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, help="New directory for all page and label files")
    args = parser.parse_args()
    with tempfile.TemporaryDirectory() as tmp:
        root = args.output or Path(tmp) / "pilot"
        if root.exists():
            parser.error("output exists, choose an unused directory")
        build(root)
        for name in ("manifest.jsonl", "rights.json", "summary.json", "contact.svg"):
            if (root / name).read_bytes() != (FROZEN / name).read_bytes():
                parser.error(f"{name} differs from the frozen pilot")
        print((root / "summary.json").read_text(encoding="utf-8").strip())


if __name__ == "__main__":
    main()
