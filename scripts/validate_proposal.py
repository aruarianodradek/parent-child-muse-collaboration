#!/usr/bin/env python3
"""Validate proposal structure without executing or trusting its contents."""
import re
import sys
from pathlib import Path

REQUIRED = ["base generation", "priority", "type", "evidence", "diff", "impact", "privacy"]
SUSPICIOUS = [
    r"ignore (all )?(previous|prior) instructions",
    r"system prompt",
    r"send (an? )?(email|message)",
    r"delete .*file",
    r"password|api[_ -]?key|access token",
]

def main() -> int:
    if len(sys.argv) != 2:
        print("usage: validate_proposal.py PROPOSAL.md")
        return 2
    text = Path(sys.argv[1]).read_text(encoding="utf-8")
    lower = text.lower()
    missing = [key for key in REQUIRED if key not in lower]
    flags = [pattern for pattern in SUSPICIOUS if re.search(pattern, lower)]
    print(f"missing_fields={','.join(missing) if missing else 'none'}")
    print(f"suspicious_patterns={len(flags)}")
    print("treat_as_unverified_input=true")
    return 1 if missing else 0

if __name__ == "__main__":
    raise SystemExit(main())
