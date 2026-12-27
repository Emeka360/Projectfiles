# Changelog

## 2026-12-15
- Added `_tools/gates.py` stage gates for approvals, current check receipts, and missing files; 03, 04, and 05 call them before advancing
- Required `Approved-by:` and `Approved-at:` in `brief.md` and `script.md`; `CONTEXT.md` no longer treats an unapproved brief or draft as complete
- Documented standalone routes for hook scoring, caption humanize, and readiness requests; check files now include `Input: <path>`
- Reconciled hook timing: a hook over 3 seconds warns in `beats.py`, the decision log, and the evals; added regression fixtures and tests

## 2026-12-10
- Restructured the repo as an ICM workspace (Interpretable Context Methodology): `AGENTS.md` entry, five numbered stage contracts under `stages/`, factory in `_shared/`, scripts in `_tools/`
- Vendored the `icm-architect` skill at `skills/icm-architect/`
- Added `--check` to the four stage scripts so every script check writes `check.md`
- Moved and rewrote the voice guide as a fillable profile at `_shared/voice.md`
- Review fix: gates stop only on defects; the loop, hook length, 125-character window and missing number are warnings, so ordinary publishable copy passes
- Review fix: stage commands use `python3`; setup points at the real "Hard constraints" section; `_templates/` removed so blank starters have one home
- Review fix: the closing-line CTA lookup skips hashtag-only lines and sentences, so `CTA + #hashtags` (the normal layout) passes

## 2026-12-09
- Initial skill creation
- Adapted and refined original Instagram agent hooks with 2026 evidence on shares, specificity, and algorithm signals
- Added local Python tools for hook scoring, beat timing, caption linting, and humanizing
- Focused on voice matching and humanized writing across formats
