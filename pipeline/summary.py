#!/usr/bin/env python3
"""Print the state the weekly review needs, in about 80 lines. Standard library only.

  python3 pipeline/summary.py
"""
import datetime, json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
comp = json.loads((ROOT / "data" / "components.json").read_text())
market = json.loads((ROOT / "data" / "market.json").read_text())
theses = json.loads((ROOT / "data" / "theses.json").read_text())

print(f"Today {datetime.date.today()}. Data last updated {comp.get('updated')}.\n")

print("PARTS")
for c in comp["components"]:
    if "verdict" not in c:
        print(f"- {c['id']}: {c['status']} (not researched in depth, skip)")
        continue
    newest = max(o["date"] for o in c["observations"])
    print(f"- {c['id']}: {c['status']}. {len(c['observations'])} observations, newest {newest}.")
    print(f"  verdict: {c['verdict']}")
    for i, x in enumerate(c["changes_verdict"], 1):
        print(f"  changes if {i}: {x}")

print("\nTRIGGERS NOT YET PAST")
for t in sorted((t for t in market["triggers"] if t["status"] != "past"), key=lambda t: t["date"]):
    print(f"- {t['date']}: {t['title']} [{', '.join(t.get('parts', []))}]")

print("\nTHESES (do not change; comment in the review note)")
for t in theses["theses"] if isinstance(theses, dict) else theses:
    print(f"- {t['id']}: {t['status']}. {t['title']}")

a = market["demand"]["actuals"]
print(f"\nSHIPMENT FIGURES: {len(a)} on file, newest published {max(x['date'] for x in a)}.")
