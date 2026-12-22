#!/usr/bin/env python3
"""Fail if skill-compare's bundled copy of vet-skill's checker drifts from the original."""
import sys
from pathlib import Path

root = Path(__file__).resolve().parent.parent / "skills"
bad = [f for f in ("vet.py", "rules.json")
       if (root / "vet-skill/scripts" / f).read_bytes() != (root / "skill-compare/scripts" / f).read_bytes()]
if bad:
    print("skill-compare/scripts is out of sync with vet-skill/scripts: " + ", ".join(bad)
          + ". Copy the files from skills/vet-skill/scripts.")
    sys.exit(1)
print("skill copies in sync")
