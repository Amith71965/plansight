# Phase 1 verification record

The [data card](README.md) defines the sample, label policy, permissions and digest. The unit of separation is a project. No training or model selection took place.

## Test-first evidence

| Behavior | Observed before implementation | Regression evidence |
|---|---|---|
| Reject a renamed revision | The validator accepted `site-17` in both train and test. The expected `ValueError` never occurred. | [Manifest tests](../../tests/test_manifest.py) check the project named in the error, all four family IDs, valid revisions and malformed metadata. |
| Bind a page to its label and allowed uses | The audit command was missing. | [Audit tests](../../tests/test_audit.py) change a page or label hash, exceed a grant, repeat a key and reorder rows. |
| Reproduce the public fixture | The generator was missing, then the snapshot comparison failed on missing files. | [Pilot tests](../../tests/test_pilot.py) rebuild twice, inspect SVG placement against labels, check exclusions and detect altered bytes. |
| Detect silent reassignment | The CLI rejected the unknown `--expect-digest` option. | [Digest regression](../../tests/test_audit.py) moves an independent project to a different valid split and requires a mismatch. |
| Show an actual rejected pair | The capture module was missing. The shot log also lacked phase 01. | [Capture test](../../tests/test_capture.py) checks the error and training source. [Media tests](../../tests/test_media.py) check the public clips and shot records. |
| Keep the diagram usable offline | Pilot assets were missing and the older Archify template needed compatibility fixes. | [Viewer tests](../../tests/test_viewers.py) and [asset checks](../../scripts/check_docs.py) cover all three diagrams. |

## Reproduce

From the root with the existing project environment, run

```bash
make verify
make pilot
.venv/bin/python -m plansight.audit docs/dataset/manifest.jsonl docs/dataset/rights.json --use demo
.venv/bin/python -m plansight.audit docs/dataset/manifest.jsonl docs/dataset/rights.json --use weights
```

The final command deliberately fails with exit status 2 because `original-v1` withholds weight distribution. The demo audit passes. The build matches the [frozen summary](summary.json) with 24 distinct page hashes, 14 training pages, four validation pages and six test pages. No declared family crosses a split. Check for omitted or incorrect family IDs separately before accepting new inputs.

## Local measurements

The Python 3.14.3 standard library suite passed 48 tests in 3.842 seconds locally and again in 3.280 seconds with `LC_ALL=C PYTHONUTF8=0`. These times cover unit tests only. The following command measured executed lines in the parent process. It misses code executed only in subprocesses and does not measure branch coverage.

```bash
.venv/bin/python -m trace -c -m -s -C .cache/lines --module unittest discover -s tests
```

| Phase 1 module | Lines executed | Executable lines | Share |
|---|---:|---:|---:|
| [Manifest](../../plansight/manifest.py) | 60 | 62 | 96.8% |
| [Audit](../../plansight/audit.py) | 53 | 61 | 86.9% |
| [Pilot](../../plansight/pilot.py) | 142 | 146 | 97.3% |
| Total | 255 | 269 | 94.8% |

The [reviewed film](../../media/pilot/REVIEW.md) uses one training pair. The controlled simulation does not establish robustness to real scans, detection accuracy or agreement between human reviewers.
