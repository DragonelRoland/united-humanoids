#!/usr/bin/env python3
"""The robot directory: check the company and model files, and build the one file the page reads.

Standard library only. Prints only what needs attention.

  python3 pipeline/directory.py check          # structure; exit code 1 on a field problem
  python3 pipeline/directory.py check --links  # also request every source URL
  python3 pipeline/directory.py build          # check, then write data/directory.json
  python3 pipeline/directory.py due            # the re-checks in data/recheck.json whose date has come
  python3 pipeline/directory.py images [id ...]  # macOS only: fetch each maker image, cut the robot out to img/<id>.png
  python3 pipeline/directory.py map <ne_10m_land.geojson>   # one-off: write data/land.json from Natural Earth 1:10m land

The schema is in data/SCHEMA.md.
"""
import datetime, json, math, re, subprocess, sys, urllib.request, urllib.error
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "data"
GRADES = {"primary", "spec", "teardown", "broker", "trade", "claim"}
UA = "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/126 Safari/537.36"

# Every field of a model that is one figure (or a list of figures). The page counts
# "published x of n" over exactly this list.
FIELDS = [
    "status", "announced", "first_delivery", "tasks",
    "body.height_cm", "body.weight_kg", "body.dof_total", "body.dof_breakdown", "body.payload_kg", "body.speed_m_s",
    "actuators.summary", "actuators.count",
    "hands.dof", "hands.type", "hands.tactile", "hands.made",
    "sensors.cameras", "sensors.lidar", "sensors.force_torque",
    "compute.chip", "compute.memory", "ai.model", "ai.partner",
    "battery.capacity_wh", "battery.runtime_h", "battery.charge",
    "commercial.price_usd", "commercial.availability", "commercial.units_shipped", "commercial.manufacturer",
]
COMPANY_FIELDS = ["founded", "ownership", "funding", "headcount"]
FORMS = {"biped", "wheeled", "other"}
STATUS = {"concept", "prototype", "pilot", "production", "discontinued"}
GROUPS = {"legs", "arms", "waist", "neck", "hands"}
RELATIONS = {"confirmed", "reported", "rumoured"}
REDUCER_TYPES = {"strain-wave", "planetary", "cycloidal", "not stated"}
problems, urls = [], {}


def get(obj, path):
    for k in path.split("."):
        obj = obj.get(k) if isinstance(obj, dict) else None
    return obj


def sourced(o, where, need_date=True):
    if isinstance(o.get("note"), str) and len(o["note"]) > 160:
        problems.append(f"{where}: note is {len(o['note'])} characters, limit 160")
    for k in ["source", "url", "grade"] + (["as_of"] if need_date else []):
        if o.get(k) in (None, ""):
            problems.append(f"{where}: missing {k}")
    if o.get("grade") and o["grade"] not in GRADES:
        problems.append(f"{where}: grade {o['grade']!r} not allowed")
    u = o.get("url")
    if u:
        if not str(u).startswith("http"):
            problems.append(f"{where}: url is not a link")
        urls.setdefault(u, where)


def figure(f, where):
    """One figure, or a list of figures where sources disagree."""
    if f is None:
        problems.append(f"{where}: field is missing")
        return
    for i, o in enumerate(f if isinstance(f, list) else [f]):
        w = where if not isinstance(f, list) else f"{where}[{i}]"
        if not isinstance(o, dict):
            problems.append(f"{w}: not an object")
        elif o.get("status") == "not_researched":
            pass
        elif o.get("status") == "not_published":
            if not o.get("checked"):
                problems.append(f"{w}: not_published without a checked date")
            if o.get("checked_url"):
                urls.setdefault(o["checked_url"], w)
        elif "value" in o and o["value"] not in (None, ""):
            sourced(o, w)
        else:
            problems.append(f"{w}: neither a value nor a status")


def published(f):
    """True if the first entry carries a value. A press figure listed after
    'not published' does not make the field published."""
    o = f[0] if isinstance(f, list) and f else f
    return isinstance(o, dict) and o.get("value") not in (None, "")


