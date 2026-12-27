# 03_draft - write the full draft in voice

One job: expand the picked hook into the full script, caption, or carousel.

## Inputs
- Working (this run): `../01_brief/output/brief.md`
- Working (this run): `../02_hooks/output/hooks.md`
- Working (this run): `../02_hooks/output/check.md`
- Reference (every run): `../../_shared/voice.md`
- Reference (every run): `../../_shared/proven.md`

Do NOT load: `../../_shared/evals/`, `../../_shared/hooks.md` again, prior runs.

## Process
1. Run `python3 _tools/gates.py hooks --check stages/03_draft/output/check-gate.md`. If it fails, stop and report its `fail:` reason: an approved brief, a current passing `02_hooks/output/check.md`, and a `## Pick` in `hooks.md` are all required. The reason names the missing, stale, or failing file.
2. Write to the brief's format and length target, in the voice profile's tone and rhythm.
3. Keep one idea. Deliver the first useful point early. One CTA only.
4. For a Reel, write `script.md` with one spoken beat per line. Keep the associated on-screen copy separate in `on-screen.md`. For a carousel, write `slides.md` with one slide per `##` heading and its display copy below. A caption-only draft uses just `caption.md`.
5. `caption.md`: the caption as it will be posted, hashtags included. No frontmatter, no commentary.
6. Do not tidy the creator's voice into generic prose. Short, varied sentences; numbers and concrete nouns.

## Outputs
- `output/caption.md` for all formats.
- `output/script.md` and `output/on-screen.md` for a Reel.
- `output/slides.md` for a carousel.
- `check-gate.md` -> `output/` (written by the hooks gate).

## Check
The person reviews the draft in its intended format, reading Reel copy aloud and checking slide order for a carousel. They confirm it sounds like them and makes one point. Edit the draft files in place, then record the approval in the main draft artifact — `script.md` for a Reel, `slides.md` for a carousel, `caption.md` for caption-only:

```text
Approved-by: <name>
Approved-at: <YYYY-MM-DDTHH:MM:SSZ>
```

After explicit human confirmation, run `python3 _tools/gates.py draft --record-approval` to record the digest of the approved draft files, brief, and hook pick. The stage tools ignore the `Approved-*` metadata in the publishable copy. Changes to any of the approved material require renewed approval.

## Standalone requests

Use a fresh temporary directory for this request. Pass absolute input and receipt paths to the tools, leaving the pipeline's stage output files available for the full run.

When the user supplies a caption to humanize, save it as caption.txt in the temporary directory and follow the [standalone caption checks](../04_checks/CONTEXT.md#caption-humanize) using that same file.
