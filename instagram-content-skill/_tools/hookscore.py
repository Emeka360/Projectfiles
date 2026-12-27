#!/usr/bin/env python3
"""
Hook scorer for Instagram Reels.
Scores spoken hooks on length, specificity, stakes, front-loading, and address.
Flags dealbreakers. Higher is better. Adapted and refined from proven patterns.

    python _tools/hookscore.py hooks.txt
    python _tools/hookscore.py hooks.md --md
    python _tools/hookscore.py hooks.md --md --require 3 --check output/check.md

With --md, reads the `-` bullets under `## Hooks` and ignores every other line,
so a stage's `hooks.md` is the one home for the hook text. A bullet may carry
its formula tag as `- [Cost Confession] spoken hook`; `--require 3` makes the
check require that many hooks from distinct tagged formulas.
"""
import re
import sys
import json
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from checkfile import write_check
from draftio import read_draft

DEALBREAKERS = [
    r"^(hey|hi|hello|guys|folks|everyone|whats up|what's up)",
    r"stop scrolling",
    r"in this (video|reel|post)",
    r"today i('m| am) (going to|gonna)",
    r"welcome (back|to)",
]

def score_hook(hook: str) -> dict:
    hook = hook.strip()
    words = hook.split()
    length_score = max(0, 100 - abs(len(words) - 8) * 8)  # ideal ~6-10 words
    # Specificity: numbers, $, names, concrete nouns
    specifics = len(re.findall(r'\$?\d+|\b[A-Z][a-z]+\b|%', hook)) + (2 if re.search(r'\d', hook) else 0)
    specificity = min(100, specifics * 25)
    # Stakes: loss, cost, mistake, result, time
    stakes_words = len(re.findall(r'(cost|lost|mistake|fail|wrong|stop|before|after|hours|days|\$)', hook, re.I))
    stakes = min(100, stakes_words * 30 + 40)
    # Frontload: concrete in first 4 words
    first = ' '.join(words[:4]).lower()
    frontload = 100 if re.search(r'\d|\$|stop|nobody|if you|steal|this', first) else 40
    # Address: direct "you" or specific group
    address = 90 if re.search(r'\byou\b|your\b', hook, re.I) else 50
    if re.search(r'photographers|creators|freelancers|coaches', hook, re.I):
        address = 100

    scores = {
        "length": length_score,
        "specificity": specificity,
        "stakes": stakes,
        "frontload": frontload,
        "address": address,
    }
    total = sum(scores.values()) / len(scores)
    dealbreakers = [d for d in DEALBREAKERS if re.search(d, hook, re.I)]
    weakest = min(scores, key=scores.get)

    return {
        "hook": hook,
        "score": round(total, 1),
        "scores": scores,
        "weakest": weakest,
        "dealbreakers": dealbreakers,
        "rating": "STRONG" if total >= 75 and not dealbreakers else "OK" if total >= 55 else "WEAK"
    }

def parse_formula(raw: str):
    """Parse a leading `[Formula Name]` tag; return (formula, hook text)."""
    m = re.match(r"^\[([^\]]+)\]\s+(.+?)\s*$", raw)
    if m:
        return m.group(1).strip(), m.group(2).strip()
    return None, raw.strip()

def hooks_from_markdown(text: str):
    """The `-` bullets under the first `## Hooks` heading, and nothing else."""
    hooks, inside = [], False
    for line in text.splitlines():
        if re.match(r"^##\s+hooks\s*$", line.strip(), re.I):
            inside = True
            continue
        if inside and line.startswith("## "):
            break
        if inside:
            m = re.match(r"^\s*[-*]\s+(.+?)\s*$", line)
            if m:
                formula, hook = parse_formula(m.group(1).strip())
                hooks.append({"hook": hook, "formula": formula})
    return hooks

def hook_requirements(entries, require):
    catalog = (Path(__file__).resolve().parent.parent / "_shared/hooks.md").read_text(encoding="utf-8-sig")
    names = set(re.findall(r"^\|\s*\d+\s*\|\s*([^|]+?)\s*\|", catalog, re.M))
    problems = []
    if len(entries) != require:
        problems.append(f"expected {require} hooks, found {len(entries)}")
    formulas, hooks = set(), set()
    for entry in entries:
        formula = entry["formula"]
        copy = " ".join(entry["hook"].casefold().split())
        if not formula:
            problems.append(f"missing formula tag for hook: {entry['hook'][:60]}")
        elif formula not in names:
            problems.append(f"unknown hook formula: {formula}")
        elif formula in formulas:
            problems.append(f"hooks must use distinct formulas; repeated: {formula}")
        if copy in hooks:
            problems.append(f"repeated hook copy: {entry['hook'][:60]}")
        formulas.add(formula)
        hooks.add(copy)
    return problems


def main():
    args = [a for a in sys.argv[1:] if a != "--md"]
    md = "--md" in sys.argv[1:]
    check = None
    require = None
    if "--check" in args:
        i = args.index("--check")
        check = args[i + 1]
        del args[i:i + 2]
    if "--require" in args:
        i = args.index("--require")
        try:
            require = int(args[i + 1])
        except (IndexError, ValueError):
            print("--require needs a whole number")
            sys.exit(2)
        if require < 1:
            print("--require must be at least 1")
            sys.exit(2)
        del args[i:i + 2]
    if not args:
        print("Usage: python _tools/hookscore.py hooks.txt|hooks.md [--md] [--require N] [--check check.md]")
        sys.exit(1)
    path = args[0]
    text = read_draft(path)
    if path.endswith(".md") or md:
        entries = hooks_from_markdown(text)
    else:
        entries = [{"hook": line.strip(), "formula": None} for line in text.splitlines() if line.strip()]

    if not entries:
        if check:
            write_check(check, ["no hooks found under `## Hooks`"], source=path, source_text=text)
        print("No hooks found.")
        sys.exit(1 if check else 0)

    results = []
    for entry in entries:
        r = score_hook(entry["hook"])
        r["formula"] = entry["formula"]
        results.append(r)
    results.sort(key=lambda x: x["score"], reverse=True)

    print("HOOK RANKING")
    print("=" * 78)
    for r in results:
        arrow = "->" if r == results[0] else "  "
        print(f"{arrow} {r['score']:5.1f} {r['rating']:6}  {r['hook'][:60]}")
        if r["formula"]:
            print(f"        formula: {r['formula']}")
        print(f"        weakest: {r['weakest'].upper()} ({r['scores'][r['weakest']]:.0f})")
        if r["dealbreakers"]:
            print(f"        dealbreaker: {r['dealbreakers'][0]}")
        print()

    problems = hook_requirements(entries, require) if require is not None else []

    if check:
        for r in results:
            if r["dealbreakers"]:
                problems.append(f"dealbreaker in: {r['hook'][:60]}")
        strong = [r for r in results if r["rating"] == "STRONG"]
        if not strong:
            problems.append(f"no hook scored STRONG (best {results[0]['score']:.1f}, {results[0]['rating']})")
        write_check(check, problems, source=path, source_text=text)
        sys.exit(1 if problems else 0)
    elif problems:
        for p in problems:
            print(f"  FAIL  {p}")
        sys.exit(1)

if __name__ == "__main__":
    main()
