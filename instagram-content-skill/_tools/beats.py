#!/usr/bin/env python3
"""
Beat timer for Reel scripts.
Estimates speaking time (~165 wpm), flags long beats, missing loop, abstract runs.

    python3 _tools/beats.py script.txt [--target 30] [--check output/check-beats.md]

Only defects stop a run (--check writes fail): an empty script, or a mid beat
over four seconds. Hook length, missing loop, abstract stretches and target
drift are warnings, because ordinary publishable copy trips them.
"""
import sys
import re
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from checkfile import write_check
from draftio import read_draft

WPM = 165
DRIFT = 5.0  # seconds from target before it is worth a warning
CTA = re.compile(r"\b(comment|dm|dms|message|save|share|follow|subscribe|click|link in bio)\b", re.I)
METADATA = re.compile(r"^\s*(?:[-*]\s*)?Approved-(?:by|at|sha256):", re.I)

def time_line(text: str) -> float:
    words = len(text.split())
    return words / WPM * 60

def analyze(script: str, target: float = 30.0):
    lines = [l.strip() for l in script.splitlines()
             if l.strip() and not l.startswith("#") and not METADATA.match(l)]
    beats = []
    current = 0.0
    for i, line in enumerate(lines):
        t = time_line(line)
        role = "HOOK" if i == 0 else "CTA" if i == len(lines)-1 else "MID"
        beats.append({"start": current, "duration": t, "role": role, "text": line})
        current += t

    total = current
    errors, warnings = [], []

    if not beats:
        errors.append("script is empty")
    else:
        # A hook over 3s is worth fixing, but it is a style goal: warn.
        if beats[0]["duration"] > 3.0:
            warnings.append(f"Hook runs {beats[0]['duration']:.1f}s — cut it under 3s")
        # Mid beats over 4s: real pacing defect, fixable by splitting.
        for b in beats[1:-1]:
            if b["duration"] > 4.0:
                errors.append(f"Beat runs {b['duration']:.1f}s — split it or change on-screen")

    # Loop is a style goal, not a gate: compare the hook with the last
    # *content* beat, never the CTA, which will rarely repeat hook words.
    if len(beats) >= 3:
        last = beats[-2] if CTA.search(beats[-1]["text"]) else beats[-1]
        first_words = set(re.findall(r"\w+", beats[0]["text"].lower()))
        last_words = set(re.findall(r"\w+", last["text"].lower()))
        if not first_words & last_words:
            warnings.append("No loop — the last content beat shares no key word with the hook")

    # Abstract stretches: useful signal, but ordinary copy can trip it.
    content = [b for b in beats[1:-1] if not CTA.search(b["text"])]
    abstract = sum(1 for b in content if not re.search(r"\d|\$|[A-Z][a-z]+", b["text"]))
    if abstract >= 2:
        warnings.append("Run of abstract lines — add numbers or specifics")

    diff = total - target
    if abs(diff) > DRIFT:
        warnings.append(f"{abs(diff):.1f}s {'over' if diff > 0 else 'under'} target")

    return {
        "words": sum(len(l.split()) for l in lines),
        "total_s": total,
        "target": target,
        "beats": beats,
        "errors": errors,
        "warnings": warnings,
        "under_over": diff,
    }

def main():
    args = sys.argv[1:]
    check = None
    if "--check" in args:
        i = args.index("--check")
        check = args[i + 1]
        del args[i:i + 2]
    if not args:
        print("Usage: python3 _tools/beats.py script.txt [--target 30] [--check check.md]")
        sys.exit(1)
    path = args[0]
    target = 30.0
    if "--target" in args:
        target = float(args[args.index("--target") + 1])
    script = read_draft(path)
    result = analyze(script, target)

    print(f"BEAT SHEET     {result['words']} words     ~{result['total_s']:.1f}s at {WPM} wpm     target {result['target']:.1f}s")
    print("=" * 72)
    for b in result["beats"]:
        print(f"  {b['start']:6.1f}  {b['duration']:4.1f}s  {b['role']:4}  {b['text'][:55]}")
    print("-" * 72)
    for issue in result["errors"]:
        print(f"  FAIL  {issue}")
    for warn in result["warnings"]:
        print(f"  WARN  {warn}")
    if not result["errors"] and not result["warnings"]:
        print("  - Clean timing")

    if check:
        write_check(check, result["errors"], result["warnings"], source=path, source_text=script)
        sys.exit(1 if result["errors"] else 0)

if __name__ == "__main__":
    main()
