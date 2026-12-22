<div align="center">

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/images/logo-dark.svg">
  <img src="docs/images/logo-light.svg" alt="PlanSight floor plan monogram" width="82" height="82">
</picture>

# PlanSight

**Can an estimator trace every fixture count back to the drawing?**

An electrical takeoff research project for large plans, changing symbol legends and imperfect scans.

[**Watch the geometry study**](docs/images/geometry.mp4) &nbsp;·&nbsp;
[**Results**](#-results) &nbsp;·&nbsp;
[**Architecture**](#-architecture) &nbsp;·&nbsp;
[**Roadmap**](ROADMAP.md) &nbsp;·&nbsp;
[**Development workflow**](WORKFLOW.md)

![Stage](https://img.shields.io/badge/stage-foundation-047864?style=flat-square)
![Python](https://img.shields.io/badge/Python-3.10%2B-3776ab?style=flat-square)
![Tests](https://img.shields.io/badge/tests-22-047864?style=flat-square)

[<img src="docs/images/geometry.png" alt="An original electrical drawing covered by six overlapping windows" width="900">](docs/images/geometry.mp4)

<sub>A synthetic sheet with six windows calculated by the Python CLI. The colored edges show how the crops overlap.</sub>

</div>

> [!IMPORTANT]
> Phase 0 implements sheet geometry, a reproducible example and development checks. Training, OCR, fixture detection, estimator review and deployment are planned. The project has no validated takeoff accuracy yet.

## ✦ What it does

A small fixture can disappear when a whole drawing is resized for a detector. PlanSight starts by splitting the original sheet into overlapping windows. Each window has an address in the source drawing. The next stages will use those addresses to merge detections and let an estimator verify a count.

| Problem | How the project will test it |
|---|---|
| The legend contains the same symbol as the floor plan | Use its crop as a visual reference and exclude that region from counts. |
| A light appears in two overlapping windows | Project both boxes onto the page and test duplicate removal alongside two genuinely adjacent lights. |
| A new designer uses a different symbol | Hold out symbol families and compare template matching against a learned visual matcher. |
| A scan hides a fixture | Compare recall on clean and degraded sheets, then measure what still needs review. |

## ✦ Results

| Check | Current evidence |
|---|---|
| Coverage | 704 combinations of small sheet dimensions and overlaps, with every pixel covered and no duplicate window |
| Geometry example | 2,500 × 1,600 pixels → six 1,024 × 1,024 windows with at least 128 pixels of overlap |
| Automated checks | 22 tests across geometry, CLI output, publishing, media and offline viewers |
| Architecture | Both proposed diagrams passed Archify validation, delivery, output inspection and browser checks |

<details>
<summary><b>What the numbers tell us</b></summary>

The last window shifts back to the page edge. This avoids gaps and can increase overlap. Tile coverage alone says nothing about missed symbols, double counting or recovery of small objects. Those outcomes require annotated sheets and matching rules. Future results will report per-sheet count error and misses alongside detection accuracy, review burden and end-to-end latency.

</details>

## ✦ Architecture

<img src="docs/diagrams/system.png" alt="Proposed drawing ingestion, page jobs, detector, legend reader, matching, reviewer and approval-gated export" width="960">

An invalid page stops at ingestion. In the proposed pipeline, the legend and page follow separate paths until symbol matching. Only an approved revision reaches the takeoff CSV.

<details>
<summary><b>How a model would reach the inference worker</b></summary>

<img src="docs/diagrams/training.png" alt="Project split, training, validation, blind evaluation, run records and approved deployment" width="940">

Split projects before generating crops. Freeze the model on validation data and record both successful and failed runs. Check release rights before promoting a model.

</details>

| View | Editable source | Images | Interactive viewer |
|---|---|---|---|
| Planned takeoff | [Archify JSON](docs/diagrams/system.archify.json) | [SVG](docs/diagrams/system.svg) · [PNG](docs/diagrams/system.png) | [Offline HTML](docs/interactive/system.html) |
| Training and release | [Archify JSON](docs/diagrams/training.archify.json) | [SVG](docs/diagrams/training.svg) · [PNG](docs/diagrams/training.png) | [Offline HTML](docs/interactive/training.html) |

Open the HTML files from a local checkout to explore the relationships. The export step applies print, keyboard and WebM compatibility fixes. Regenerate the full set with `ARCHIFY_ROOT=/path/to/archify make diagrams` using Archify 3.4, Node, Chromium and Inkscape.

## ✦ Run it yourself

From the checkout root with Python 3.10+, Make and Git installed, run

```bash
make setup
source .venv/bin/activate
make verify
make demo
```

The geometry demo uses the Python standard library, requires no GPU and makes no network requests. It prints half-open `[left, top, right, bottom]` bounds in source pixels.

<details>
<summary><b>Repository layout</b></summary>

```text
plansight/           Tile geometry and CLI
tests/               Coverage, CLI and commit identity tests
scripts/             Setup, verification, publishing and rendering
docs/diagrams/       Archify sources and static exports
docs/interactive/    Standalone HTML viewers
docs/images/         Brand mark, poster and reviewed clip
media/               Reproducible composition and capture plan
```

</details>

## ✦ How it is being built

Start with a failing test, implement the smallest passing change and refactor. Group related commits into one reviewed pull request. [The roadmap](ROADMAP.md) sets out ten phases, each with its first test, evidence and exit criteria. [The launch plan](media/README.md) records what to capture as each feature becomes usable.

The next gate is a dataset manifest that rejects leaked project families and tracks which uses the source permits.
