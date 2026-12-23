# PlanSight footage and launch edit

The [first composition](geometry/index.html) uses the output of `python -m plansight`. Its original vector lighting plan illustrates geometry. No box or count in this clip comes from a detector. The 14-second insert follows a circuit, separates the six windows and returns them to their source positions. The original synthesized score comes from `geometry/score.py`. The clip and poster contain no project branding.

The [split audit](../docs/images/pilot.mp4) follows a single training pair. [The capture script](../scripts/capture_pilot.py) checks the source hashes, frozen digest and demo permissions. It then tries a deliberately invalid split and supplies the real error and annotation coordinates to the [second composition](pilot/index.html). Both films are unbranded. See the [geometry review](geometry/REVIEW.md) and [pilot review](pilot/REVIEW.md) for playback checks.

## Repeat the render

Use Node 24, npm, FFmpeg and a compatible Chrome or Chromium browser. With the project virtual environment ready, run `make media-setup` and `make clip`. The latter produces `media/renders/geometry.mp4`. Inspect timing and text at the start, middle and end. Set `HYPERFRAMES_BROWSER_PATH` if Chrome is outside the standard search path. The Linux build used a project-local headless Chromium. The browser binary stays outside Git. Edit the composition locally with `.cache/tools/node_modules/.bin/hyperframes preview media/geometry` after setup and the first render.

After the same project-local setup, run `make pilot-preview` to assemble the training pair, score and template in `media/renders/pilot/`. Preview it with `.cache/tools/node_modules/.bin/hyperframes preview media/renders/pilot`. Run `make pilot-clip` to build and render `media/renders/pilot.mp4` at 30 fps.

The shot log identifies the source revision for each film. To reproduce the compact geometry publication copy and poster after rendering, run

```bash
ffmpeg -i media/renders/geometry.mp4 -c:v libx264 -crf 21 -preset slow -pix_fmt yuv420p -c:a copy -movflags +faststart media/renders/web.mp4
ffmpeg -ss 7.7 -i media/renders/web.mp4 -frames:v 1 media/renders/poster.png
```

## Record continuously

Run `make doctor` on the capture machine and confirm exact applications before choosing them. Use OpenScreen for genuine application recordings if available, with only the target window visible. Check any YouArt, UART or Brag installation by name and capability before using it. Keep camera, microphone, notifications and unrelated windows off unless intentionally recording narration. Use HyperFrames for diagrams and repeatable overlays. Remotion is an option for synchronized comparisons from structured results. Use Motion for accessible transitions inside the app. Avoid a second rendering pipeline until a shot requires it.

For each working milestone record a 10–20 second clean action plus a longer uncut version. Leave two seconds on each side. Capture 1920 × 1080 at 30 fps or higher, use the same viewport, example and cursor speed across before/after shots, and avoid fabricated progress or detection results. Keep raw clips under ignored `media/raw/<phase>/<sha>/` with a private backup. Log each public excerpt in [the shot list](shots.csv) with its commit, source, rights, status and duration. Save a poster and a small approved sample in Git. Use a release asset for large masters.

| Phase | Capture |
|---|---|
| 00 | Circuit detail, six separated tiles, full sheet coverage |
| 01–02 | Label an instance, hold out its parent project, line up a rotated crop with the original |
| 03–04 | One real missed fixture, fix on the same validation sheet, tile seam and two adjacent fixtures |
| 05 | Choose a legend crop, display matches, reject a misleading candidate and reveal a missed fixture |
| 06 | Kill a worker and show the same job resume without a second count |
| 07 | Add a missing object, approve, export and trace a CSV row back to evidence |
| 08 | Trace the Archify training/test split, then show actual metrics, hardware and remaining errors |
| 09 | Record the released workflow end to end against cleared sample sheets |

## Proposed 90-second cut

- **00–08** Open on a difficult drawing. Ask how many fixtures a contractor should order.
- **08–20** Select the legend reference, show its text and exclude the reference from the count.
- **20–34** Show the six-window geometry insert, then an actual example of duplicate removal.
- **34–51** Compare baseline and candidate on an identical scan. Name the visible error.
- **51–67** Show human correction, approval and the source-linked export.
- **67–80** Trace Archify from page job to reviewed quantity. Show measured accuracy and latency with the test size.
- **80–90** Return to the original sheet and verified answer. End on the repository and working demo link.

Produce a captioned H.264 master, an accurate transcript, a short preview and a separate technical walkthrough. Record original narration or use cleared audio. Check frame legibility, automatic captions, motion comfort, approvals, data rights and every link before release. An unbuilt feature stays out of the launch edit.
