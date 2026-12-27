# 04_checks - time it, lint it, humanize it

One job: run the local checks on the draft and fix what they flag.

## Inputs
- Working (this run): `../03_draft/output/script.md`
- Working (this run): `../03_draft/output/on-screen.md`
- Working (this run): `../03_draft/output/slides.md`
- Working (this run): `../03_draft/output/caption.md`
- Working (this run): `../01_brief/output/brief.md` (format, length or slide-count target)
- Reference (every run): `../../_shared/proven.md`
- Reference (every run): `../../_shared/voice.md`

Do NOT load: `../../_shared/evals/`, `../../_shared/hooks.md`, earlier runs.

## Required artifacts and checks

| Format | Approved draft files | Final files | Required passing receipts |
|---|---|---|---|
| Caption | `caption.md` | `caption-final.md` | `check-caption.md`, `check-humanize-caption.md` |
| Carousel | `caption.md`, `slides.md` | `caption-final.md`, `slides-final.md` | `check-caption.md`, `check-humanize-caption.md`, `check-slides.md` |
| Reel | `caption.md`, `script.md`, `on-screen.md` | `caption-final.md`, `script-final.md`, `on-screen-final.md` | `check-caption.md`, `check-humanize-caption.md`, `check-beats.md`, `check-humanize.md` |

## Process
1. Run `python3 _tools/gates.py draft --check stages/04_checks/output/check-gate.md`. If it fails, stop and report its `fail:` reason: a required draft file is missing, or the main draft artifact lacks `Approved-by:` and `Approved-at:`.
2. Use the confirmed format in the brief to select the required files and receipts. For a full run, stop and name any missing required draft file.
3. Copy the applicable drafts to their `-final` paths in this stage's `output/`. Leave any `Approved-*` metadata out of the publishable `-final` copy where it would be posted; the stage tools ignore those lines in a draft. Propose check-driven edits to the final copies for review.
4. For every format, run `python3 _tools/caption.py <caption-final.md> --check <check-caption.md>` and `python3 _tools/humanize.py <caption-final.md> --report --check <check-humanize-caption.md>`.
5. For a carousel, run `python3 _tools/slides.py stages/04_checks/output/slides-final.md [--expect <slide count from the brief>] --check stages/04_checks/output/check-slides.md`. It fails on missing slide headings or copy and on a slide count that differs from the brief. Before finalizing, review the slide copy in order against the brief for inconsistent voice and departures from the approved content; fix `slides-final.md` and rerun the check. The humanizer's report can inform this review. Its sentence-length score is unsuitable as a gate for short slide text.
6. For a Reel, run `python3 _tools/beats.py <script-final.md> --target <seconds> --check <check-beats.md>` and run the humanizer on `script-final.md` with `--report --check <check-humanize.md>`. Check that on-screen copy matches the approved beats.
7. Review the tool's suggested edits before applying them. Rerun every check that reads a file after changing it. If a check leads to an edit, return the revised copy to stage 03 for approval and rerun the applicable checks on its final copy. Warnings do not block.

## Outputs
- The final files and receipts for the chosen format in `output/` (each receipt names its input file).
- `check-gate.md` -> `output/` (written by the draft gate).

## Check
Each required receipt for the current final files must exist and have `pass` on its first line. A missing receipt or failed check blocks handoff. `python3 _tools/gates.py checks` must pass before `05_deliver` starts: the brief and draft are approved, the required `-final` files exist and are not older than their drafts, and every required receipt exists, starts with `pass`, and is newer than the file it checked.

## Standalone requests

Use a fresh temporary directory for this request. Pass absolute input and receipt paths to the tools, leaving the pipeline's stage output files available for the full run.

### Caption humanize

Save the supplied caption in the temporary directory. Revise it in the creator's voice and preserve the source. Run `humanize.py --report` and the caption check on the revision, writing receipts in the same temporary directory. Return the revision and its check results.

### Readiness

Copy the supplied script, caption, or carousel slides into the temporary directory. Run the applicable checks in the format table, using a unique receipt path for each one. Review the supplied copy as written and return its verdicts. If part of the intended post is missing, identify the missing material. End at the readiness verdict.
