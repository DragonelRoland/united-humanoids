#!/usr/bin/env python3
"""Change the data files without editing JSON by hand. Standard library only.

The entry or the new text is read from standard input.

  python3 pipeline/add.py observation <part-id>     # one JSON object; goes first in the list
  python3 pipeline/add.py trigger                   # one JSON object
  python3 pipeline/add.py actual                    # one JSON object, a shipment figure
  python3 pipeline/add.py trigger-past "<title>"    # mark a trigger as past; no input
  python3 pipeline/add.py set <part-id> <field>     # field: status, verdict or one_line; plain text
"""
import datetime, json, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
COMP, MARKET = ROOT / "data" / "components.json", ROOT / "data" / "market.json"
GRADES = {"primary", "broker", "trade", "claim"}
STATUS = {"crunch", "tightening", "no_crunch_yet", "no_crunch_expected"}
NEED = {
    "observation": ["date", "metric", "region", "value", "note", "source", "url", "grade"],
    "trigger": ["date", "status", "title", "why", "parts", "source", "url", "grade"],
    "actual": ["period", "units", "scope", "note", "source", "url", "date", "grade"],
}


def stop(msg):
    sys.exit(f"REFUSED: {msg}")


def load(p):
    return json.loads(p.read_text())


def save(p, d):
    p.write_text(json.dumps(d, indent=2, ensure_ascii=False) + "\n")


def entry(kind):
    try:
        e = json.loads(sys.stdin.read())
    except json.JSONDecodeError as err:
        stop(f"input is not valid JSON: {err}")
    missing = [k for k in NEED[kind] if e.get(k) in (None, "", [])]
    if missing:
        stop(f"missing {', '.join(missing)}")
    extra = [k for k in e if k not in NEED[kind]]
    if extra:
        stop(f"unknown fields {', '.join(extra)}")
    if e["grade"] not in GRADES:
        stop(f"grade must be one of {sorted(GRADES)}")
    if not str(e["url"]).startswith("https://"):
        stop("url must start with https://")
    return e


def part(comp, pid):
    for c in comp["components"]:
        if c["id"] == pid and "verdict" in c:
            return c
    stop(f"no researched part {pid!r}")


def main():
    a = sys.argv[1:]
    cmd = a[0] if a else ""
    if cmd == "observation" and len(a) == 2:
        comp = load(COMP)
        c, e = part(comp, a[1]), entry("observation")
        if e["region"] not in ("west", "china"):
            stop("region must be west or china")
        if any(o["url"] == e["url"] and o["value"] == e["value"] for o in c["observations"]):
            stop("this observation is already on file")
        c["observations"].insert(0, e)
        comp["updated"] = str(datetime.date.today())
        save(COMP, comp)
    elif cmd == "set" and len(a) == 3 and a[2] in ("status", "verdict", "one_line"):
        comp = load(COMP)
        c, text = part(comp, a[1]), sys.stdin.read().strip()
        if not text:
            stop("no text given")
        if a[2] == "status" and text not in STATUS:
            stop(f"status must be one of {sorted(STATUS)}")
        c[a[2]] = text
        comp["updated"] = str(datetime.date.today())
        save(COMP, comp)
    elif cmd in ("trigger", "actual") and len(a) == 1:
        m, e = load(MARKET), entry(cmd)
        if cmd == "trigger":
            if e["status"] not in ("upcoming", "past"):
                stop("status must be upcoming or past")
            if any(t["title"] == e["title"] for t in m["triggers"]):
                stop("a trigger with this title is already on file")
            m["triggers"].append(e)
        else:
            m["demand"]["actuals"].append(e)
        save(MARKET, m)
    elif cmd == "trigger-past" and len(a) == 2:
        m = load(MARKET)
        hits = [t for t in m["triggers"] if t["title"] == a[1]]
        if len(hits) != 1:
            stop(f"{len(hits)} triggers have exactly this title")
        hits[0]["status"] = "past"
        save(MARKET, m)
    else:
        stop(__doc__)
    print("ok")


if __name__ == "__main__":
    main()
