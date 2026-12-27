# Instagram Content — humanized, voice-matched, proven hooks

Turns one content brief into a checked, ready-to-post Instagram draft (Reel, caption, or carousel) in the creator's voice. Drafts only; nothing is posted.

The pipeline in one screen: [CONTEXT.md](CONTEXT.md).

## Where things live

| Folder | What it holds |
|---|---|
| `stages/` | the content pipeline, in execution order |
| `_shared/` | factory: voice profile, hook formulas, algorithm rules, definition of done, evals |
| `_tools/` | Python 3 scripts the stages call; `gates.py` checks stage evidence before advancing, `links.py` checks every link and input path |
| `setup/` | one-time factory configuration (the voice profile) |
| `skills/` | packaged Agent Skills: confusion loop, footage rescue, metric tradeoff, and the vendored `icm-architect` (blank stage starters in its `assets/templates/`) |
| `_meta/` | team workflow, changelog, decisions |

## Route by what just happened

| If | Go to | Then stop at |
|---|---|---|
| starting a new content run | [stages/01_brief](stages/01_brief/CONTEXT.md) | the brief is confirmed and approved |
| the brief is confirmed | [stages/02_hooks](stages/02_hooks/CONTEXT.md) | `check.md` passes and a hook is picked |
| a hook is picked | [stages/03_draft](stages/03_draft/CONTEXT.md) | the draft is read aloud and approved |
| the draft is approved | [stages/04_checks](stages/04_checks/CONTEXT.md) | the required checks for its format pass |
| the required checks pass | [stages/05_deliver](stages/05_deliver/CONTEXT.md) | the pack is signed off |
| supplied hooks to score, a supplied caption to rewrite, or a supplied draft to check | [Standalone requests](CONTEXT.md#standalone-requests) | return the requested review or revision |
| asked for status | scan `stages/*/output/` and `check*.md` | report what exists |
| no voice profile yet | [setup/questionnaire.md](setup/questionnaire.md) | answers land in `_shared/voice.md` |
| a recurring misunderstanding in comments | [skills/instagram-confusion-loop](skills/instagram-confusion-loop/SKILL.md) | the follow-up draft and its record |
| the user wants a playable Reel from their clips | [Reel Renderer](skills/instagram-reel-renderer/SKILL.md) | the verified MP4 and editable cut list are ready for review |
| contributing to this repo | [_meta/contributing.md](_meta/contributing.md) | one teammate approves the PR |

## The one rule

In a new content run, advance only when the stage's gate passes (or the check passes when there is no gate). The gate refuses missing files, missing approvals, failing checks, or stale receipts.
