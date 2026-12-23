# PlanSight development plan

**Goal** — On an unfamiliar electrical plan, let an estimator select a symbol in the legend, find installed instances, inspect likely mistakes, add misses and export a defensible count. Every count must lead back to its sheet coordinates. The initial release handles counts only. Pricing, lengths and area measurement need separate validation.

Start with lighting fixtures, receptacles and switches. Choose the actual subclasses after auditing the first labeled sheets. Use an explicit “unknown” outcome when the legend and drawing disagree. Request permission before spending on compute or publishing anyone’s drawings.

## How progress is measured

The table defines proposed exit criteria. The geometry demo and [synthetic dataset audit](docs/dataset/verification.md) are reproducible. Real-world validation is pending. Each phase has a topic branch, a set of small commits, one PR, reproducible evidence and a clip. Start the next phase after the current PR is reviewed and merged. Follow [the Git and TDD workflow](WORKFLOW.md) and [the capture plan](media/README.md).

| Phase and branch | First failing test | Gate for review | Evidence to save |
|---|---|---|---|
| 00 · `phase/00-foundation` | A missing tile planner and a missing identity check fail | A clean checkout reproduces the demo, checks and diagram assets | Test log, architecture and tiling clip |
| 01 · `phase/01-data` | Two revisions of one drawing leak across splits | Every source and label has provenance, no shared project or near-duplicate group across splits | Data card, rights matrix, split digest and sample contact sheet |
| 02 · `phase/02-ingestion` | A rotated crop fails to round-trip within one pixel | Fixtures for digital, scanned, rotated and malformed PDFs pass, with a visible failure on invalid pages | Page transform diagram and tile overlay |
| 03 · `phase/03-detector` | An empty page incorrectly contributes a true positive | Train a checkpoint, reload it in a clean process and score a frozen validation manifest | Baseline predictions, per-class metrics, run manifest and misses |
| 04 · `phase/04-robustness` | A seam fixture double-counts one fixture or merges two neighbors | Compare four controlled configurations on the same sheets and document the accuracy/latency trade-off | Clean/degraded pairs, ablation table and error gallery |
| 05 · `phase/05-legend` | The reference symbol counts as an installation | Compare fixed classes, template matching and learned matching on held-out glyph families | OCR errors, retrieval curves and one unseen-style walkthrough |
| 06 · `phase/06-serving` | A timed-out retry duplicates page results | Idempotent processing, parity checks, interruption recovery and rollback pass | API contract, failure trace and performance profile |
| 07 · `phase/07-review` | A stale approval allows an edited export | An estimator can correct a count, navigate to evidence, approve and export, with all blocking states tested | Browser tests, accessible UI screenshots and review recording |
| 08 · `phase/08-evaluation` | The evaluator accepts a test project in calibration | Freeze and record the release candidate, then run the blind evaluation once and disclose failures | Model card, benchmark, research report and deployment evidence |
| 09 · `phase/09-launch` | A broken demo link or missing source clip goes unnoticed | Clean-clone reproduction, approved data, verified web demo, captions and final film pass review | Tagged release, final architecture, video and transcript |

## 00 · Foundation

- Python 3.10+, project-local `.venv`, standard library tests, read-only CI and repository-local Git identity.
- First executable behavior maps a 2,500 × 1,600 sheet to six half-open windows. Edge windows move inward to avoid padding. Overlap can exceed the requested minimum. A complete set of windows does not guarantee that a trained detector will recover objects crossing seams.
- Keep the proposed design separate from the final implementation. Regenerate the diagram and update its caption whenever a component changes.

## 01 · Dataset and annotation

