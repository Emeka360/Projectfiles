# Setup questionnaire — configure the factory once

Answers get written into `_shared/` as reference files. Every future run reads them; no run should re-ask them.

1. Who is this workspace for, and what should a finished deliverable look like? (confirm or edit `../_shared/definition-of-done.md`)
2. Voice and tone: paste three to five past captions or Reel transcripts that sound right, and one that sounds wrong. (becomes `../_shared/voice.md`; set its status to `filled`)
3. Hard constraints that never bend: length, format, brand rules, compliance, topics to avoid. (add them to `../_shared/definition-of-done.md` under Hard constraints)
4. What does someone always check before anything ships, and could a script or a small model do part of it? (compare against the Check lines in `../stages/*/CONTEXT.md`; adjust a check only when the team agrees)
5. What already exists that runs should reuse — templates, examples, data sources? (link it from the stage contract that needs it; one home per fact)
