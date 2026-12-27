# Decisions

Structural choices, newest first. Each records what changed and why, so the next agent does not re-litigate a settled one.

## Standalone checks and approval evidence

Standalone requests use a temporary directory for their inputs and receipts so an active run keeps its own evidence. Full runs record the approved brief and draft with the gate's `--record-approval` command after human confirmation. The delivery gate verifies the approved copy and each receipt's input path and content digest. Earlier approvals and receipts need to be recorded again against the current files.

## 2026-12-15 — Stage gates require current-run evidence; standalone requests have routes

**Decision.** `_tools/gates.py` is the gate between stages. It reads the `Format:` line in `brief.md` and checks that required files exist for that format, every required check starts with `pass`, each receipt is not older than its input, and a brief or draft carries `Approved-by:` and `Approved-at:` before it counts as complete (in `brief.md`; in `script.md` for a Reel, `slides.md` for a carousel, or `caption.md` for caption-only). `02_hooks` records the pick and reruns the scorer so `check.md` stays newer than `hooks.md`; `03_draft`, `04_checks`, and `05_deliver` run the `hooks`, `draft`, and `checks` gates before advancing. `05_deliver` refuses to pack when any receipt required for the brief's format is missing, failing, or stale.

**Why.** A stage could advance on a stale pick, a brief or draft nobody approved, or two `-final` files with no receipts at all. The one rule in `AGENTS.md` only holds if the evidence belongs to the current run.

**Also.** Requests that start from user-supplied material have standalone routes documented in `AGENTS.md` and the affected stages: hook scoring in `02_hooks`, caption humanize through `03_draft` and `04_checks`, and readiness in `04_checks`. They run only the applicable tool and their check files include `Input: <path>` naming what was checked. Standalone readiness stops at `04_checks`; packing still requires the full run's approvals and receipts. A hook over 3 seconds is a warning in `beats.py`, `_meta/decisions.md`, `README.md`, and `_shared/evals/evals.json`, pinned by `_tools/tests/fixtures/beats/hook_over_3s.txt`.

## 2026-12-10 — Review: a gate stops only on a defect

**Decision.** `--check` fails a run only on a real defect. Style goals are written as warnings in the same `check.md` and leave its first line `pass`. Concretely:

- `beats.py` fails on an empty script or a mid beat over 4 seconds. A hook over 3 seconds, the loop, abstract stretches and target drift are warnings; the loop compares the hook with the last *content* beat, never the CTA.
- `caption.py` fails on over-length, more than five hashtags, or not exactly one CTA. The 125-character window and a missing number are warnings. Asks are counted across the caption, excluding hashtags and mentions (see #17).
- `humanize.py` fails on a surviving AI tell or a score below PASS; low burstiness is a warning.

**Why.** The first version promoted every issue to a hard stop. A normal CTA shares no words with the hook, a hook that runs just past three seconds is a style goal rather than a broken draft, and any caption whose 125th character was not punctuation failed, so stage 04 could not pass on publishable copy. The only way out was contorted copy or editing check files by hand — the wrong-turn amplification ICM exists to prevent.

**Also.** Stage commands use `python3`. The setup questionnaire writes constraints to the real "Hard constraints" section. The local `_templates/` copy was removed so blank starters have one home in `skills/icm-architect/assets/templates/`. `humanize.py` rates slop against the input, not the cleaned text. The hook-timing fixture in `_tools/tests/fixtures/beats/hook_over_3s.txt` pins the warning verdict, and `_shared/evals/evals.json` records the same rule.

## 2026-12-10 — Adopt ICM as the repo's architecture

**Decision.** The repo is now an ICM workspace: `AGENTS.md` routes, `stages/01_brief` through `stages/05_deliver` sequence the content run, `_shared/` is the factory, `_tools/` holds scripts, and every stage ends at a named check.

**Why.** The old flat layout (`SKILL.md`, `references/`, `scripts/`) carried the workflow as prose an agent had to read end to end. The work is a repeating, checked sequence with a deliverable at the end, so a Pipeline form carries it: each stage's `output/` is the next stage's input, and a person checks before the next stage amplifies a wrong turn.

**Migration map.**

| Old path | New path | Role |
|---|---|---|
| `SKILL.md` (workflow body) | `stages/*/CONTEXT.md`, root `CONTEXT.md` | contract |
| `SKILL.md` | root `SKILL.md` (thin manifest) | catalog |
| `AGENTS.md` (team rules) | `_meta/contributing.md` + new `AGENTS.md` | catalog / meta |
| `CONTRIBUTING.md` | `_meta/contributing.md` | meta |
| `CHANGELOG.md` | `_meta/changelog.md` | meta |
| `references/voice.md` | `_shared/voice.md` | factory |
| `references/hooks.md` | `_shared/hooks.md` | factory |
| `references/proven.md` | `_shared/proven.md` | factory |
| `evals/*.json` | `_shared/evals/*.json` | factory |
| `scripts/*.py` | `_tools/*.py` | tools |
| `skills/instagram-confusion-loop/` | unchanged | second workflow |
| — | `skills/icm-architect/` | vendored method |
| — | `skills/icm-architect/assets/templates/`, `setup/`, `stages/*/output/` | new |

**Vendored copy.** `skills/icm-architect/` is the upstream repo `RinDig/icm-architect` at commit `8bc2f56` (MIT, LICENSE kept). Update it by re-copying that tree, not by editing it in place; our own scripts are separate in `_tools/`. Its `scripts/viz.py` loads cytoscape and marked from a CDN, so it needs a network connection; upstream code, left unchanged.

**Invariants broken on purpose.** None. `SKILL.md` exists alongside `AGENTS.md` only because Agent Skills clients require that file name; it is a manifest that points at `AGENTS.md` and holds no workflow content.
