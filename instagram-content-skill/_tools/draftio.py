"""Read UTF-8 draft files and configure the CLI text streams."""

import sys
from pathlib import Path


def read_draft(path):
    sys.stdout.reconfigure(encoding="utf-8")
    if path == "-":
        sys.stdin.reconfigure(encoding="utf-8-sig")
        return sys.stdin.read()
    return Path(path).read_text(encoding="utf-8-sig")
