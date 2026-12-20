#!/usr/bin/env python3
"""Check the data files: required fields, allowed values, and that every source link loads.

Standard library only. Prints only what needs attention. Exit code 1 if a field is
missing or a value is not allowed; dead links are listed but do not fail the run,
because some sites refuse automated requests.

  python3 pipeline/check.py            # structure only
  python3 pipeline/check.py --links    # also request every URL
"""
import json, sys, urllib.request, urllib.error
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
GRADES = {"primary", "broker", "trade", "claim"}
STATUS = {"crunch", "tightening", "no_crunch_yet", "no_crunch_expected", "not_researched"}
UA = "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/126 Safari/537.36"
problems, urls = [], {}


def need(obj, keys, where):
    for k in keys:
        if obj.get(k) in (None, "", []):
            problems.append(f"{where}: missing {k}")


def sourced(obj, where):
    need(obj, ["source", "url", "grade"], where)
    if obj.get("grade") and obj["grade"] not in GRADES:
        problems.append(f"{where}: grade {obj['grade']!r} not allowed")
    if obj.get("url"):
        urls.setdefault(obj["url"], where)


def components(path):
    for c in json.loads(path.read_text())["components"]:
        w = c.get("id", "?")
        need(c, ["id", "name", "status", "one_line"], w)
        if c.get("status") not in STATUS:
            problems.append(f"{w}: status {c.get('status')!r} not allowed")
        if "verdict" not in c:
            continue
        need(c, ["what", "per_robot_note", "verdict", "thesis_note", "changes_verdict", "suppliers", "observations"], w)
        m = c.get("supply_math")
        if m:
            need(m, ["unit", "per_robot", "today_units", "today_label", "today_note", "today_source", "today_url", "today_grade", "assumption_note"], f"{w}.supply_math")
            urls.setdefault(m.get("today_url"), f"{w}.supply_math")
        elif not c.get("supply_math_note"):
            problems.append(f"{w}: supply_math is empty and supply_math_note is missing")
        for i, s in enumerate(c.get("suppliers", [])):
            need(s, ["name", "country", "region", "capacity", "date"], f"{w}.suppliers[{i}]")
            sourced(s, f"{w}.suppliers[{i}] {s.get('name')}")
            if s.get("region") not in ("west", "china"):
                problems.append(f"{w}.suppliers[{i}]: region {s.get('region')!r}")
        for i, o in enumerate(c.get("observations", [])):
            need(o, ["date", "metric", "region", "value"], f"{w}.observations[{i}]")
            sourced(o, f"{w}.observations[{i}] {o.get('metric')}")
            if o.get("region") not in ("west", "china"):
                problems.append(f"{w}.observations[{i}]: region {o.get('region')!r}")
        for t in c.get("tickers", []):
            need(t, ["symbol", "name", "region"], f"{w}.tickers")


def market(path):
    if not path.exists():
        return
    d = json.loads(path.read_text())
    for k in ("actuals", "forecasts", "makers"):
        for i, r in enumerate(d.get("demand", {}).get(k, [])):
            sourced(r, f"demand.{k}[{i}]")
    for i, t in enumerate(d.get("triggers", [])):
        need(t, ["date", "status", "title", "why"], f"triggers[{i}]")
        sourced(t, f"triggers[{i}] {t.get('title')}")


def head(url):
    try:
        req = urllib.request.Request(url, headers={"User-Agent": UA, "Accept": "*/*"})
        with urllib.request.urlopen(req, timeout=25) as r:
            return url, r.status
    except urllib.error.HTTPError as e:
        return url, e.code
    except Exception as e:  # noqa: BLE001
        return url, type(e).__name__


def main():
    components(ROOT / "data" / "components.json")
    market(ROOT / "data" / "market.json")
    for p in problems:
        print("FIELD ", p)
    if "--links" in sys.argv:
        urls.pop(None, None)
        with ThreadPoolExecutor(12) as ex:
            for url, status in ex.map(head, list(urls)):
                if status != 200:
                    print(f"LINK   {status}  {url}  ({urls[url]})")
        print(f"{len(urls)} links requested")
    print(f"{len(problems)} field problems")
    sys.exit(1 if problems else 0)


if __name__ == "__main__":
    main()
