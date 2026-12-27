#!/usr/bin/env python3
"""
Caption linter. Shows the ~125 character feed window and checks key rules.

    python3 _tools/caption.py caption.txt [--check output/check-caption.md]

Only defects stop a run: over 2,200 characters, more than five hashtags,
no CTA, or more than one CTA in the caption. The 125-character
window and a missing number are warnings, because ordinary captions trip them.
"""
import sys
import re
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from checkfile import write_check
from draftio import read_draft

CTA = re.compile(
    r"""^\s*(?:[-*•]\s+)?(?:please\s+)?(?P<ask>
        comment\b(?!\s+(?:is|was|means|contains)\b)
        |(?:dm|message)\b(?=\s+(?:me\b|us\b|['"“‘]|(?-i:[A-Z][A-Z0-9_-]+)\b))
        |save\b(?=\s+(?:this|it|(?:the|my|our)\s+(?:post|reel|guide|checklist|template))\b)
        |share\b(?=\s+(?:this|it|with|(?:the|my|our)\s+(?:post|reel|guide|checklist|template))\b)
        |follow\b(?=$|\s+(?:me|us|for|along)\b)
        |subscribe\b(?=$|\s+(?:to|for)\b)
        |(?:click|tap)\b(?=\s+(?:the|my|our|here|link|below)\b)
        |(?:the\s+)?link\s+in\s+(?:(?:my|our|the)\s+)?bio\b
    )""",
    re.I | re.X,
)
METADATA = re.compile(r"^\s*(?:[-*]\s*)?Approved-(?:by|at|sha256):.*$", re.I | re.M)
DECLARATIVE = re.compile(
    r"^\s*(?:[-*•]\s+)?(?:i|we|they|you|he|she|it)\s+\w+",
    re.I,
)


def caption_asks(caption: str) -> list[str]:
    """Identify common viewer-directed asks throughout the caption."""
    copy = re.sub(r"[#@]\w+", "", caption)
    asks = []
    for sentence in re.split(r"[\r\n;:,]+|(?<=[.!?])\s+", copy):
        # A conjunction can continue the sentence's subject and verb.
        if DECLARATIVE.match(sentence):
            continue
        for clause in re.split(r"\b(?:and|or|then)\s+", sentence, flags=re.I):
            match = CTA.match(clause)
            if match:
                asks.append(match.group("ask"))
    return asks

def closing_line(caption: str) -> str:
    """Return the last non-empty line or sentence, ignoring hashtag-only text."""
    def is_tags(s: str) -> bool:
        words = s.split()
        return bool(words) and all(w.startswith("#") for w in words)

    lines = [l.strip() for l in caption.splitlines() if l.strip()]
    lines = [l for l in lines if not is_tags(l)]
    if len(lines) > 1:
        return lines[-1]
    sentences = [s for s in re.split(r"(?<=[.!?])\s+", caption.strip()) if s.strip()]
    sentences = [s for s in sentences if not is_tags(s)]
    return sentences[-1] if sentences else ""

def lint(caption: str, keywords=None):
    caption = caption.strip()
    first = caption[:125]
    hashtags = re.findall(r"#\w+", caption)
    closing = closing_line(caption)
    ctas = caption_asks(caption)
    errors, warnings = [], []

    if len(caption) > 2200:
        errors.append("Too long (>2200)")
    if len(hashtags) > 5:
        errors.append(f"Too many hashtags ({len(hashtags)} > 5)")
    if not ctas:
        errors.append("No clear CTA in the caption")
    elif len(ctas) > 1:
        errors.append(f"Multiple CTAs in the caption ({', '.join(ctas)})")

    if len(caption) > 125 and not re.search(r"[.!?]", first):
        warnings.append("First sentence does not end inside the 125-character window")
    if not re.search(r"\d", first):
        warnings.append("No concrete number in the visible window")

    return {
        "visible": first,
        "length": len(caption),
        "hashtags": hashtags,
        "closing": closing,
        "errors": errors,
        "warnings": warnings,
        "pass": not errors,
    }

def main():
    args = sys.argv[1:]
    check = None
    if "--check" in args:
        i = args.index("--check")
        check = args[i + 1]
        del args[i:i + 2]
    if not args:
        print("Usage: python3 _tools/caption.py caption.txt [--check check.md]")
        sys.exit(1)
    path = args[0]
    original = read_draft(path)
    text = METADATA.sub("", original)
    r = lint(text)
    preview = r["visible"].replace("\r", " ").replace("\n", " ")
    row_width = 48
    border = "+" + "-" * (row_width + 2) + "+"
    print("WHAT THE FEED SHOWS")
    print(border)
    for start in range(0, max(1, len(preview)), row_width):
        row = preview[start:start + row_width]
        print(f"| {row.ljust(row_width)} |")
    print(border)
    print(f"LENGTH {r['length']}/2200")
    print(f"HASHTAGS {len(r['hashtags'])}: {' '.join(r['hashtags'][:5])}")
    print(f"CLOSING: {r['closing'][:60]}")
    for i in r["errors"]:
        print(f"FAIL  {i}")
    for w in r["warnings"]:
        print(f"WARN  {w}")
    if r["pass"]:
        print("PASS  No blocking issues")

    if check:
        problems = list(r["errors"])
        if not text.strip():
            problems.insert(0, "caption is empty")
        write_check(check, problems, r["warnings"], source=path, source_text=original)
        sys.exit(1 if problems else 0)

if __name__ == "__main__":
    main()
