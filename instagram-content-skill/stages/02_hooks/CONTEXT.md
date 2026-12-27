# 02_hooks - three scored hooks, one picked

One job: write three hook options from different formulas and score them.

## Inputs
- Working (this run): `../01_brief/output/brief.md`
- Reference (every run): `../../_shared/hooks.md`
- Reference (every run): `../../_shared/proven.md`
- Reference (every run): `../../_shared/voice.md`

Do NOT load: `../../_shared/evals/`, other stages' outputs, prior runs.

## Process
1. Run `python3 _tools/gates.py brief --check stages/02_hooks/output/check-gate.md`. If it fails, stop and report its `fail:` reason: `brief.md` is missing or does not record `Approved-by:` and `Approved-at:`.
2. Pick three different formulas from `hooks.md` that fit the brief's goal. Prefer Cost Confession, Time Collapse, The Steal, Result First, and specificity-heavy ones.
3. Write spoken copy (~2 seconds) and on-screen copy (6 words or fewer, center-safe) for each.
4. Write the three spoken hooks in `hooks.md` under `## Hooks`, one `-` bullet per line in the form `- [Formula name] spoken hook`, nothing else in that section. Use each formula's name exactly as it appears in `hooks.md`. The scorer reads only that section.
5. Run `python3 _tools/hookscore.py stages/02_hooks/output/hooks.md --md --require 3 --check stages/02_hooks/output/check.md`.
6. If `check.md` starts with `fail`, rewrite the weak hooks, add any missing formulas, update `hooks.md`, and rerun.

## Outputs
- `hooks.md` -> `output/` (hooks, formulas, on-screen text, one-line rationale, the pick)
- `check.md` -> `output/` (written by the scorer; names `hooks.md` as its input)
- `check-gate.md` -> `output/` (written by the brief gate)

## Check
The scorer writes `check.md`: `pass` when three hooks from three distinct formulas are present, at least one hook is STRONG, and none carries a dealbreaker. Standalone scoring without `--require` still accepts any number of hooks. The person then picks one, records the exact spoken copy under `## Pick` in `hooks.md`, and reruns the scorer so `check.md` is newer than `hooks.md`. `python3 _tools/gates.py hooks` must pass before `03_draft` starts: the brief is approved, `hooks.md` has a pick, and `check.md` is passing and current. The next stage reads the pick, not the ranking.

## Standalone requests

Use a fresh temporary directory for this request. Pass absolute input and receipt paths to the tools, leaving the pipeline's stage output files available for the full run.

When the user supplies hook options to score, write one hook per line to a temporary hooks.txt. Run `python3 _tools/hookscore.py <temp-hooks.txt> --check <temp-hook-check.md>` and report the ranking and verdict. Standalone scoring accepts any number of hooks.
