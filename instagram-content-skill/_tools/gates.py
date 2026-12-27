#!/usr/bin/env python3
"""
Stage gates for the Instagram content pipeline.

    python3 _tools/gates.py <brief|hooks|draft|checks> [--root DIR] [--check check.md]

A gate checks the evidence a stage leaves behind before the next stage may
advance. It stops on missing files, a check file whose first line is not
`pass`, a missing or invalid human approval, and a receipt older than the
input it is supposed to cover.

Gate names:
  brief   - stages/01_brief/output/brief.md exists and records a person's
            Approved-by and Approved-at.
  hooks   - brief is approved; hooks.md has a ## Pick; 02 check.md starts with
            pass and is not older than hooks.md; hooks.md is not older than
            brief.md.
  draft   - the brief names a format; every draft file required for that
            format exists; the main draft artifact records a person's
            Approved-by and Approved-at.
  checks  - brief, hook check, and draft are approved; the finals required for
            the format exist and are not older than their drafts; every
            required 04_checks receipt exists, starts with pass, and is not
            older than the file it checked.

Format is read from `Format:` in stages/01_brief/output/brief.md.
"""
import json
import re
import sys
from datetime import datetime
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from checkfile import input_digest, write_check
from hookscore import hook_requirements, hooks_from_markdown, parse_formula

APPROVED_BY = re.compile(r"^[ \t]*(?:[-*][ \t]*)?Approved-by:[ \t]*(.+)$", re.M | re.I)
APPROVED_AT = re.compile(r"^[ \t]*(?:[-*][ \t]*)?Approved-at:[ \t]*(.+)$", re.M | re.I)
APPROVAL_DIGEST = re.compile(r"^[ \t]*(?:[-*][ \t]*)?Approved-SHA256:[^\n]*$", re.M | re.I)
APPROVAL_LINE = re.compile(r"^[ \t]*(?:[-*][ \t]*)?Approved-(?:by|at|sha256):[^\n]*$", re.I)
FORMAT = re.compile(r"^\s*(?:[-*]\s*)?Format:\s*(.+?)\s*$", re.M | re.I)
PICK_HEADING = re.compile(r"^##\s+pick\s*$", re.M | re.I)
NEXT_HEADING = re.compile(r"^##\s+", re.M)
PLACEHOLDERS = {"", "-", "--", "—", "todo", "tbd", "pending", "n/a", "none", "unknown"}

BRIEF = "stages/01_brief/output/brief.md"
HOOKS = "stages/02_hooks/output/hooks.md"
CAPTION = "stages/03_draft/output/caption.md"
SCRIPT = "stages/03_draft/output/script.md"
ON_SCREEN = "stages/03_draft/output/on-screen.md"
SLIDES = "stages/03_draft/output/slides.md"

FORMATS = {
    "caption": {
        "drafts": [CAPTION],
        "approval": CAPTION,
        "finals": [
            ("stages/04_checks/output/caption-final.md", CAPTION),
        ],
        "receipts": [
            ("stages/04_checks/output/check-caption.md", "stages/04_checks/output/caption-final.md"),
            ("stages/04_checks/output/check-humanize-caption.md", "stages/04_checks/output/caption-final.md"),
        ],
    },
    "carousel": {
        "drafts": [CAPTION, SLIDES],
        "approval": SLIDES,
        "finals": [
            ("stages/04_checks/output/caption-final.md", CAPTION),
            ("stages/04_checks/output/slides-final.md", SLIDES),
        ],
        "receipts": [
            ("stages/04_checks/output/check-caption.md", "stages/04_checks/output/caption-final.md"),
            ("stages/04_checks/output/check-humanize-caption.md", "stages/04_checks/output/caption-final.md"),
            ("stages/04_checks/output/check-slides.md", "stages/04_checks/output/slides-final.md"),
        ],
    },
    "reel": {
        "drafts": [CAPTION, SCRIPT, ON_SCREEN],
        "approval": SCRIPT,
        "finals": [
            ("stages/04_checks/output/caption-final.md", CAPTION),
            ("stages/04_checks/output/script-final.md", SCRIPT),
            ("stages/04_checks/output/on-screen-final.md", ON_SCREEN),
        ],
        "receipts": [
            ("stages/04_checks/output/check-beats.md", "stages/04_checks/output/script-final.md"),
            ("stages/04_checks/output/check-humanize.md", "stages/04_checks/output/script-final.md"),
            ("stages/04_checks/output/check-caption.md", "stages/04_checks/output/caption-final.md"),
            ("stages/04_checks/output/check-humanize-caption.md", "stages/04_checks/output/caption-final.md"),
        ],
    },
}