def load(folder):
    out = {}
    for p in sorted((DATA / folder).glob("*.json")):
        try:
            d = json.loads(p.read_text())
        except json.JSONDecodeError as e:
            problems.append(f"{folder}/{p.name}: not valid JSON ({e})")
            continue
        if d.get("id") != p.stem:
            problems.append(f"{folder}/{p.name}: id {d.get('id')!r} does not match the file name")
        out[p.stem] = d
    return out


def check():
    parts = {c["id"] for c in json.loads((DATA / "components.json").read_text())["components"]}
    companies, models = load("companies"), load("models")
    for cid, c in companies.items():
        w = f"companies/{cid}"
        for k in ("name", "region", "country", "last_reviewed"):
            if not c.get(k):
                problems.append(f"{w}: missing {k}")
        if c.get("region") not in ("west", "china", "other"):
            problems.append(f"{w}: region {c.get('region')!r}")
        hq = c.get("hq") or {}
        if not (isinstance(hq.get("lat"), (int, float)) and -90 <= hq["lat"] <= 90
                and isinstance(hq.get("lon"), (int, float)) and -180 <= hq["lon"] <= 180):
            problems.append(f"{w}.hq: lat and lon missing or out of range")
        if not hq.get("city"):
            problems.append(f"{w}.hq: missing city")
        for k in COMPANY_FIELDS:
            figure(c.get(k), f"{w}.{k}")
        for i, s in enumerate(c.get("shipments") or []):
            sourced(s, f"{w}.shipments[{i}]")
            if not isinstance(s.get("units"), (int, float)):
                problems.append(f"{w}.shipments[{i}]: units is not a number")
            for k in ("period", "scope"):
                if not s.get(k):
                    problems.append(f"{w}.shipments[{i}]: missing {k}")
            if s.get("counts") not in ("shipped", "made", "other"):
                problems.append(f"{w}.shipments[{i}]: counts must be shipped, made or other")
        for i, s in enumerate(c.get("factories") or []):
            sourced(s, f"{w}.factories[{i}]")
        for i, s in enumerate(c.get("plans") or []):
            figure(s, f"{w}.plans[{i}]")
        if (c.get("inclusion") or {}).get("rule") not in ("west", "volume", "reach"):
            problems.append(f"{w}.inclusion: rule must be west, volume or reach")
    for mid, m in models.items():
        w = f"models/{mid}"
        for k in ("name", "company", "form", "last_reviewed", "one_line"):
            if not m.get(k):
                problems.append(f"{w}: missing {k}")
        if m.get("company") not in companies:
            problems.append(f"{w}: company {m.get('company')!r} has no file")
        if m.get("form") not in FORMS:
            problems.append(f"{w}: form {m.get('form')!r}")
        for k in FIELDS:
            figure(get(m, k), f"{w}.{k}")
        st = get(m, "status")
        st = st[0] if isinstance(st, list) and st else st
        if isinstance(st, dict) and st.get("value") and st["value"] not in STATUS:
            problems.append(f"{w}.status: {st['value']!r} not allowed")
        if get(m, "actuators.made") is not None:  # optional: who makes the actuators of the whole robot
            figure(get(m, "actuators.made"), f"{w}.actuators.made")
        pr = get(m, "commercial.price_usd")
        for i, o in enumerate(pr if isinstance(pr, list) else [pr]):
            if isinstance(o, dict) and "version" in o and not (isinstance(o["version"], str) and o["version"].strip()):
                problems.append(f"{w}.commercial.price_usd[{i}]: version must name the version the price buys")
        for i, g in enumerate(get(m, "actuators.groups") or []):
            sourced(g, f"{w}.actuators.groups[{i}]")
            if g.get("group") not in GROUPS:
                problems.append(f"{w}.actuators.groups[{i}]: group {g.get('group')!r}")
        for i, c in enumerate(get(m, "commercial.customers") or []):
            sourced(c, f"{w}.customers[{i}]")
        img = m.get("image")
        if img is not None:
            for k in ("url", "page", "credit", "as_of"):
                if not img.get(k):
                    problems.append(f"{w}.image: missing {k}")
            if "full_body" in img and not isinstance(img["full_body"], bool):
                problems.append(f"{w}.image: full_body must be true or false")
            if "generated" in img and not (isinstance(img["generated"], str) and img["generated"].strip()):
                problems.append(f"{w}.image: generated must say which part of the picture is AI-generated")
            c = img.get("crop")
            if c is not None and not (isinstance(c, list) and len(c) == 4 and all(isinstance(x, (int, float)) and 0 <= x <= 1 for x in c)):
                problems.append(f"{w}.image: crop must be four fractions [x0, y0, x1, y1]")
        for i, r in enumerate(m.get("measured") or []):
            sourced(r, f"{w}.measured[{i}]")
            if r.get("kind") not in ("lab", "competition", "maker"):
                problems.append(f"{w}.measured[{i}]: kind {r.get('kind')!r}")
            for k in ("what", "event"):
                if not r.get(k):
                    problems.append(f"{w}.measured[{i}]: missing {k}")
        for i, p in enumerate(m.get("parts") or []):
            sourced(p, f"{w}.parts[{i}]")
            if p.get("part") not in parts:
                problems.append(f"{w}.parts[{i}]: part {p.get('part')!r} is not on the parts page")
            if p.get("relation") not in RELATIONS:
                problems.append(f"{w}.parts[{i}]: relation {p.get('relation')!r}")
            if p.get("part") == "reducers" and p.get("type") not in REDUCER_TYPES:
                problems.append(f"{w}.parts[{i}]: a reducer link needs type, one of {sorted(REDUCER_TYPES)}")
    rc = DATA / "recheck.json"
    if rc.exists():  # data points to look at again on a date
        seen = set()
        for i, e in enumerate(json.loads(rc.read_text()).get("entries", [])):
            w = f"recheck[{i}]"
            for k in ("id", "what", "due", "how", "added"):
                if not e.get(k):
                    problems.append(f"{w}: missing {k}")
            if e.get("id") in seen:
                problems.append(f"{w}: id {e.get('id')!r} is used twice")
            seen.add(e.get("id"))
            if not re.fullmatch(r"\d{4}-\d{2}-\d{2}", str(e.get("due", ""))):
                problems.append(f"{w}: due must be YYYY-MM-DD")
            for mid in e.get("models") or []:
                if mid not in models:
                    problems.append(f"{w}: model {mid!r} does not exist")
    return companies, models


