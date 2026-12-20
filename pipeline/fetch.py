#!/usr/bin/env python3
"""Fetch the share prices of the listed suppliers named in data/components.json.

Standard library only, no API keys. Writes data/series.json. Each ticker is
independent: if one fails, it holds {"error": "..."} and the rest are written.
"""
import json, urllib.parse, urllib.request
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
UA = "Mozilla/5.0 (united-humanoids data fetch)"
BASE = "2026-01-01"   # returns are measured from the first trading day of 2026


def get(url, timeout=40):
    req = urllib.request.Request(url, headers={"User-Agent": UA})
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return r.read().decode("utf-8", "replace")


def price(symbol):
    start = int(datetime.fromisoformat(BASE).replace(tzinfo=timezone.utc).timestamp())
    end = int(datetime.now(timezone.utc).timestamp())
    j = json.loads(get("https://query1.finance.yahoo.com/v8/finance/chart/"
                       f"{urllib.parse.quote(symbol)}?period1={start}&period2={end}&interval=1d"))
    res = j["chart"]["result"][0]
    ser = [(datetime.fromtimestamp(t, timezone.utc).date().isoformat(), c)
           for t, c in zip(res["timestamp"], res["indicators"]["quote"][0]["close"]) if c is not None]
    (d0, c0), (d1, c1) = ser[0], ser[-1]
    return {"currency": res["meta"].get("currency"), "base_date": d0, "base_close": round(c0, 2),
            "latest_date": d1, "latest_close": round(c1, 2), "return": round(c1 / c0 - 1, 4)}


def main():
    comps = json.loads((ROOT / "data" / "components.json").read_text())["components"]
    out, failed = {}, []
    for c in comps:
        for t in c.get("tickers", []):
            sym = t["symbol"]
            if sym in out:
                continue
            try:
                out[sym] = price(sym)
            except Exception as e:  # noqa: BLE001
                out[sym] = {"error": f"{type(e).__name__}: {e}"}
                failed.append(sym)
    data = {"generated_at": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%MZ"),
            "source": "Yahoo Finance daily closes, local currency, not total return",
            "base": BASE, "prices": out}
    (ROOT / "data" / "series.json").write_text(json.dumps(data, indent=1) + "\n")
    print(f"{len(out) - len(failed)} of {len(out)} prices fetched" + (f"; failed: {', '.join(failed)}" if failed else ""))


if __name__ == "__main__":
    main()