1. Define a JSONL manifest for project ID, revision group, sheet ID, page, pixel dimensions, checksum, source, permission record, permitted uses, label version, split, scan type and legend availability. Store private records outside Git. Use anonymous IDs in published manifests.
2. Audit a small real pilot before generating thousands of examples. Seek permission for de-identified plans from several designers. Track training, evaluation, screenshots, demo hosting and weight distribution separately. Review [DELP](https://labs.iitgn.ac.in/haix/?page=resources) for restricted academic benchmarking. Keep restricted weights out of the public release. Architectural masks alone cannot supply electrical labels.
3. Start with 20–30 pilot sheets if available. Annotate visible instances and separately mark legend regions, title blocks, repeated details, existing equipment, demolition scope, ambiguous symbols and hand edits. Write an inclusion rule for each. Re-label a subset after a delay and resolve disagreement. Record who performed the check.
4. Group by project and drawing family, deduplicate revisions, then split **before** cropping or generating derivatives. Reserve a second evaluation slice by symbol design. Save deterministic seeds, hashes and an immutable partition manifest. If data is scarce, use grouped validation and preserve an independent final set.
5. Generate original vector layouts and symbol variants with exact labels, distractors, line weights, noise and crossed wiring. Use a separate generator seed and style family for validation. Keep real and synthetic metrics in separate rows. With only synthetic data, publish a synthetic benchmark and mark real-world validation pending.

**First regression covered** — Two filenames from `site-17` used to pass in different splits. The validator now names the leaking group. It also checks valid pairs, missing permissions, conflicting checksums, revision groups and synthetic parents.

**Current evidence** — The [public pilot](docs/dataset/README.md) has 12 synthetic projects with matched clean and noisy pages. The [film](docs/images/pilot.mp4) reproduces a rejected train/test assignment. Real drawing permissions, human re-labeling and an independent evaluation set remain open.

## 02 · Document ingestion

Preserve vector text and original page geometry when available. Rasterize within page, CPU, time and memory limits. Keep crop box, rotation, DPI and both directions of the transformation between PDF points, source pixels, tile pixels and model coordinates. Start with manual legend selection and a single plan viewport. Use explicit masks for schedules, legends and detail viewports. Return an actionable error if no page can be read. Test blank versus unreadable documents separately. Save a drawing-level sample with tiles overlaid and source boxes projected back onto the original.

## 03 · Train a detector

Select one small pretrained detector after checking code, weight and redistribution terms. Compare whole-sheet resizing against the same checkpoint on tiles. Use an RT-DETR challenger only after the first baseline is reproducible. Start by overfitting a tiny fixture to check labels and transforms. Then train on the authorized split. Record the base checkpoint hash, Git SHA, hyperparameters, hardware, seed, augmentation policy, elapsed time and peak memory. Keep weights outside Git. Store run metadata and a small consented prediction sample. Use CPU for tests, a Mac-compatible path for smoke runs and approved GPU capacity for full training.

## 04 · Robustness and small objects

Run a 2 × 2 ablation with whole-sheet versus tiled inference and normal versus scan-augmented training. Freeze resolution choices, class thresholds and matching rules on validation. Include thin strokes, skew, blur, annotations, compression and occlusion at fixed severities. Separate simulated damage from genuine scans. Measure small-object recall, count error, seam duplicates and page latency. Compare class-aware NMS with a seam-aware alternative on crowded fixtures. Diagnose at least one miss, one false positive and one duplicate. Turn each into a regression fixture before fixing it.

## 05 · Legend conditioning

Use embedded text first and OCR on raster-only legend rows. Pair each crop with its text and allow correction. Compare template matching to a Siamese encoder trained with similar-looking hard negatives. Separate known classes with new drawing styles from genuinely unseen classes. A fixed detector can miss a novel shape before matching starts. Test class-agnostic proposals or dense query search and report proposal recall separately. Exclude all reference boxes from takeoff counts. Use validation to set an abstention threshold and report how much work remains for the reviewer. An unsuccessful hypothesis is a valid research result.

## 06 · Serve and recover

Expose a versioned upload, status, result and retry API. Begin with one worker and persistent jobs. Add a broker when profiling justifies it. Key work by document checksum, page, preprocessing version and model revision. Store immutable raw predictions separately from corrections. On duplicate requests, reuse completed work. Simulate a killed worker, malformed output, exhausted memory and an unavailable model. Verify explicit failures and bounded retries. Retain the previous approved checkpoint for rollback.

Benchmark native inference against ONNX Runtime on the same hardware. Compare FP16 or TensorRT only on supported hardware. Report preprocessing, queue, inference, merging and export latency separately alongside end-to-end cold and warm p50/p95, concurrency, throughput and peak memory. Predeclare tolerable count and recall drift before selecting an optimization.

## 07 · Estimator application

Build the Next.js / TypeScript review surface around an accessible PDF viewer. Select a legend symbol, jump from a count to highlighted boxes, filter uncertain candidates, add a miss, remove a duplicate and correct a category. Preserve page coordinates under zoom. Animate selection and viewport transitions only where useful, including a reduced-motion mode. Block export on unresolved pages, ambiguities or stale approval. Store immutable edit events and export the current approved revision. Test keyboard navigation, empty states, mobile/tablet layout and interrupted reloads. Only curated corrections with explicit training rights become future labels.

## 08 · Locked evaluation and deployment

Pre-register the baseline, candidate, thresholds, release limits, training budget and inference hardware. Keep the final test labels isolated until selection ends. If a test result drives another training cycle, designate a fresh holdout for the next blind claim.

| Question | Report |
|---|---|
| Can the estimator trust counts? | Mean absolute count error per sheet and class, exact-count share, signed bias and total absolute error divided by total actual count. Include negative sheets and report an undefined denominator explicitly. |
| What did the model miss? | Per-class precision, recall, AP50, AP50–95, small-object recall, seam duplicates and a confusion matrix. Match each truth at most once. |
| Does the legend help? | Compare fixed detector, template and learned matching for known and held-out designs. Report OCR label accuracy and matching with perfect versus extracted crops. |
| What must a person check? | Calibration error, review fraction, misses outside review and correction time. Use a timed manual comparison before claiming labor savings. |
| Is the system reliable? | Cold/warm timings, requests completed, retry success, export correctness and rollback drill. Group confidence intervals by project where sample size allows. |

Publish a short research report with negative results, the model card and a lightweight demo using approved examples. Default to sample-only mode until upload isolation, deletion, size limits, logging and cost controls are tested. No public claims of contractor use without real user evidence.

## 09 · Launch

Rebuild from an empty directory. Match model and manifest digests. Run browser and accessibility checks against the release, verify every public link and compare the as-built diagram against actual calls. Record the release commit on every clip. Produce an approximately 90-second walkthrough plus a longer technical cut and captions. Review every frame for private information. Tag the reviewed commit and attach final assets to the GitHub release. Keep raw footage and unpublished model weights outside Git.
