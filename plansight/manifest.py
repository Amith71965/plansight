"""Validate source-page metadata before cropping or augmentation."""
import re

SPLITS = {"train": "train", "validation": "evaluate", "test": "evaluate"}
USES = {"train", "evaluate", "screenshot", "demo", "weights"}
GROUPS = ("project_id", "revision_group", "duplicate_group", "synthetic_parent")
TEXT = (*GROUPS[:3], "sheet_id", "source", "permission_id", "label_source",
        "label_version", "style_family", "scan_type", "split", "sha256", "label_sha256")
FIELDS = {*TEXT, "page", "width", "height", "legend", "synthetic_parent", "permitted_uses"}


def _text(value):
    return isinstance(value, str) and value and value == value.strip()


def _check_page(row):
    if not isinstance(row, dict):
        raise ValueError("expected an object")
    if FIELDS != row.keys():
        raise ValueError(f"missing or unknown fields {sorted(FIELDS ^ row.keys())}")
    for key in TEXT:
        if not _text(row[key]):
            raise ValueError(f"invalid {key}")
    for key in ("page", "width", "height"):
        if type(row[key]) is not int or row[key] < 1:
            raise ValueError(f"invalid {key}")
    if type(row["legend"]) is not bool:
        raise ValueError("invalid legend flag")
    for key in ("sha256", "label_sha256"):
        if not re.fullmatch("[0-9a-f]{64}", row[key]):
            raise ValueError(f"invalid {key}")
    kind, parent = row["scan_type"], row["synthetic_parent"]
    if kind not in {"digital", "scan", "synthetic", "simulated"}:
        raise ValueError("invalid scan_type")
    if kind in {"synthetic", "simulated"}:
        if not _text(parent):
            raise ValueError("missing synthetic_parent")
    elif parent is not None:
        raise ValueError("unexpected synthetic_parent for real page")
    if row["split"] not in SPLITS:
        raise ValueError("invalid split")
    uses = row["permitted_uses"]
    if (not isinstance(uses, list) or not all(_text(u) and u in USES for u in uses)
            or len(set(uses)) != len(uses) or SPLITS[row["split"]] not in uses):
        raise ValueError("invalid or insufficient permitted_uses")


def validate(rows):
    """Check a manifest. The sha256 field identifies the bytes of one page."""
    groups = {}
    pages = set()
    for number, row in enumerate(rows, 1):
        try:
            _check_page(row)
        except ValueError as error:
            raise ValueError(f"record {number}: {error}") from error
        for key in GROUPS:
            group = row[key]
            if group is None:
                continue
            prior = groups.setdefault((key, group), row["split"])
            if prior != row["split"]:
                raise ValueError(f"{key} {group} crosses splits {prior} and {row['split']}")
        for key in ("sheet_id", "source", "sha256"):
            identity = (key, row[key], None if key == "sha256" else row["page"])
            if identity in pages:
                raise ValueError(f"record {number}: duplicate or conflicting {key}")
            pages.add(identity)
    if not pages:
        raise ValueError("empty manifest")
