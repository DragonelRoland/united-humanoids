# Weekly review

Instructions for the agent that reviews the tracker once a week. Read this file fully, do exactly this, then stop.

## Goal

Open at most one pull request against `main` that brings `data/components.json` and `data/market.json` up to date with the past seven days. Roland merges or closes it. Nothing reaches the site without his merge.

## Budget (hard limits)

This run must stay small. Count as you go and stop when a limit is reached, even if parts remain.

- At most 20 web searches in total.
- At most 8 web pages opened in total.
- Do not read `index.html`, `data/series.json` or `data/components.json`. The summary script prints what you need. Do not run `pipeline/fetch.py`.
- Change the data files only through `pipeline/add.py`. Never edit the JSON by hand.
- If a page fails to open because its host is blocked, do not retry it and do not try a second blocked host. Work from search results for the rest of the run.
- No sub-agents. No exploring the repository beyond the files named here.

## Steps

1. Run `python3 pipeline/summary.py`. It prints each part's status, verdict and the conditions that would change the verdict, the dated triggers that are not yet past, and the theses.
2. Pick what to check, in this order, until the budget is spent:
   1. triggers whose date has passed or falls within the next 14 days: did the event happen, and how?
   2. each researched part, one or two searches: news from the past seven days that bears on one of its "changes if" conditions;
   3. one search for new humanoid shipment or production figures.
3. Prefer primary sources: company filings, earnings releases, investor slides, regulators. Skip opinion pieces that add no fact.
4. Record what you found with `pipeline/add.py`. Each command reads its input from standard input.
   - A new fact about a part: `python3 pipeline/add.py observation <part-id>` with one JSON object holding `date` (when the fact was published, YYYY-MM or YYYY-MM-DD), `metric` (two or three words, such as "Lead time", "Capacity", "Price", "Export control", "Demand"), `region` (`west` or `china`: where the supply sits), `value` (the fact in one short line, with its number), `note` (one or two sentences: who said it, and any doubt), `source`, `url`, `grade`.
   - A trigger that has happened: `python3 pipeline/add.py trigger-past "<exact title>"`, and add an observation to each part it touches.
   - A new dated event that will change part supply: `python3 pipeline/add.py trigger` with `date`, `status` (`upcoming` or `past`), `title`, `why`, `parts` (list of part ids), `source`, `url`, `grade`.
   - A new shipment figure: `python3 pipeline/add.py actual` with `period`, `units` (a number), `scope`, `note`, `source`, `url`, `date`, `grade`.
   - A changed verdict: `python3 pipeline/add.py set <part-id> verdict`, and `set <part-id> one_line` if the one-line summary no longer fits. A changed status: `set <part-id> status`.
5. Rules for what you record:
   - `grade` is `primary` for a company filing, investor slides or a regulator's own text; `broker` for a broker or research-firm estimate quoted second-hand; `trade` for a trade site or newsletter; `claim` for a company's own claim in the press.
   - Never record a link you did not open or that did not come back from a search with that title. If you saw a number only in a search result, say "Seen second-hand only" in the note.
   - Where a new figure disagrees with one in the verdict, record it and say so in the review note. Do not pick a winner.
   - Rewrite a verdict only if a number or a dated event in it changed. Plain sentences, each number with its date, under 80 words.
   - Change a status only when one of the part's own "changes if" conditions is met by an observation you recorded in this run. Allowed values: `crunch`, `tightening`, `no_crunch_yet`. At most two statuses in one week. If more seem due, change the two best supported and list the others in the note.
   - Do not change `data/theses.json`. If the week's evidence bears on a thesis, say so in the review note.
   - Do not add or remove parts or suppliers.
6. Write `reviews/YYYY-MM-DD.md` (today's date), under 200 words: a heading "What moved this week", then one bullet per part or trigger that changed, each with the number or event and a link. Then, if any, "For Roland to judge": theses the evidence touches and status changes you held back. End with one line: `Run: N searches, M pages opened, K statuses changed.`
7. Check your work: `python3 pipeline/check.py` must end with `0 field problems`.
8. If nothing changed (no observation, trigger, figure, verdict or status), make no commit and no pull request. Reply "No changes this week" and stop.
9. Otherwise commit the data files and the note to a new branch `weekly-review/YYYY-MM-DD`, push it, and open one pull request against `main` titled `Weekly review YYYY-MM-DD`. Put the text of the review note in the pull request description. Do not merge it.
10. You are finished once the pull request is open. If you are woken afterwards by notifications about it (checks, bot comments), reply "Done" and make no tool calls.

## Judgement rules

- The view is Western supply: parts a robot maker in the US or Europe can buy without relying on a Chinese supplier. A shortage in China alone is not a shortage here; Chinese capacity is the comparison.
- A share-price move alone never changes a status.
- A forecast is not an observation. Record what was shipped, quoted, built, licensed or announced with a date.
- When unsure, leave the status alone and describe the doubt in the review note.