def _rel(path: Path, root: Path) -> str:
    try:
        return path.relative_to(root).as_posix()
    except ValueError:
        return path.as_posix()


def _read(path: Path):
    try:
        return path.read_text(encoding="utf-8-sig", errors="replace")
    except FileNotFoundError:
        return None


def _valid_timestamp(value: str) -> bool:
    value = value.strip()
    if value.endswith("Z"):
        value = value[:-1] + "+00:00"
    try:
        datetime.fromisoformat(value)
        return True
    except ValueError:
        return False


def detect_format(root: Path):
    brief = root / BRIEF
    text = _read(brief)
    if text is None:
        return None
    m = FORMAT.search(text)
    if not m:
        return None
    value = m.group(1).strip().lower()
    if "carousel" in value or "slide" in value:
        return "carousel"
    if "caption" in value:
        return "caption"
    if "reel" in value or "video" in value:
        return "reel"
    return None


def approval_problems(path: Path, root: Path):
    """A brief or draft is approved only when it names who and when."""
    rel = _rel(path, root)
    text = _read(path)
    if text is None:
        return [f"{rel} is missing"]

    problems = []
    by = APPROVED_BY.search(text)
    by_value = by.group(1).strip() if by else ""
    if by_value.lower() in PLACEHOLDERS:
        problems.append(f"{rel} has no Approved-by record")

    at = APPROVED_AT.search(text)
    at_value = at.group(1).strip() if at else ""
    if at_value.lower() in PLACEHOLDERS:
        problems.append(f"{rel} has no Approved-at record")
    elif not _valid_timestamp(at_value):
        problems.append(f"{rel} Approved-at is not an ISO date/time: {at_value}")
    return problems


def _check_problems(check_path: Path, input_path: Path, root: Path):
    rel = _rel(check_path, root)
    if not check_path.is_file():
        return [f"{rel} is missing"]
    text = _read(check_path) or ""
    first = text.splitlines()[0].strip() if text.splitlines() else ""
    problems = []
    if first != "pass":
        problems.append(f"{rel} does not start with pass")
    expected = _rel(input_path, root)
    named = re.search(r"^Input: (.+)$", text, re.M)
    if not named or (root / named.group(1)).resolve() != input_path.resolve():
        problems.append(f"{rel} must name {expected} as its input")
    source = _read(input_path)
    if source is not None:
        if check_path.stat().st_mtime_ns < input_path.stat().st_mtime_ns:
            problems.append(f"{rel} is older than {expected}")
        if f"Input-SHA256: {input_digest(source)}" not in text.splitlines():
            problems.append(f"{rel} does not match the checked content of {expected}")
    return problems


def _pick_text(text: str):
    m = PICK_HEADING.search(text)
    if not m:
        return None
    rest = text[m.end():]
    nxt = NEXT_HEADING.search(rest)
    section = rest[:nxt.start()] if nxt else rest
    for line in section.splitlines():
        line = re.sub(r"^\s*[-*]\s*", "", line).strip()
        if line.lower() not in PLACEHOLDERS and not line.startswith("<!--"):
            return parse_formula(line)[1]
    return None


def _approval_digest(root, paths):
    content = {rel: _without_approval_digest(_read(root / rel) or "") for rel in paths}
    return input_digest(json.dumps(content, ensure_ascii=False, sort_keys=True))


def _without_approval_digest(text):
    return "\n".join(line for line in text.splitlines() if not APPROVAL_DIGEST.fullmatch(line)).rstrip()


def _bound_approval(root, approval, paths, record):
    path = root / approval
    digest = _approval_digest(root, paths)
    expected = f"Approved-SHA256: {digest}"
    text = _read(path)
    if expected in text.splitlines():
        return []
    if record:
        path.write_text(_without_approval_digest(text) + "\n" + expected + "\n", encoding="utf-8")
    else:
        return [f"{approval} has no approval for its current content and inputs"]
    return []


