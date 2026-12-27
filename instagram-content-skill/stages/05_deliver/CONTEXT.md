# 05_deliver - assemble the review pack

One job: put the approved piece and its evidence into one handoff file.

## Inputs
- Working (this run): `../01_brief/output/brief.md`
- Working (this run): `../02_hooks/output/hooks.md`
- Working (this run): `../04_checks/output/script-final.md`
- Working (this run): `../04_checks/output/on-screen-final.md`
- Working (this run): `../04_checks/output/slides-final.md`
- Working (this run): `../04_checks/output/caption-final.md`
- Working (this run): the `../04_checks/output/` check files
- Reference (every run): `../../_shared/definition-of-done.md`

Do NOT load: `../../_shared/evals/`, `../../_shared/hooks.md`, earlier runs.

## Process
1. Run `python3 _tools/gates.py checks --check stages/05_deliver/output/check-gate.md`. If it fails, stop and report its `fail:` reason. The gate requires approvals for the current brief and draft, final files that match the approved copy, and passing receipts that name and match the exact checked inputs.
2. Look up the brief's format in the [stage 04 requirements](../04_checks/CONTEXT.md#required-artifacts-and-checks). Require all listed final files and passing receipts from this run. If a receipt is missing, failing, or predates an edit to its input, send that check back to stage 04.
3. Copy, do not rewrite: the pack routes to the checked files and adds only the summaries the brief asks for. Copy the checked caption, its first 125 characters, voice notes, and the publishing handoff line into the pack.
4. For a carousel, include the checked slide copy in order. For a Reel, include the checked spoken script, on-screen copy, and timed beat summary.

## Outputs
- `pack.md` -> `output/`
- `check-gate.md` -> `output/` (written by the checks gate)

## Check
The person signs off the pack, and the handoff line names who gives final sign-off and who posts. Nothing leaves the repo without that name; this workspace never posts.

## Standalone requests
Standalone readiness requests stop in [04_checks](../04_checks/CONTEXT.md#standalone-requests); they do not pack here because this gate requires a full run's brief approval, hook pick, and draft approval.
