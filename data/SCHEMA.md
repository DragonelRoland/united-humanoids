# Directory schema

One file per company in `data/companies/<id>.json`, one file per robot model in `data/models/<id>.json`. `pipeline/directory.py build` joins them into `data/directory.json`, the one file the page reads.

## The figure

Every fact that can be looked up is a **figure**: an object in one of three shapes.

Published:

```json
{"value": 61, "unit": "kg", "as_of": "2025-10-09",
 "source": "Figure, Introducing Figure 03",
 "url": "https://www.figure.ai/news/introducing-figure-03",
 "grade": "spec", "note": ""}
```

- `value`: a number where the field is numeric, else a short string. Convert to the field's unit; put the maker's original wording in `note` if you converted ("maker states 5 ft 8 in").
- `unit`: omit for strings.
- `as_of`: the date the source was published or the date the figure refers to, `YYYY-MM-DD` or `YYYY-MM`. Not today's date, unless the source is a live product page with no date; then use the day it was read and say "read on" in `note`.
- `source`: who says it, in a few words. `url`: the page that states it. Never a link that was not opened.
- `grade`: one of
  - `primary`: company filing, prospectus, investor slides, regulator's own text
  - `spec`: the maker's own spec sheet, product page, manual or launch post
  - `teardown`: an independent teardown or measurement
  - `broker`: a research-firm or broker estimate
  - `trade`: trade press or a newsletter
  - `claim`: a statement by the company or its executives, reported in the press, on an earnings call or on social media
- `note`: optional. Doubts, definitions (for payload: per arm, both arms, carried while walking), conversions.

Not published by the maker:

```json
{"status": "not_published", "checked": "2026-12-20",
 "checked_url": "https://www.figure.ai/figure", "note": ""}
```

Use this when the maker's own pages were read and the figure is not there, and no source of grade `primary`, `spec` or `teardown` gives it. If only press or broker figures exist, give a list instead: first the `not_published` object, then the press figures. The sheet then shows "not published" and lists what others report. The list shows the first of those figures in grey with a °, and its tooltip names the source.

Not yet researched: `{"status": "not_researched"}`.

Where sources disagree, the field is a **list** of figures, best grade first, then newest. Nobody picks a winner by deleting the other.

## Model file

```
id, company, name, generation, predecessor (model id or null)
                     name: as the maker writes it, without the maker's name and without brackets ("Digit", not "Agility Digit 5")
form                 "biped" | "wheeled" | "other"
last_reviewed        YYYY-MM-DD
confirmed_by_maker   null, or {"date": ..., "note": ...}
one_line             one plain sentence: what it is and where it stands. No praise.

status               figure; value is concept | prototype | pilot | production | discontinued
announced            figure; value is a date
first_delivery       figure; value is a date
tasks                figure; value is a list of tags from: logistics, automotive, manufacturing,
                     household, research, education, retail, hospitality, healthcare, hazardous, entertainment.
                     note carries the maker's own wording.

body.height_cm  body.weight_kg  body.dof_total  body.dof_breakdown (string, e.g. "legs 6x2, arms 7x2, waist 2, neck 3; hands not counted")
body.payload_kg  body.speed_m_s

actuators.summary    figure; one sentence: rotary or linear, in-house or bought
actuators.made       optional figure; who makes the actuators of the robot as a whole: "in-house" (the maker designs or
                     builds them itself) or the supplier's name. Set it only when a source says so for the whole robot and
                     no joint group below does; otherwise the list reads the groups. A deal that is signed but not yet
                     stated as fitted is "Name (agreed)" or "Name (planned)"; unnamed sources are "Name (reported)".
                     A supplier of the motors only is "Name motors".
actuators.count      figure; number of actuators in the body, hands excluded
actuators.groups     list (may be empty) of
    {"group": "legs" | "arms" | "waist" | "neck" | "hands",
     "type": "rotary" | "linear" | "tendon" | "hydraulic" | "unknown",
     "transmission": "strain-wave" | "planetary" | "cycloidal" | "quasi-direct-drive" |
                     "planetary roller screw" | "ball screw" | "tendon" | "unknown",
     "motor": string or null,
     "made": "in-house" | "supplier" | "unknown",
     "supplier": name or null,
     "count": number or null,
     "peak": string or null            (peak torque or force, with unit)
     + as_of, source, url, grade, note}
  Only add a group when a source states it. Do not infer a transmission from photos.

hands.dof            figure; active degrees of freedom per hand. note: total incl. passive, if stated
hands.type           figure; string: tendon | linkage | direct drive | gripper, plus where the motors sit
hands.tactile        figure; string
hands.made           figure; "in-house" or the supplier's name

sensors.cameras  sensors.lidar  sensors.force_torque      figures; strings

compute.chip  compute.memory                              figures; strings
ai.model             figure; the name of the control model or stack
ai.partner           figure; "in-house" or the partner's name

battery.capacity_wh  battery.runtime_h  battery.charge (string)

commercial.price_usd        figure; list price in USD for the version the entry's other figures describe. note: other
                            currencies, lease, deposit. Where the maker prices in euros only, "unit" is "EUR" and the value
                            is not converted.
                              "version": optional; the version this price buys, in the maker's words ("R1 Air"). Give it
                              whenever the maker sells more than one. Other versions follow in the list, each with its own.
                              If a cheaper version lacks something a buyer would assume (development access, hands),
                              the note says so.
commercial.availability     figure; string: who can order it today, and where
commercial.units_shipped    figure or list; cumulative units of THIS model delivered to customers. note: what the source counts
commercial.customers        list of {"name", "note", as_of, source, url, grade}
commercial.manufacturer     figure; string: own factory (name, city) or contract manufacturer

image                null, or {"url": direct link to the source, "page": the maker's page that shows or links it,
                     "credit": the maker's name, "as_of": the day it was read}
                     The maker must have made the image; the link need not be on the maker's own site.
                     "url" is one of three: an image file (jpg, png or webp), a video of the maker (a file,
                     or a video on its own YouTube, Vimeo, Bilibili or X account), or the maker's press kit
                     (an archive, or a file in a shared folder). Never an image from a news site, a dealer
                     or another third party. The cut-out never shows a person. pipeline/image-brief.md
                     has the full rule.
                       "frame_s": with a video, the second the frame was taken at.
                       "kit_file": with a press kit, the path of the image inside it.
                       "note": optional; says what was painted over in the source before the cut-out.
                     Prefer a full-body view of the whole robot, standing, on a plain background.
                     Set by the reviewer after looking at the cut-out, never by the research agent:
                       "full_body": true when the cut-out shows the whole robot standing; only then it
                                    stands in the line-up, scaled by its published height.
                       "generated": only when part of the picture is AI-generated: one or two sentences saying
                                which part is the maker's and which is generated. Shown under the picture on
                                the sheet and on hover in the line-up. Last resort, when the maker has shown
                                no more of the robot (pipeline/image-brief.md).
                       "crop": optional [x0, y0, x1, y1], fractions of the image, when it holds more than the robot.
                     `python3 pipeline/directory.py images` fetches the image and writes img/<id>.png.
                     It cannot fetch a video frame or a press-kit file; those cut-outs are made by hand
                     (pipeline/image-brief.md, steps 6 and 7).
                     Images belong to their makers. They are not covered by the data licence.
                     A maker that asks gets its image removed the same day.

measured             optional list. Only results somebody measured, never a spec-sheet claim:
    {"what": "half marathon", "value": 50.43, "unit": "min",
     "kind": "lab" | "competition" | "maker",
     "event": name of the test, lab or event,
     + as_of, source, url, grade, note}
  lab: an independent lab or teardown firm measured it. competition: a result at an organised event.
  maker: the maker's own measured run, reported with numbers (hours run, parts handled).

parts                list of links to parts tracked on the parts page
    {"part": "hands" | "roller-screws" | "reducers" | "ft-sensors" | "magnets" | "compute",
     "type": for "reducers" only, required there: "strain-wave" | "planetary" | "cycloidal" | "not stated",
     "supplier": name or null,
     "relation": "confirmed" | "reported" | "rumoured",
     "qty_per_robot": number or null,
     + as_of, source, url, grade, note}
  confirmed: the maker or the supplier says so. reported: named press or broker. rumoured: unnamed sources.
  type: the kind of gearbox this link's own source names. The parts page tracks strain-wave supply;
  planetary and cycloidal links are listed with it, under their own type. "not stated" if the source says only "reducers".
```

