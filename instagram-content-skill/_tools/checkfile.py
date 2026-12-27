#!/usr/bin/env python3
"""
Write an ICM check file beside a stage output.

First line is `pass` or `fail: <why>`; the rest lists what was found.
Warnings are recorded but never change the first line: a run stops only on
a real defect, not on a style preference.

Used by --check on the stage scripts.
"""
from hashlib import sha256
from pathlib import Path


def input_digest(text):
    return sha256(text.encode("utf-8")).hexdigest()


def write_check(path, problems, warnings=None, source=None, source_text=None):
    """problems stop the run; warnings are reported and the run continues.

    source names the input file that was scored, so a standalone check file
    still says what it checked.
    """
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    problems = list(problems or [])
    warnings = list(warnings or [])
    head = f"fail: {problems[0]}" if problems else "pass"

    lines = []
    if source:
        lines.append(f"Input: {source}")
    if source_text is not None:
        lines.append(f"Input-SHA256: {input_digest(source_text)}")
    if problems:
        lines.append("Issues:")
        lines.extend(f"- {p}" for p in problems)
    if warnings:
        lines.append("Warnings (do not stop the run):")
        lines.extend(f"- {w}" for w in warnings)
    if not problems and not warnings:
        lines.append("- no issues found")

    path.write_text(head + "\n\n" + "\n".join(lines) + "\n", encoding="utf-8", newline="\n")
    print(f"\ncheck -> {path.as_posix()}: {head}")
    return bool(problems)
