# Humanoid Onramp

Which parts run short as humanoid robots go from thousands to millions a year, and at what volume. Seen from the West: parts a robot maker in the US or Europe can buy without a Chinese supplier.

This repository is the database. The site is one static page that reads two files.

| File | What it holds | Who changes it |
|---|---|---|
| `data/components.json` | One entry per part: status, verdict, suppliers, dated observations, each with source and source grade | A person, or an agent through a pull request |
| `data/theses.json` | The theses and what the evidence says about each | A person, or an agent through a pull request |
| `data/market.json` | Robot shipments, forecasts, makers, and dated events that change part supply | A person, or an agent through a pull request |
| `data/series.json` | Share prices of the listed suppliers named in `components.json` | `pipeline/fetch.py`, daily |
| `pipeline/check.py` | Checks required fields and, with `--links`, that every source link loads | |
| `pipeline/fetch.py` | The fetch script. Python standard library only, no API keys | |
| `pipeline/weekly-review.md` | Rules for the weekly review agent | |
| `pipeline/summary.py` | Prints the state the weekly review needs | |
| `pipeline/add.py` | Adds an observation, trigger or shipment figure, or changes a verdict, with checks | |
| `reviews/` | One note per weekly review that proposed a change | The weekly review |
| `index.html` | The page | |

## Run it

```
python3 pipeline/fetch.py        # refresh data/series.json
python3 -m http.server 8000      # then open http://localhost:8000
```

## Rules

- Every number has a date, a link and a source grade: primary, broker, trade or claim.
- Where sources disagree, both figures are shown.
- A verdict changes only through a commit to `data/components.json`.
- Verdicts are one reader's judgement. Nothing here is investment advice.

## Status

Six parts researched on 2026-12-20. Share prices refresh daily. Once a week an agent searches for news on each part and proposes changes in a pull request. Nothing changes without a merge.

Not affiliated with any company named here.
