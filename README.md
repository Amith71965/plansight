<div align="center">

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/images/logo-dark.svg">
  <img src="docs/images/logo-light.svg" alt="PlanSight floor plan monogram" width="82" height="82">
</picture>

# PlanSight

**Can an estimator trace every fixture count back to the drawing?**

An electrical takeoff research project for large plans, changing symbol legends and imperfect scans.

[**Watch the geometry study**](docs/images/geometry.mp4) &nbsp;·&nbsp;
[**Watch the split audit**](docs/images/pilot.mp4) &nbsp;·&nbsp;
[**Results**](#-results) &nbsp;·&nbsp;
[**Architecture**](#-architecture) &nbsp;·&nbsp;
[**Roadmap**](ROADMAP.md) &nbsp;·&nbsp;
[**Development workflow**](WORKFLOW.md)

![Stage](https://img.shields.io/badge/stage-synthetic%20pilot-047864?style=flat-square)
![Python](https://img.shields.io/badge/Python-3.10%2B-3776ab?style=flat-square)
![Tests](https://img.shields.io/badge/tests-48-047864?style=flat-square)

[<img src="docs/images/geometry.png" alt="Six numbered windows lifted from an electrical drawing" width="900">](docs/images/geometry.mp4)

<sub>Six windows lift off a synthetic sheet and return to their original coordinates. The Python CLI calculates each crop.</sub>

</div>

> [!IMPORTANT]
> Phase 1 adds a reproducible synthetic dataset and checks for split leakage and missing permissions. Real drawings and human label review are pending. No model has been trained or evaluated.

## ✦ What it does

A small fixture can disappear when a whole drawing is resized for a detector. PlanSight starts by splitting the original sheet into overlapping windows. Each window has an address in the source drawing. The next stages will use those addresses to merge detections and let an estimator verify a count.

| Problem | How the project will test it |
|---|---|
| The legend contains the same symbol as the floor plan | Use its crop as a visual reference and exclude that region from counts. |
| A light appears in two overlapping windows | Project both boxes onto the page and test duplicate removal alongside two genuinely adjacent lights. |
| A new designer uses a different symbol | Hold out symbol families and compare template matching against a learned visual matcher. |
| A scan hides a fixture | Compare recall on clean and degraded sheets, then measure what still needs review. |

## ✦ Results

[<img src="docs/dataset/contact.svg" alt="A clean lighting plan and its simulated scan, both kept in training" width="900">](docs/images/pilot.mp4)

What happens if the clean drawing goes into training and its noisy copy goes into test? The audit rejects both assignments together and names their shared project. [Watch the example](docs/images/pilot.mp4) or inspect the [data card and permissions](docs/dataset/README.md).

| Check | Current evidence |
|---|---|
| Coverage | 704 combinations of small sheet dimensions and overlaps, with every pixel covered and no duplicate window |
| Geometry example | 2,500 × 1,600 pixels → six 1,024 × 1,024 windows with at least 128 pixels of overlap |
| Synthetic pilot | 12 layouts × two renderings = 24 pages. The 166 fixture placements appear twice, giving 332 annotations. |
| Split audit | 14 train, 4 validation and 6 test pages. No declared project, revision, duplicate group or synthetic parent crosses a split. |
| Automated checks | 48 tests, including byte-for-byte regeneration and rejected permission changes. [Verification record](docs/dataset/verification.md) |

<details>
<summary><b>What the numbers tell us</b></summary>

The last window shifts back to the page edge. This avoids gaps and can increase overlap. Tile coverage alone says nothing about missed symbols, double counting or recovery of small objects. Those outcomes require annotated sheets and matching rules. Future results will report per-sheet count error and misses alongside detection accuracy, review burden and end-to-end latency.

</details>

## ✦ Architecture

The [dataset diagram](docs/diagrams/pilot.png) follows the running code from project seeds to verified page and label hashes. The takeoff and training designs below show planned work.

<img src="docs/diagrams/system.png" alt="Proposed drawing ingestion, page jobs, detector, legend reader, matching, reviewer and approval-gated export" width="960">

An invalid page stops at ingestion. In the proposed pipeline, the legend and page follow separate paths until symbol matching. Only an approved revision reaches the takeoff CSV.

<details>
<summary><b>How a model would reach the inference worker</b></summary>

<img src="docs/diagrams/training.png" alt="Project split, training, validation, blind evaluation, run records and approved deployment" width="940">

Split projects before generating crops. Freeze the model on validation data and record both successful and failed runs. Check release rights before promoting a model.

</details>

| View | Editable source | Images | Interactive viewer |
|---|---|---|---|
| Implemented pilot | [Archify JSON](docs/diagrams/pilot.archify.json) | [SVG](docs/diagrams/pilot.svg) · [PNG](docs/diagrams/pilot.png) | [Offline HTML](docs/interactive/pilot.html) |
| Planned takeoff | [Archify JSON](docs/diagrams/system.archify.json) | [SVG](docs/diagrams/system.svg) · [PNG](docs/diagrams/system.png) | [Offline HTML](docs/interactive/system.html) |
| Training and release | [Archify JSON](docs/diagrams/training.archify.json) | [SVG](docs/diagrams/training.svg) · [PNG](docs/diagrams/training.png) | [Offline HTML](docs/interactive/training.html) |

Open the HTML files locally to explore the relationships. See the [pilot export steps](docs/dataset/README.md#implementation-diagram) for the implemented flow. Regenerate the two proposed designs with `ARCHIFY_ROOT=/path/to/archify make diagrams` using Archify 3.4, Node, Chromium and Inkscape.

## ✦ Run it yourself

From the checkout root with Python 3.10+, Make and Git installed, run `make setup` only if the project environment is missing. Then run

```bash
source .venv/bin/activate
make verify
make demo
make pilot
.venv/bin/python -m plansight.audit docs/dataset/manifest.jsonl docs/dataset/rights.json --use demo
```

These commands use the standard library and run offline on a CPU. The geometry demo prints half-open `[left, top, right, bottom]` bounds in source pixels. The pilot rebuilds the drawing pairs in a temporary directory. The audit checks that the reviewed permissions cover every page and label used in the demo.

<details>
<summary><b>Repository layout</b></summary>

```text
plansight/           Tile geometry, pilot generator and manifest audit
tests/               Geometry, provenance, CLI, publishing and media tests
scripts/             Setup, verification, publishing and rendering
docs/dataset/        Frozen manifest, grants, sample pair and verification
docs/diagrams/       Archify sources and static exports
docs/interactive/    Standalone HTML viewers
docs/images/         Brand mark, poster and reviewed films
media/               Reproducible compositions and capture plan
```

</details>

## ✦ How it is being built

Start with a failing test, implement the smallest passing change and refactor. Group related commits into one reviewed pull request. [The roadmap](ROADMAP.md) sets out ten phases, each with its first test, evidence and exit criteria. [The launch plan](media/README.md) records what to capture as each feature becomes usable.

The next data milestone is permission to use real plans from several designers, followed by a second labeling pass and a record of how disagreements were resolved.