def due():
    """Print the re-checks that are due, oldest first."""
    today = datetime.date.today().isoformat()
    es = sorted((e for e in json.loads((DATA / "recheck.json").read_text())["entries"] if e["due"] <= today), key=lambda e: e["due"])
    for e in es:
        print(f"- due {e['due']}: {e['what']}\n  models: {', '.join(e.get('models') or []) or 'none'}\n  how: {e['how']}")
    print(f"{len(es)} re-checks due")


def head(url):
    try:
        req = urllib.request.Request(url, headers={"User-Agent": UA, "Accept": "*/*"})
        with urllib.request.urlopen(req, timeout=25) as r:
            return url, r.status
    except urllib.error.HTTPError as e:
        return url, e.code
    except Exception as e:
        return url, type(e).__name__


def links():
    with ThreadPoolExecutor(12) as ex:
        res = list(ex.map(head, urls))
    bad = [(u, s) for u, s in res if s != 200]
    for u, s in bad:
        print(f"  {s}  {u}   ({urls[u]})")
    print(f"{len(urls)} links, {len(bad)} did not return 200")


def build(companies, models):
    comp = json.loads((DATA / "components.json").read_text())
    out = {
        "built": datetime.date.today().isoformat(),
        "fields": FIELDS,
        "grades": {
            "primary": "Company filing, prospectus, investor slides or a regulator's text",
            "spec": "The maker's own spec sheet, product page or launch post",
            "teardown": "Independent teardown or measurement",
            "broker": "Research-firm or broker estimate",
            "trade": "Trade press or newsletter",
            "claim": "A statement by the company or its executives",
        },
        "parts": {c["id"]: {"name": c["name"], "status": c["status"], "label": comp["statuses"][c["status"]]}
                  for c in comp["components"]},
        "companies": companies,
        "models": sorted(models.values(), key=lambda m: m["id"]),
        "watchlist": json.loads((DATA / "watchlist.json").read_text())["entries"] if (DATA / "watchlist.json").exists() else [],
    }
    for m in out["models"]:  # the page shows an image only when its cut-out exists
        if m.get("image"):
            f = ROOT / "img" / f"{m['id']}.png"
            m["image"] = dict(m["image"], file=f"img/{m['id']}.png") if f.exists() else dict(m["image"], file=None)
    (DATA / "directory.json").write_text(json.dumps(out, ensure_ascii=False, separators=(",", ":")) + "\n")
    n = sum(len(FIELDS) for _ in models)
    pub = sum(published(get(m, k)) for m in models.values() for k in FIELDS)
    print(f"{len(models)} models, {len(companies)} companies, {pub} of {n} fields published")


