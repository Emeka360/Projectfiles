#!/usr/bin/env python3
"""
Slide structure checker for carousel drafts.

Each slide is a `##` heading followed by its display copy.

    python3 _tools/slides.py slides.txt [--expect N] [--check output/check-slides.md]

Stops the run on an empty file, no slide headings, an empty heading, a slide
with no copy, stray copy before the first slide heading, or a slide count that
does not match --expect. Long slide copy is reported as a warning only.
"""
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from checkfile import write_check

HEADING = re.compile(r"^##(?:\s+(.*?))?\s*$")
TITLE = re.compile(r"^#\s+\S")
METADATA = re.compile(r"^\s*(?:[-*]\s*)?Approved-(?:by|at|sha256):.*$", re.I)


def parse_slides(text: str):
    slides, errors = [], []
    current = None
    title_seen = False
    for lineno, raw in enumerate(text.splitlines(), 1):
        line = raw.strip()
        if METADATA.match(line):
            continue
        m = HEADING.match(line)
        if m:
            heading = (m.group(1) or "").strip()
            current = {"heading": heading, "lines": []}
            slides.append(current)
            if not heading:
                errors.append(f"slide {len(slides)} has an empty heading")
            continue
        if current is None:
            if not line:
                continue
            if TITLE.match(line) and not title_seen:
                title_seen = True
                continue
            errors.append(f"text before first slide heading (line {lineno}): {line[:60]}")
            continue
        if line:
            current["lines"].append(line)

    for i, slide in enumerate(slides, 1):
        slide["copy"] = " ".join(slide["lines"]).strip()
        if not slide["copy"]:
            name = f" ({slide['heading']})" if slide["heading"] else ""
            errors.append(f"slide {i}{name} has no copy")
    return slides, errors


def analyze(text: str, expect=None):
    slides, errors = parse_slides(text)
    warnings = []
    if not text.strip():
        errors.insert(0, "slides file is empty")
    elif not slides:
        errors.insert(0, "no slide headings (##) found")

    if expect is not None and len(slides) != expect:
        errors.append(f"expected {expect} slides, found {len(slides)}")

    for i, slide in enumerate(slides, 1):
        words = len(slide["copy"].split())
        if words > 60:
            warnings.append(f"slide {i} copy is {words} words — check it fits one slide")

    return {"slides": slides, "errors": errors, "warnings": warnings, "expect": expect}


def main():
    args = sys.argv[1:]
    check = None
    expect = None
    if "--check" in args:
        i = args.index("--check")
        check = args[i + 1]
        del args[i:i + 2]
    if "--expect" in args:
        i = args.index("--expect")
        try:
            expect = int(args[i + 1])
        except (IndexError, ValueError):
            print("--expect needs a whole number")
            sys.exit(2)
        if expect < 1:
            print("--expect must be at least 1")
            sys.exit(2)
        del args[i:i + 2]
    if not args:
        print("Usage: python3 _tools/slides.py slides.txt [--expect N] [--check check.md]")
        sys.exit(1)

    path = args[0]
    text = Path(path).read_text(encoding="utf-8-sig") if path != "-" else sys.stdin.read()
    result = analyze(text, expect)
    slides = result["slides"]

    heading = f"SLIDES     {len(slides)} slides"
    if result["expect"] is not None:
        heading += f"     expected {result['expect']}"
    print(heading)
    print("=" * 72)
    for i, slide in enumerate(slides, 1):
        words = len(slide["copy"].split())
        print(f"  {i:2}  {words:3} words   {slide['heading'][:55]}")
    print("-" * 72)
    for issue in result["errors"]:
        print(f"  FAIL  {issue}")
    for warn in result["warnings"]:
        print(f"  WARN  {warn}")
    if not result["errors"] and not result["warnings"]:
        print("  - Clean structure")

    if check:
        write_check(check, result["errors"], result["warnings"], source=path, source_text=text)
        sys.exit(1 if result["errors"] else 0)


if __name__ == "__main__":
    main()
