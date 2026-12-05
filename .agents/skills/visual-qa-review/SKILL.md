---
name: visual-qa-review
description: Review features with isolated synthetic data, functional and responsive checks, screenshots, and playable walkthrough videos delivered in one portable HTML review pack. Use for feature QA, synthetic-data testing, or visual review packs, not routine code edits.
---

# Visual QA Review

Deliver **one local HTML page** bringing contextual screenshots, playable videos,
checks, findings, and limitations together. Do not substitute a directory of images
or a prose-only report for this review surface.

## Workflow

1. Read [repository guidance](references/repository.md). Derive a feature-specific
   matrix from the request and affected flows. Include representative normal,
   missing, long, Markdown/escaping, empty, draft, and future-data cases where relevant.
2. Create clearly labeled synthetic fixtures in an isolated content copy under
   ignored `tmp/visual-qa/<run>/`. Never publish invented content or overwrite an
   earlier pack. Record commands, dependencies, fixture provenance, and URLs.
3. Check behavior, keyboard use, responsive layouts, relevant accessibility, and
   applicable feed/publishing/data flows. Keep capture and assertions specific to
   the feature; do not install a general testing framework as part of review.
4. Verify CSS and fonts loaded before capturing. Deliberately frame screenshots
   with useful surrounding context; caption the viewport, state, and significance.
   Capture desktop/mobile walkthroughs for interactive flows. Include before/after
   comparisons when changing an existing design, preserving the baseline.
5. Inspect representative screenshots, not just their existence. Open recorded
   videos in a browser, verify decoded frames and advancing playback time, and
   disclose environments that remain untested. Distinguish test-harness errors
   from product defects; report failures without suppressing them or expanding
   authorization to fix unrelated issues.
6. Write the [review manifest](references/manifest.md), then run
   `make qa-review MANIFEST=tmp/visual-qa/<run>/manifest.json`.
   The standard-library renderer creates `review/gallery.html`, `REPORT.md`, a
   normalized manifest, local evidence, and `review-pack.zip` beside the manifest.
   Set `OUT=...` for another new output directory. Existing output is rejected.
7. Open the generated gallery directly from disk. Check full-resolution links,
   video playback, finding/evidence associations, and ZIP integrity. Share the
   gallery and ZIP paths, check results, remaining findings, and limitations.

## Renderer validation

Run `python3 -m unittest discover -s .agents/skills/visual-qa-review/scripts -p 'test_*.py'`
when changing the renderer. It validates manifests and paths but does not capture
media, execute feature checks, or establish whether a video plays. Those are QA
responsibilities, not renderer guarantees.
