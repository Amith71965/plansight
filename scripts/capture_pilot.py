"""Prepare a public training-only illustration of the measured split guard."""
import json
from pathlib import Path
import shutil
import tempfile

from plansight.audit import audit, read_manifest
from plansight.manifest import validate
from plansight.pilot import FROZEN, build, verify


def evidence(root, digest):
    report = verify(root)
    if report["digest"] != digest:
        raise ValueError("unreviewed manifest digest")
    rows = read_manifest(root / "manifest.jsonl")
    pair = [row for row in rows if row["project_id"] == "syn-101" and row["split"] == "train"]
    first, second = sorted(pair, key=lambda r: r["sheet_id"])
    for use in ("demo", "screenshot"):
        audit(pair, json.loads((root / "rights.json").read_bytes()), use)
    try:
        validate([first, {**second, "split": "test"}])
    except ValueError as exc:
        failure = str(exc)
        if not failure.startswith("project_id "):
            raise
    else:
        raise RuntimeError("leaked pair passed validation")
    labels = json.loads((root / (first["sheet_id"] + ".json")).read_bytes())
    return {"clean": (root / first["source"]).read_text(encoding="utf-8"),
            "grain": (root / second["source"]).read_text(encoding="utf-8"),
            "failure": failure, "boxes": labels["instances"], "exclude": labels["exclude"],
            "split": first["split"], "parent": first["project_id"], "splits": report["splits"]}


def main():
    out = Path("media/renders/pilot")
    out.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory() as tmp:
        root = Path(tmp) / "pilot"
        build(root)
        if (root / "rights.json").read_bytes() != (FROZEN / "rights.json").read_bytes():
            raise ValueError("unreviewed permission change")
        proof = evidence(root, json.loads((FROZEN / "summary.json").read_bytes())["digest"])
    (out / "evidence.js").write_text("window.proof = " + json.dumps(proof) + ";\n", encoding="utf-8")
    shutil.copy("media/pilot/index.html", out)
    shutil.copy("media/geometry/score.wav", out)
    shutil.copy(".cache/tools/node_modules/gsap/dist/gsap.min.js", out)


if __name__ == "__main__":
    main()