def _format_problems(root: Path):
    brief = root / BRIEF
    if not brief.is_file():
        return [f"{BRIEF} is missing"]
    if detect_format(root) is None:
        return [f"{BRIEF} has no recognized Format record"]
    return []


def brief_gate(root: Path, record=False):
    problems = approval_problems(root / BRIEF, root)
    if problems:
        return problems
    return _bound_approval(root, BRIEF, [BRIEF], record)


def hooks_gate(root: Path):
    brief = root / BRIEF
    hooks = root / HOOKS
    check = root / "stages/02_hooks/output/check.md"
    problems = brief_gate(root)

    if not hooks.is_file():
        problems.append(f"{_rel(hooks, root)} is missing")
    else:
        text = _read(hooks) or ""
        entries = hooks_from_markdown(text)
        pick = _pick_text(text)
        if not pick:
            problems.append(f"{_rel(hooks, root)} has nothing under ## Pick")
        elif pick not in {entry["hook"] for entry in entries}:
            problems.append(f"{HOOKS} picks a hook outside the scored options")
        problems.extend(hook_requirements(entries, 3))
        if brief.is_file() and hooks.stat().st_mtime_ns < brief.stat().st_mtime_ns:
            problems.append(f"{_rel(hooks, root)} is older than {_rel(brief, root)}")

    if not check.is_file():
        problems.append(f"{_rel(check, root)} is missing")
    else:
        problems.extend(_check_problems(check, hooks, root))
    return problems


def draft_gate(root: Path, record=False):
    fmt = detect_format(root)
    if fmt is None:
        return _format_problems(root)
    spec = FORMATS[fmt]
    problems = hooks_gate(root)
    for rel in spec["drafts"]:
        if not (root / rel).is_file():
            problems.append(f"{rel} is missing")
    problems.extend(approval_problems(root / spec["approval"], root))
    if not problems:
        problems.extend(_bound_approval(root, spec["approval"], [BRIEF, HOOKS, *spec["drafts"]], record))
    return problems


def checks_gate(root: Path):
    problems = draft_gate(root)

    fmt = detect_format(root)
    if fmt is None:
        return problems
    spec = FORMATS[fmt]
    for final_rel, draft_rel in spec["finals"]:
        final = root / final_rel
        draft = root / draft_rel
        if not final.is_file():
            problems.append(f"{final_rel} is missing")
        elif draft.is_file() and final.stat().st_mtime_ns < draft.stat().st_mtime_ns:
            problems.append(f"{final_rel} is older than {draft_rel}")
        elif draft.is_file():
            approved_copy = "\n".join(
                line for line in _read(draft).splitlines() if not APPROVAL_LINE.fullmatch(line)
            ).strip()
            if _read(final).strip() != approved_copy:
                problems.append(f"{final_rel} differs from approved copy in {draft_rel}")

    for receipt_rel, checked_rel in spec["receipts"]:
        check_path = root / receipt_rel
        input_path = root / checked_rel
        if not check_path.is_file():
            problems.append(f"{receipt_rel} is missing")
        else:
            problems.extend(_check_problems(check_path, input_path, root))
    return problems


GATES = {
    "brief": brief_gate,
    "hooks": hooks_gate,
    "draft": draft_gate,
    "checks": checks_gate,
}


def main():
    args = sys.argv[1:]
    root = Path(__file__).resolve().parent.parent
    check = None
    if "--root" in args:
        i = args.index("--root")
        root = Path(args[i + 1]).resolve()
        del args[i:i + 2]
    if "--check" in args:
        i = args.index("--check")
        check = args[i + 1]
        del args[i:i + 2]
    if not args or args[0] not in GATES:
        print("Usage: python3 _tools/gates.py <brief|hooks|draft|checks> [--record-approval] [--root DIR] [--check check.md]")
        sys.exit(1)

    name = args[0]
    record = "--record-approval" in args
    if record and name not in ("brief", "draft"):
        print("--record-approval applies only to brief or draft")
        sys.exit(2)
    problems = GATES[name](root, record=True) if record else GATES[name](root)
    if problems:
        for problem in problems:
            print(f"  FAIL  {problem}")
    else:
        print(f"GATE {name}: pass")

    if check:
        write_check(check, problems)
    sys.exit(1 if problems else 0)


if __name__ == "__main__":
    main()