## Company file

```
id, name, aka (list), region ("west" | "china" | "other"), country
last_reviewed, confirmed_by_maker
hq                  {"city", "country", "lat", "lon", as_of, source, url, grade}   city level is enough
founded             figure; year
ownership           figure; string: private | listed (exchange: ticker) | subsidiary of X
funding             figure; total raised in USD. note: last round, date, lead, valuation
headcount           figure
factories           list of {"name", "city", "lat", "lon", "capacity_per_year", "status", as_of, source, url, grade, note}
shipments           list of {"period", "units", "scope", "counts", as_of, source, url, grade, note}
                    units is a number. scope says what is counted (all humanoids, one model, wheeled included or not)
                    counts is shipped (humanoids shipped, delivered or sold), made (humanoids produced, not stated
                    as delivered) or other (other robot types, units lent for tests). The page's default order and the
                    list's shipped column use the largest shipped figure of a maker for its models that have no figure
                    of their own; the list marks it "all models"
plans               list of figures; value is one sentence with its number
links               {"website", "careers", "press"}
inclusion           {"rule": "west" | "volume" | "reach", "note"}
```

## Rules

- A figure without a date and a link does not go in.
- A note is one sentence, at most 160 characters. It says what the reader needs to judge the figure: a definition, a doubt, a conversion. Nothing else.
- Read the maker's own pages first. In the files, press figures never replace "not published"; they sit after it. The list shows them in grey with a °, never in the maker's ink.
- Never write a link you did not open. If a number was seen only in a search result, say "seen second-hand only" in `note` and grade it `trade`.
- Do not estimate, average or convert a range into one number. A range goes in `note`, and `value` is the lower bound with "from" in `note`, or the field stays a string.
- Wikipedia and other robot directories are leads, not sources. Use them only for a company's founding year and stock listing, never for a spec, a price or a count.

## Watchlist: data/watchlist.json

Makers and models that were checked and are not listed. One entry each:

    {"name", "maker", "country", "why": one sentence with the number that decided it, "checked": day, "url": source or null}

An entry moves into the directory when a named source meets the inclusion rule, or when real hardware is shown.

## Re-checks

`data/recheck.json` lists data points that have to be looked at again on a date: a supplier that is agreed but not yet fitted, a link that rests on a press report, a customer a supplier has not named yet, a promise with a date.

```json
{"id": "agreed-not-fitted", "what": "the open question, in one or two sentences",
 "models": ["neura-4ne-1"], "due": "2027-03-29",
 "how": "where to look", "added": "2026-12-28"}
```

- Add an entry whenever you record a figure or a link that you know is provisional. `models` may be empty when the question is about a supplier.
- `due` is the day from which it is worth looking again: after a filing, a results call or a quarter.
- After the check, change the model files if something was found, then move `due` forward or delete the entry. A check that finds nothing still moves the date.
- `python3 pipeline/directory.py due` prints the entries that are due.

