# 01_brief - fix the brief before writing

One job: turn the request into one confirmed content brief.

## Inputs
- Working (this run): the user's request in the conversation
- Reference (every run): `../../_shared/voice.md`
- Reference (every run): `../../_shared/definition-of-done.md`
- Reference (every run): `../../_shared/proven.md`

Do NOT load: other stages' outputs, `../../_shared/hooks.md`, `../../_shared/evals/`, `skills/`.

## Process
1. If the request gives no idea, ask for one. When format is unspecified, propose a Reel in the brief for confirmation.
2. Read the voice profile. If its status is `unset`, say so, point to `../../setup/questionnaire.md`, and continue with a temporary profile marked `voice: temporary`.
3. Choose format (Reel by default), goal (shares, saves, or conversion), and the single idea.
4. Write the brief: format, goal, audience, one idea, hook direction, one CTA, constraints, and voice status. Use a time target for a Reel and a slide count or copy-length target for other formats when applicable.

## Outputs
- `brief.md` -> `output/` (includes the approval record once confirmed)

## Check
The person confirms the brief — format, goal, audience, and the one idea — before any hooks are written. Edit `brief.md` in place, then record who approved it and when:

```text
Approved-by: <name>
Approved-at: <YYYY-MM-DDTHH:MM:SSZ>
```

After explicit human confirmation, run `python3 _tools/gates.py brief --record-approval` to record the digest of the approved brief. Edits require renewed approval before advancing.