# --- images ------------------------------------------------------------------
def images(models, only):
    """Fetch each model's maker image and cut the robot out. The agent then looks at img/<id>.png
    and sets image.full_body (and image.crop if the cut needs a box) in the model file."""
    cache = ROOT / ".cache"
    raw = cache / "img-raw"
    raw.mkdir(parents=True, exist_ok=True)
    (ROOT / "img").mkdir(exist_ok=True)
    tool, code = cache / "cutout", ROOT / "pipeline" / "cutout.swift"
    if not tool.exists() or tool.stat().st_mtime < code.stat().st_mtime:
        subprocess.run(["swiftc", "-O", str(code), "-o", str(tool)], check=True, capture_output=True)
    for m in sorted(models.values(), key=lambda m: m["id"]):
        img, out = m.get("image"), ROOT / "img" / f"{m['id']}.png"
        if not img or (only and m["id"] not in only) or (not only and out.exists()):
            continue
        src = raw / m["id"]
        try:
            req = urllib.request.Request(img["url"], headers={"User-Agent": UA, "Referer": img["page"]})
            src.write_bytes(urllib.request.urlopen(req, timeout=40).read())
        except Exception as e:
            print(f"  {m['id']}: fetch failed: {e}")
            continue
        cmd = [str(tool), str(src), str(out), "720"] + ([",".join(str(x) for x in img["crop"])] if img.get("crop") else [])
        r = subprocess.run(cmd, capture_output=True, text=True)
        print(f"  {m['id']}: " + (f"img/{m['id']}.png" if r.returncode == 0 else (r.stdout.strip() or r.stderr.strip())[:200]))


# --- map outline -------------------------------------------------------------
A1, A2, A3, A4, M = 1.340264, -0.081106, 0.000893, 0.003796, math.sqrt(3) / 2
W = 2000.0
S = W / (2 * math.pi / (M * A1))


def project(lon, lat):
    """Equal Earth projection. The page uses the same formula to place the dots."""
    t = math.asin(M * math.sin(math.radians(lat)))
    t2 = t * t
    t6 = t2 * t2 * t2
    x = math.radians(lon) * math.cos(t) / (M * (A1 + 3 * A2 * t2 + t6 * (7 * A3 + 9 * A4 * t2)))
    y = t * (A1 + A2 * t2 + t6 * (A3 + A4 * t2))
    return W / 2 + x * S, HEIGHT / 2 - y * S


HEIGHT = 2 * S * (math.pi / 3) * (A1 + A2 * (math.pi / 3) ** 2 + (math.pi / 3) ** 6 * (A3 + A4 * (math.pi / 3) ** 2))


