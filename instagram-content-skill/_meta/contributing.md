# Contributing

## Claim the work

Use GitHub Issues as the shared task list. Before editing, claim an issue by assigning yourself or leaving a comment. Give each task one owner and a short description of what will count as done. If two tasks touch the same stage contract, reference, or script, agree in the issues on who edits it first.

## Review and merge

1. Start a branch from `main` and open a focused pull request. Link the issue and name a teammate as reviewer.
2. Run the checks relevant to your change. `python3 -I _tools/links.py` must pass for any structural change; the stage scripts in `_tools/` cover hook scoring, Reel timing, humanization, and caption linting.
3. For changes that affect generated content, include before-and-after output using the same brief and voice inputs. The reviewer checks the hook, caption, tone, formatting, and any claims affected by the change.
4. Resolve review feedback and get approval from at least one teammate before merging. Merge changes to `main` through pull requests.

## Record shared decisions

Agree as a team before changing the brand voice, default content format, or publishing workflow. Record the decision and its rationale in the linked issue, then update the relevant file in the pull request: `_shared/voice.md` for voice, the stage contracts under `stages/` for workflow defaults. Log structural decisions in `_meta/decisions.md`.

## Hand off drafts for publishing

This workspace produces drafts. If the team plans to publish a draft, record who gives final sign-off and who posts or schedules it in the task before publishing. Keep account credentials and API keys out of the repository, issues, pull requests, and review examples.
