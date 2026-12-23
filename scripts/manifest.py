#!/usr/bin/env python3
"""Generate or verify a canonical manifest.

Usage:
  python3 scripts/manifest.py write <shared-root> <generation>
  python3 scripts/manifest.py check <shared-root>
"""

from __future__ import annotations

import hashlib
import json
import sys
from datetime import datetime, timezone
from pathlib import Path


def canonical_files(root: Path) -> dict[str, str]:
    canonical = root / "canonical"
    if not canonical.is_dir():
        raise SystemExit(f"canonical directory missing: {canonical}")
    return {
        str(path.relative_to(root)): hashlib.sha256(path.read_bytes()).hexdigest()
        for path in sorted(canonical.rglob("*"))
        if path.is_file() and path.name != ".gitkeep"
    }


def main() -> int:
    if len(sys.argv) < 3 or sys.argv[1] not in {"write", "check"}:
        print(__doc__.strip(), file=sys.stderr)
        return 2

    command = sys.argv[1]
    root = Path(sys.argv[2])
    files = canonical_files(root)
    manifest_path = root / "manifest.json"

    if not files:
        print("canonical directory is empty; refusing to publish", file=sys.stderr)
        return 1
    if command == "write":
        if len(sys.argv) < 4:
            print("generation is required", file=sys.stderr)
            return 2
        generation = int(sys.argv[3])
        if manifest_path.exists():
            old = json.loads(manifest_path.read_text(encoding="utf-8"))
            old_gen = old.get("generation")
            if not isinstance(old_gen, int):
                print("existing manifest generation is invalid", file=sys.stderr)
                return 1
            if generation < old_gen:
                print("generation rollback refused", file=sys.stderr)
                return 1
            if generation == old_gen and old.get("files") != files:
                print("same-generation content change refused", file=sys.stderr)
                return 1
        manifest = {
            "schema_version": 1,
            "generation": generation,
            "status": "active",
            "committed_at": datetime.now(timezone.utc).isoformat(),
            "files": files,
        }
        manifest_path.write_text(
            json.dumps(manifest, ensure_ascii=False, indent=2) + "\n",
            encoding="utf-8",
        )
        print(f"generation {generation}: {len(files)} files")
        return 0

    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    ok = manifest.get("files") == files
    print(f"generation {manifest.get('generation')}: {'OK' if ok else 'MISMATCH'}")
    return 0 if ok else 1


if __name__ == "__main__":
    raise SystemExit(main())
