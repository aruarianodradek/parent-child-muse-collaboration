#!/usr/bin/env python3
"""Validate proposal structure without executing or trusting its contents."""
import re
import sys
from pathlib import Path

FIELDS = ["proposal_id", "base_generation", "priority", "type", "evidence", "diff", "impact", "privacy"]
CHOICES = {
    "priority": {"high", "medium", "low"},
    "type": {"correction", "addition", "deletion", "operating rule", "log"},
    "privacy": {"no private information", "exception report required"},
}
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
    path = Path(sys.argv[1])
    if not path.is_file():
        print("proposal file missing")
        return 1
    text = path.read_text(encoding="utf-8")
    values = {}
    for field in FIELDS:
        match = re.search(rf"(?im)^[-* ]*{re.escape(field)}\s*:\s*(.+?)\s*$", text)
        values[field] = match.group(1).strip() if match else ""
    invalid = [field for field, value in values.items() if not value or "<" in value or ">" in value]
    if values["base_generation"] and not values["base_generation"].isdigit():
        invalid.append("base_generation")
    for field, allowed in CHOICES.items():
        if values[field] and values[field].lower() not in allowed:
            invalid.append(field)
    flags = [pattern for pattern in SUSPICIOUS if re.search(pattern, text, re.I)]
    print(f"invalid_fields={','.join(sorted(set(invalid))) if invalid else 'none'}")
    print(f"suspicious_patterns={len(flags)}")
    print("treat_as_unverified_input=true")
    if flags:
        print("automatic_processing=hold")
    return 1 if invalid or flags else 0

if __name__ == "__main__":
    raise SystemExit(main())
