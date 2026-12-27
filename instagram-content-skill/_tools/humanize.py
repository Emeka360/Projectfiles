#!/usr/bin/env python3
"""
Humanizer for Instagram drafts.
Strips common AI slop, em dashes, zero-width chars. Scores remaining text.

    python _tools/humanize.py draft.txt [--report] [--check output/check-humanize.md]

With --check, fails when an AI tell is still present in the input or the score
is below PASS; a low burstiness score is reported as a warning. The cleaned
text is printed so the stage can apply the fixes by hand.
"""
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from checkfile import write_check
from draftio import read_draft

SLOP = [
    "in today's", "in this video", "let's dive in", "without further ado",
    "it's not just", "game-changer", "unlock", "leverage", "delve",
    "robust", "seamless", "elevate", "empower", "harness",
    "stop scrolling", "hey guys", "what's up", "in conclusion",
    "at the end of the day", "the truth is", "here's the thing",
    "em dash", "—", "–",
]

INVISIBLE = r"[\u200b\u200c\u200d\ufeff\u00ad]"
SLOP_PATTERNS = {
    term: re.compile(r"(?<!\w)" + re.escape(term) + r"(?!\w)" if term[0].isalnum() else re.escape(term), re.I)
    for term in SLOP
}
METADATA = re.compile(r"^\s*(?:[-*]\s*)?Approved-(?:by|at|sha256):.*$", re.I | re.M)

def clean(text: str) -> str:
    text = re.sub(INVISIBLE, "", text)
    text = METADATA.sub("", text)
    text = text.replace("—", ", ").replace("–", ", ")
    for pattern in SLOP_PATTERNS.values():
        text = pattern.sub("", text)
    # Collapse spaces
    text = re.sub(r"\s+", " ", text).strip()
    return text

def score(text: str, original: str = None) -> dict:
    words = text.split()
    # Burstiness: sentence length variance (simple)
    sents = re.split(r"[.!?]", text)
    lengths = [len(s.split()) for s in sents if s.strip()]
    if len(lengths) > 1:
        mean = sum(lengths) / len(lengths)
        var = sum((l - mean)**2 for l in lengths) / len(lengths)
        burst = min(100, var * 5)
    else:
        burst = 30
    # Specificity
    specifics = len(re.findall(r"\$?\d+|%", text))
    spec = min(100, specifics * 20 + 40)
    # Slop density on the input, not on the already-cleaned text
    source = original if original is not None else text
    slop_count = sum(1 for pattern in SLOP_PATTERNS.values() if pattern.search(source))
    slop = max(0, 100 - slop_count * 15)
    total = (burst + spec + slop) / 3
    return {
        "score": round(total, 1),
        "burstiness": round(burst, 1),
        "specificity": round(spec, 1),
        "slop": round(slop, 1),
        "rating": "PASS" if total >= 70 else "FLAG"
    }

def tells(text: str):
    found = [term for term, pattern in SLOP_PATTERNS.items() if pattern.search(text)]
    if re.search(INVISIBLE, text):
        found.append("invisible unicode")
    return found

def main():
    args = sys.argv[1:]
    check = None
    if "--check" in args:
        i = args.index("--check")
        check = args[i + 1]
        del args[i:i + 2]
    report = "--report" in args
    args = [a for a in args if a != "--report"]
    if not args:
        print("Usage: python _tools/humanize.py draft.txt [--report] [--check check.md]")
        sys.exit(1)
    path = args[0]
    original = read_draft(path)
    cleaned = clean(original)
    sc = score(cleaned, original)
    print(cleaned)
    if report:
        print("\n--- REPORT ---")
        print(f"Score: {sc['score']} ({sc['rating']})")
        print(f"Burstiness: {sc['burstiness']} | Specificity: {sc['specificity']} | Slop: {sc['slop']}")

    if check:
        problems = [f"AI tell still present: {t}" for t in tells(original)]
        if not original.strip():
            problems.insert(0, "text is empty")
        if sc["rating"] != "PASS":
            problems.append(f"score {sc['score']} is below PASS ({sc['rating']})")
        warnings = []
        if sc["burstiness"] < 30:
            warnings.append(f"burstiness {sc['burstiness']} — sentences are uniform")
        write_check(check, problems, warnings, source=path, source_text=original)
        sys.exit(1 if problems else 0)

if __name__ == "__main__":
    main()