def simplify(pts, eps):
    """Douglas-Peucker on a closed outline: drop the points that move the line by less than eps."""
    n = len(pts)
    if n < 5:
        return pts
    far = max(range(n), key=lambda i: (pts[i][0] - pts[0][0]) ** 2 + (pts[i][1] - pts[0][1]) ** 2)
    keep = [False] * n
    keep[0] = keep[far] = keep[n - 1] = True
    stack = [(0, far), (far, n - 1)]
    while stack:
        a, b = stack.pop()
        if b - a < 2:
            continue
        (ax, ay), (bx, by) = pts[a], pts[b]
        dx, dy = bx - ax, by - ay
        length = dx * dx + dy * dy
        worst, at = -1.0, -1
        for i in range(a + 1, b):
            px, py = pts[i]
            t = max(0.0, min(1.0, ((px - ax) * dx + (py - ay) * dy) / length)) if length else 0.0
            d = (px - ax - t * dx) ** 2 + (py - ay - t * dy) ** 2
            if d > worst:
                worst, at = d, i
        if worst > eps * eps:
            keep[at] = True
            stack += [(a, at), (at, b)]
    return [p for p, k in zip(pts, keep) if k]


def pack(ints):
    """Signed integers as text: zigzag, then 5 bits per character plus 63 (as in Google's polyline format)."""
    out = []
    for v in ints:
        v = (v << 1) ^ (v >> 63)
        while v >= 32:
            out.append(chr((32 | (v & 31)) + 63))
            v >>= 5
        out.append(chr(v + 63))
    return "".join(out)


EPS, MIN_AREA, Q = 0.012, 0.004, 0.01   # map units; one unit is about 17 km at 40 degrees north


def make_map(src):
    """src: ne_10m_land.geojson from Natural Earth. The page cuts and thins the outline to the view it shows."""
    geo = json.loads(Path(src).read_text())
    rings, points = [], 0
    for ft in geo["features"]:
        g = ft["geometry"]
        polys = g["coordinates"] if g["type"] == "MultiPolygon" else [g["coordinates"]]
        for poly in polys:
            ring = poly[0]
            if max(p[1] for p in ring) < -60:      # Antarctica
                continue
            pts = [project(lon, max(lat, -60)) for lon, lat in ring]
            area = abs(sum(pts[i][0] * pts[i - 1][1] - pts[i - 1][0] * pts[i][1] for i in range(len(pts)))) / 2
            if area < MIN_AREA:
                continue
            steps, last = [], None
            for x, y in simplify(pts, EPS):
                p = (round(x / Q), round(y / Q))
                if p != last:
                    steps.append(p)
                    last = p
            if len(steps) > 1 and steps[0] == steps[-1]:
                steps.pop()
            if len(steps) < 3:
                continue
            flat, px, py = [], 0, 0
            for x, y in steps:
                flat += [x - px, y - py]
                px, py = x, y
            rings.append((area, pack(flat)))
            points += len(steps)
    rings.sort(key=lambda r: -r[0])
    out = {"w": W, "h": round(HEIGHT, 1), "q": Q,
           "note": "Land outline from Natural Earth 1:10m (public domain), Equal Earth projection. "
                   "rings: one string per outline, largest first; x,y pairs in steps of q map units, "
                   "each a difference from the pair before, packed as zigzag integers, 5 bits per character plus 63.",
           "rings": [r[1] for r in rings]}
    (DATA / "land.json").write_text(json.dumps(out, separators=(",", ":")) + "\n")
    print(f"{len(rings)} outlines, {points} points, {(DATA / 'land.json').stat().st_size // 1024} KB")


if __name__ == "__main__":
    cmd = sys.argv[1] if len(sys.argv) > 1 else "check"
    if cmd == "map":
        make_map(sys.argv[2])
        sys.exit(0)
    if cmd == "due":
        due()
        sys.exit(0)
    companies, models = check()
    if cmd == "images":
        images(models, set(sys.argv[2:]))
        sys.exit(0)
    for p in problems:
        print("  " + p)
    print(f"{len(problems)} field problems")
    if "--links" in sys.argv:
        links()
    if cmd == "build" and not problems:
        build(companies, models)
    sys.exit(1 if problems else 0)
