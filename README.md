# United Humanoids

A directory of humanoid robot models: what is inside them and how many exist. Every figure has a date, a source link and a source grade. Where a maker publishes nothing, the entry says so.

The second page tracks which parts run short as production goes from thousands to millions a year (first published as Humanoid Onramp).

Site: https://unitedhumanoids.org/

This repository is the database. The site is two static pages that read JSON files.

## The directory

| File | What it holds | Who changes it |
|---|---|---|
| `data/models/<id>.json` | One robot model: body, actuators, hands, sensors, compute, battery, price, units shipped, customers, supplier links | A person, or an agent through a pull request |
| `data/companies/<id>.json` | One maker: headquarters, ownership, funding, shipments per year, plans, factories | Same |
| `data/watchlist.json` | Makers that were checked and are not listed, each with the reason | Same |
| `data/SCHEMA.md` | Every field, the source grades and the rules | |
| `data/directory.json` | Built from the files above. The page reads only this | `pipeline/directory.py build` |
| `data/land.json` | Map outline, from Natural Earth 1:10m land (public domain), packed | `pipeline/directory.py map` |
| `img/<id>.png` | The maker's own image of the robot, cut out | `pipeline/directory.py images` (macOS) |
| `pipeline/directory.py` | Checks every file, builds `directory.json`, fetches images | |
| `pipeline/research-brief.md`, `pipeline/image-brief.md` | Instructions for the agent that researches a model or finds its image | |
| `index.html` | The directory page: list, line-up, map | |
| `icon.svg`, `favicon.ico`, `apple-touch-icon.png` | The browser-tab icon. The other two are rendered from `icon.svg` | |
| `og.png`, `pipeline/card.html` | The picture a link to the site shows when it is pasted into a chat or a post (1200 x 630). `og.png` is a screenshot of `card.html`. Both pages name it in their `og:` tags | |

**Which makers are in.** Every maker based in the US, Canada, Europe, the UK or Israel that has shown real hardware. A maker elsewhere is in if a named source gives it 1,000 or more humanoids shipped in one calendar year, or if a buyer in the US or Europe can order one of its models at a public price. Robots on a wheeled base count.

**Add or correct a model.** By issue, pull request or mail: see [CONTRIBUTING.md](CONTRIBUTING.md).

## The parts page

| File | What it holds | Who changes it |
|---|---|---|
| `data/components.json` | One entry per part: status, verdict, suppliers, dated observations | A person, or an agent through a pull request |
| `data/theses.json` | The theses and what the evidence says about each | Same |
| `data/market.json` | Robot shipments, forecasts, and dated events that change part supply | Same |
| `data/series.json` | Share prices of the listed suppliers | `pipeline/fetch.py`, daily |
| `pipeline/check.py`, `pipeline/summary.py`, `pipeline/add.py` | Checks and helpers for the parts data | |
| `pipeline/weekly-review.md`, `reviews/` | Rules and notes of the weekly review | The weekly review |
| `parts.html` | The parts page | |

## Run it

```
python3 pipeline/directory.py build   # check the model files and rebuild data/directory.json
python3 pipeline/fetch.py             # refresh data/series.json
python3 -m http.server 8000           # then open http://localhost:8000
```

## Rules

- Every number has a date, a link and a source grade: primary, spec, teardown, broker, trade or claim.
- Where sources disagree, both figures are shown. A plan or a target is never entered as a fact.
- Wikipedia and other robot directories are leads, not sources.
- Verdicts on the parts page are one reader's judgement. Nothing here is investment advice.

## Licence

The data in `data/` is free to use with credit: CC BY 4.0, credit "United Humanoids" with a link. The code is published for reading and has no open-source licence. The images in `img/` belong to the robot makers and are not covered by the data licence; a maker that wants its image changed or removed gets that done the same day.

Not affiliated with any company named here.
