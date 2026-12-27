# Instagram Content Skill

A reusable Agent Skill for turning one content brief into a checked, ready-to-post Instagram draft — Reel script, caption, or carousel — in the creator's own voice. Nothing is published: the skill produces drafts, and the team copies or schedules them elsewhere.

The workflow is an ICM workspace: folder structure carries the sequence, and each stage ends at a named check. Start at [AGENTS.md](AGENTS.md), then read [CONTEXT.md](CONTEXT.md).

## What it does

- Writes in a defined voice profile instead of generic AI tone.
- Produces three hook options from refined formulas, then scores and ranks them.
- Times Reel scripts, flags pacing problems, and checks for a loop.
- Checks carousel slide structure and count without timing slides as speech.
- Lints captions for the visible feed window, hashtag limits, and CTA count.
- Strips AI writing tells and scores how human the result reads.
- Uses human approvals and format-specific check receipts before delivery.

## Repository layout

```
.
├── AGENTS.md              # Entry: routing table and repo rules
├── CONTEXT.md             # The pipeline in one screen
├── SKILL.md               # Agent Skills manifest; points at AGENTS.md
├── stages/                # 01_brief -> 05_deliver, each with CONTEXT.md and output/
├── _shared/               # Factory: voice, hooks, proven rules, definition of done, evals
├── _tools/                # Python 3 scripts, including links.py
├── setup/                 # One-time questionnaire (voice profile)
├── skills/                # Packaged skills, including the vendored icm-architect
├── _meta/                 # Contributing, changelog, decisions
└── .github/               # Issue and pull request templates
```

## Requirements

Python 3 only. No third-party packages and no network access for the drafting tools.

The examples below use `python3`; on Windows without that alias, use `py` instead.

## Quick start

An agent starts at [AGENTS.md](AGENTS.md), reads the stage contract it routes to, and works one stage at a time. The stage scripts can also be run by hand:

```bash
# Score the hooks under "## Hooks" in a stage hooks file
python3 _tools/hookscore.py stages/02_hooks/output/hooks.md --md --require 3 --check stages/02_hooks/output/check.md

# Time a Reel script against a target length in seconds
python3 _tools/beats.py stages/04_checks/output/script-final.md --target 30 --check stages/04_checks/output/check-beats.md

# Check carousel slide structure and count (no speech timing)
python3 _tools/slides.py stages/04_checks/output/slides-final.md --expect 4 --check stages/04_checks/output/check-slides.md

# Preview the caption feed window and lint rules
python3 _tools/caption.py stages/04_checks/output/caption-final.md --check stages/04_checks/output/check-caption.md

# Clean AI tells and print a readability report
python3 _tools/humanize.py stages/04_checks/output/script-final.md --report --check stages/04_checks/output/check-humanize.md

# Check the stage gate before advancing (brief, hooks, draft, or checks)
python3 _tools/gates.py hooks

# Check every relative link and input path in the workspace
python3 -I _tools/links.py
```

All five stage scripts also read from stdin when the path is `-`.

### What the checks enforce

| Script | Stops the run on | Warns on |
|---|---|---|
| `hookscore.py` | a dealbreaker in any hook; no hook rated STRONG; with `--require 3`, fewer than three hooks or missing/repeated formula tags | weak dimensions per hook |
| `beats.py` | an empty script; a mid beat over 4 seconds | hook over 3s, missing loop, abstract runs, target drift |
| `slides.py` | an empty file; no `##` headings; a slide with no heading or copy; stray text before the first slide; a count that differs from `--expect` | slide copy over 60 words |
| `caption.py` | over 2,200 characters; more than 5 hashtags; zero or multiple detected CTAs | first sentence not ending inside 125 characters; no number in the visible window |
| `humanize.py` | a surviving AI tell; a score below PASS | uniform sentence length |

The CTA check scans the whole caption for common viewer-directed asks and skips hashtags and mentions.

A hook over three seconds is a warning in `beats.py`: the check file starts with `pass` and records the warning. `_tools/tests/fixtures/beats/hook_over_3s.txt` pins that verdict.

## The five stages

| Stage | Job | Ends when |
|---|---|---|
| `stages/01_brief` | fix format, goal, audience, one idea | the person confirms the brief and `Approved-by:` / `Approved-at:` are recorded |
| `stages/02_hooks` | three scored hooks from different formulas | `check.md` passes, is newer than `hooks.md`, and a hook is picked |
| `stages/03_draft` | write the full draft in voice | the draft is approved in its intended format and records `Approved-by:` / `Approved-at:` |
| `stages/04_checks` | run the [checks for the draft format](stages/04_checks/CONTEXT.md#required-artifacts-and-checks) | every required receipt exists, starts with `pass`, and is current |
| `stages/05_deliver` | assemble the review pack | `gates.py checks` passes and the pack is signed off with a poster named |

For an existing caption, draft, or list of hooks, use [standalone requests](CONTEXT.md#standalone-requests).

## Voice profile

`_shared/voice.md` holds the profile every stage reads. Fill it from three to five real captions or Reel transcripts — [setup/questionnaire.md](setup/questionnaire.md) walks through the questions. Until its status is `filled`, stages run on a temporary profile and say so in the brief.

## Additional skills

- [Instagram Confusion Loop](skills/instagram-confusion-loop/SKILL.md) — turn a recurring misunderstanding in comments or DMs into a follow-up Reel or carousel, then measure whether it helped.
- [Instagram Footage Rescue](skills/instagram-footage-rescue/SKILL.md) — build an edit-ready Reel cut plan from unused clips and B-roll.
- [Instagram Reel Renderer](skills/instagram-reel-renderer/SKILL.md) — render a vertical MP4 from local clips and a cut list, burn in caption and overlay text, and verify the export with FFmpeg.
- [Instagram Metric Tradeoff](skills/instagram-metric-tradeoff/SKILL.md) — decide what to repeat when reach, saves, shares, follows, and conversions point to different winners.
- [icm-architect](skills/icm-architect/SKILL.md) — vendored ICM workspace designer (MIT; see its `LICENSE`).

## Evaluation

`_shared/evals/triggers.json` lists prompts that should and should not activate the skill. `_shared/evals/evals.json` lists sample briefs with expected stage artifacts and checks. Use both when changing prompts, references, or scripts.

## Contributing

Read [_meta/contributing.md](_meta/contributing.md) and [AGENTS.md](AGENTS.md) first.

- Claim a GitHub issue and give each task one owner.
- Work on a branch from `main` and open a focused pull request.
- Run the relevant checks and include before/after output for content-affecting edits.
- Get one teammate's approval before merging.
- Keep credentials and API keys out of the repository.

## License

The repository itself has no license file; treat it as internal unless the team adds one. The vendored `skills/icm-architect/` keeps its upstream MIT `LICENSE`.
