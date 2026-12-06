"""Record this week's GitHub star counts so the site can show which skills are rising.

Keeps the last 10 snapshots in data/stars-history.json: {"YYYY-MM-DD": {slug: stars}}.
"""
import json
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
skills = json.loads((ROOT / "data" / "skills.json").read_text(encoding="utf-8"))
path = ROOT / "data" / "stars-history.json"
hist = json.loads(path.read_text(encoding="utf-8")) if path.exists() else {}
hist[date.today().isoformat()] = {s["slug"]: s.get("stars") or 0 for s in skills}
keep = dict(sorted(hist.items())[-10:])
path.write_text(json.dumps(keep, separators=(",", ":")), encoding="utf-8")
print(f"[stars] snapshot {date.today()} with {len(skills)} skills, {len(keep)} kept")
