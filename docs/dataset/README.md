# Electrical symbols · synthetic pilot v1

Can a noisy copy of a training sheet accidentally enter the test set? This small fixture checks that the two stay together. The [14-second walkthrough](../images/pilot.mp4) shows the 16 labels on one training sheet, the excluded regions and the error produced when its copy moves to test.

[![Clean and simulated versions of training sheet syn-101](contact.svg)](../images/pilot.mp4)

[Manifest](manifest.jsonl) · [Permissions](rights.json) · [Summary](summary.json) · [Verification record](verification.md) · [Generator](../../plansight/pilot.py)

## What the sample measures

Each of 12 project seeds produces one layout and two 1,200 × 800 SVG pages. The second rendering lowers contrast and adds 600 speckles. The generator also varies wall positions, stroke width, symbol outlines and wiring. Both renderings share exactly the same labels. They are paired observations.

| Split | Projects | Pages | Symbol outlines | Lights | Receptacles | Switches |
|---|---:|---:|---|---:|---:|---:|
| Train | 7 | 14 | Round, square | 54 | 18 | 18 |
| Validation | 2 | 4 | Diamond | 19 | 7 | 7 |
| Test | 3 | 6 | Round on one project, bar on two | 28 | 8 | 7 |
| Total | 12 | 24 | Four families | 101 | 33 | 32 |

The table counts each layout once. The 166 placements yield 332 annotations across both renderings. The negative project `syn-745` has three reference symbols and zero installations on each page. These counts describe generated ground truth. The public test split demonstrates the partition rules and cannot support a blind performance claim.

## Annotation rules

- Count a visible light, receptacle or switch once in the plan. A wire crossing a symbol leaves its class unchanged. Circular room callouts, door swings and line intersections contribute nothing.
- Use source pixels from the top left. Each `fixture-v1` label stores its class and a half-open `[left, top, right, bottom]` box. The 34 × 34 window has a margin around the glyph and an exact center. It should not be interpreted as a tight outline.
- Exclude the legend at `[960, 0, 1200, 700]` and title block at `[0, 700, 1200, 800]`. Three reference glyphs stay in the legend, including on the negative sheet.

**Before admitting real sheets** — Record plan boundaries and label only new work. Mask schedules and repeated details to prevent duplicate counts. Mark existing equipment and demolition separately and exclude them from new work. Send ambiguous symbols and hand edits to a reviewer with the original context. Hold unresolved instances out of the count. Re-label a subset after a delay, record the reviewers and disagreements, then adjudicate before freezing labels. This human check remains open.

## Source and permissions

The project generates all pilot pages and labels locally. The matrix records uses enabled for this project. No external drawings or weights are included.

| Source and labels | Train | Evaluate | Screenshot | Host demo | Distribute weights |
|---|---|---|---|---|---|
| Original pilot `original-v1` | Yes | Yes | Yes | Yes | Withheld |
| Private project drawings | Pending | Pending | Pending | Pending | Pending |
| [DELP](https://labs.iitgn.ac.in/haix/?page=resources) | Excluded | Excluded | Excluded | Excluded | Excluded |

Check source and annotation rights independently before adding any external material. Keep permission records, identifying metadata and private drawings outside Git. Seek 20–30 cleared sheets from several designers for the real pilot. Reserve unseen projects and styles with access to final labels restricted. Report real and synthetic results separately.

## Split and audit

The fixed `PROJECTS` table assigns splits before rendering. [Validation](../../plansight/manifest.py) rejects a shared project, revision group, duplicate group or synthetic parent across splits. It also rejects repeated page hashes and conflicting source or sheet page numbers. For real plans someone must identify related revisions and near duplicates first. The validator checks the supplied groups and does no visual similarity search.

Each manifest line names a page, its dimensions, source and label hashes, label origin and version, scan type, style family, legend availability, group IDs, split and permitted uses. [The audit](../../plansight/audit.py) looks up the permission ID, checks that it covers the specific page and label hash pair, and verifies every declared use. Train requires training rights. Validation and test require evaluation rights. An optional use must be available on every page.

From the repository root, run

```bash
make pilot
.venv/bin/python -m plansight.audit docs/dataset/manifest.jsonl docs/dataset/rights.json \
  --use demo --expect-digest c79ff7d308ad29551c14253ff50ba2d56fbd84cd641c736a46acdf4a3006edab
```

The digest covers the metadata and hashes. Sort each row's permitted uses, serialize with sorted keys and compact JSON, sort the serialized rows, append a newline after each row and compute SHA-256. The permission file is reviewed separately. The audit reads metadata only. `make pilot` also rebuilds in a temporary directory, verifies page and label bytes and compares all four published files byte for byte.

To retain all SVGs and label JSON files, choose an unused directory under ignored `data/`. The generator refuses to overwrite it.

```bash
.venv/bin/python -m plansight.pilot --output data/pilot-rebuild
```

## Implementation diagram

[![From seed assignment to verification of the published snapshot](../diagrams/pilot.png)](../interactive/pilot.html)

The [Archify source](../diagrams/pilot.archify.json) traces the implementation. Use the local Archify 3.2 skill, Node and Chromium to regenerate the viewer. Set `ARCHIFY_CHROME` if needed.

```bash
mkdir -p .archify/pilot
node "$HOME/.agents/skills/archify/bin/archify.mjs" finalize architecture \
  docs/diagrams/pilot.archify.json .archify/pilot/pilot.html --repo-root . \
  --out-dir "$(mktemp -d .archify/pilot/check.XXXXXX)" --quality showcase --json
.venv/bin/python scripts/viewer.py .archify/pilot/pilot.html docs/interactive/pilot.html
```

Open the local viewer in light mode. Export the light [SVG](../diagrams/pilot.svg) and [PNG](../diagrams/pilot.png) to their linked paths. Run `make verify` to check the exports.
