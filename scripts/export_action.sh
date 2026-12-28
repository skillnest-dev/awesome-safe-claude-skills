#!/usr/bin/env bash
# Copy the GitHub Action (action/ + scripts/scan_safety.py) into a clone of skillnest-dev/skill-scan-action,
# the repo published on GitHub Marketplace. Usage: scripts/export_action.sh /path/to/skill-scan-action
# Then commit there, push, and move the v1 tag (or cut a new release) from the GitHub release page.
set -euo pipefail
src="$(cd "$(dirname "$0")/.." && pwd)"
dst="${1:?path to a skill-scan-action clone}"
cp "$src/action/action.yml" "$src/scripts/scan_safety.py" "$dst/"
sed 's|sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "scripts"))|sys.path.insert(0, str(Path(__file__).resolve().parent))  # scan_safety.py ships next to this file|' \
  "$src/action/skill_scan.py" > "$dst/skill_scan.py"
rm -rf "$dst/testdata" && cp -r "$src/action/testdata" "$dst/testdata"
echo "Copied. Review with: git -C $dst diff --stat"
