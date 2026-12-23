"""Audit a JSONL page manifest against an independently reviewed rights file."""
import argparse
from collections import Counter
from hashlib import sha256
import json
from pathlib import Path

from .manifest import USES, validate


def unique_keys(pairs):
    obj = dict(pairs)
    if len(obj) != len(pairs):
        raise ValueError("duplicate JSON key")
    return obj


def read_manifest(path):
    rows = []
    with path.open(encoding="utf-8") as source:
        for number, line in enumerate(source, 1):
            try:
                rows.append(json.loads(line, object_pairs_hook=unique_keys))
            except ValueError as exc:
                raise ValueError(f"invalid JSON on line {number}") from exc
    return rows


def audit(rows, permissions, use=None):
    """Report metadata only. Asset existence and label geometry are checked separately."""
    validate(rows)
    canonical = []
    for page in rows:
        grant = permissions.get(page["permission_id"]) if isinstance(permissions, dict) else None
        if not isinstance(grant, dict):
            raise ValueError("missing permission record")
        uses = grant.get("uses")
        assets = grant.get("assets")
        if (not isinstance(uses, list) or not all(isinstance(u, str) and u in USES for u in uses)
                or not set(page["permitted_uses"]).issubset(uses)
                or not isinstance(assets, dict)
                or assets.get(page["sha256"]) != page["label_sha256"]):
            raise ValueError("permission does not cover the page, label or uses")
        if use is not None and use not in page["permitted_uses"]:
            raise ValueError(f"permission missing for {use}")
        normalized = {**page, "permitted_uses": sorted(page["permitted_uses"])}
        canonical.append(json.dumps(normalized, sort_keys=True, separators=(",", ":")))
    digest = sha256(("\n".join(sorted(canonical)) + "\n").encode()).hexdigest()
    return {"digest": digest, "pages": len(rows), "projects": len({r["project_id"] for r in rows}),
            "splits": dict(Counter(r["split"] for r in rows)),
            "scan_types": dict(Counter(r["scan_type"] for r in rows))}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("manifest", type=Path)
    parser.add_argument("permissions", type=Path)
    parser.add_argument("--use", choices=sorted(USES), help="Require this use on every page")
    parser.add_argument("--expect-digest", help="Reject drift from the reviewed manifest digest")
    args = parser.parse_args()
    try:
        rows = read_manifest(args.manifest)
        grants = json.loads(args.permissions.read_text(encoding="utf-8"), object_pairs_hook=unique_keys)
        result = audit(rows, grants, args.use)
    except (ValueError, OSError) as exc:
        parser.error(str(exc))
    if args.expect_digest is not None and result["digest"] != args.expect_digest:
        parser.error("manifest digest mismatch")
    print(json.dumps(result, sort_keys=True))


if __name__ == "__main__":
    main()
