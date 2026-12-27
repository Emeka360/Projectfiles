# Definition of done

The acceptance route. Each requirement is enforced where it is checked, so the check files stay the one home for the verdict.

| Requirement | Enforced by |
|---|---|
| the current brief is confirmed by a person | [01_brief](../stages/01_brief/CONTEXT.md), named approval and content digest in `output/brief.md` |
| three hooks from three distinct formulas scored, `pass`, one picked | [02_hooks](../stages/02_hooks/CONTEXT.md), `output/check.md` newer than `hooks.md` and `## Pick` in `hooks.md` |
| the current draft is approved in its intended format | [03_draft](../stages/03_draft/CONTEXT.md), named approval and digest of the draft, brief, and hook input |
| finals match the approved copy and each required receipt matches its checked input | [04_checks](../stages/04_checks/CONTEXT.md#required-artifacts-and-checks) |
| pack signed off, poster named | [05_deliver](../stages/05_deliver/CONTEXT.md), `output/pack.md` after `gates.py checks` passes |

## Hard constraints

Constraints that never bend for this account: format limits, brand rules, compliance wording, and topics to avoid. The setup questionnaire fills this section; every brief restates the ones that apply to its run.

- (not set yet)

## The handoff rules

- Drafts only. Nothing is posted by this workspace.
- The pack names who gives final sign-off and who posts.
- Account credentials and API keys never enter the repo, issues, PRs, or review examples.
- The voice profile stays `filled`; a run on a temporary profile says so in its brief.
