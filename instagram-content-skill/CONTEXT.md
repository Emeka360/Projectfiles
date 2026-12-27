# Instagram Content — the pipeline

The flow in one line: brief it, hook it, draft it, check it, pack it.

| Stage | Job |
|---|---|
| `stages/01_brief` | fix format, goal, one idea |
| `stages/02_hooks` | three scored hooks, pick one |
| `stages/03_draft` | write the full draft in voice |
| `stages/04_checks` | time, lint, humanize to pass |
| `stages/05_deliver` | assemble the review pack |

Each stage's own `CONTEXT.md` holds its inputs, outputs and check. Read a stage's contract only when you are at that stage.

Factory (stable, every run): `_shared/voice.md`, `_shared/hooks.md`, `_shared/proven.md`, `_shared/definition-of-done.md`
Product (new each run): each stage's `output/`

Use the stage gate (`python3 _tools/gates.py <gate>`) to report whether the current files, approvals, and check receipts pass. An existing artifact alone does not establish completion.

The second workflow — turning a recurring misunderstanding into a follow-up — lives as its own skill at `skills/instagram-confusion-loop/SKILL.md`; it shares this workspace's `_shared/` factory and `_tools/`.

## Standalone requests

Use the material supplied in the current request or conversation. If it is missing, ask for it. Use temporary files for tool input and receipts so a standalone request can run in a clean checkout or alongside an existing content run.

| Request | Workflow |
|---|---|
| Score my hooks | Pass the supplied hooks, one per line, to `python3 _tools/hookscore.py -`. Rank the options, explain dealbreakers, and report if none is strong. Score however many the user provides. The detailed route is in [stage 02](stages/02_hooks/CONTEXT.md#standalone-requests). |
| Make this caption sound like me | Read the [voice guidance](_shared/voice.md) and use the supplied caption as the source. Preserve the facts and original intent. Run the caption and humanize checks in [stage 04](stages/04_checks/CONTEXT.md) on the revision and return the copy with any unresolved issues. If there is no existing CTA and the goal is unclear, flag the missing CTA for the user. The detailed route is in [stage 03](stages/03_draft/CONTEXT.md#standalone-requests) and [stage 04](stages/04_checks/CONTEXT.md#standalone-requests). |
| Is this draft ready to post? | Check the supplied material using the [stage 04 format requirements](stages/04_checks/CONTEXT.md#required-artifacts-and-checks). Report what passed, what blocks readiness, and what is missing. For a caption attached to an unsupplied Reel or carousel, report the caption result and identify the asset still needed to assess the whole post. The detailed route is in [stage 04](stages/04_checks/CONTEXT.md#standalone-requests). |

Standalone checks include `Input: <path>` in their check file. A standalone request does not pack in `05_deliver`; packing requires the full run's approvals and receipts.

For a review request, return findings before editing the supplied draft. Move into a full content run when the user asks to develop a new draft through the team's approval and handoff stages.
