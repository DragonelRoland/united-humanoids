# Research brief: one robot model

Instructions for the agent that fills a model record and its company record. Read this file and `data/SCHEMA.md` fully, do exactly this, then stop.

## What counts

Accuracy and honest gaps matter more than completeness. A field marked "not published" is a good result. A guessed or unsourced number is a failure.

## Steps

1. Read `data/SCHEMA.md`. Follow it exactly: field names, the three figure shapes, the grades, the rules at the end.
2. Find the model as it stands today: the current generation the maker sells or shows. Earlier generations go in `one_line` and `predecessor`, never into this model's fields.
3. Research in this order of preference:
   1. the maker's own pages: product and spec page, launch post, news posts, manuals, developer documentation, press releases;
   2. filings, prospectuses and regulator documents;
   3. independent teardowns and lab tests;
   4. statements by executives on calls, in interviews or on social media, with a link: grade `claim`;
   5. trade press and research firms.
4. For every field of the schema, either find a figure or establish that the maker does not publish it. Then record which maker page you checked.
5. Put real effort into the fields other directories skip:
   - actuators per joint group: type, transmission, motor, in-house or supplier, count, peak torque;
   - hands: degrees of freedom, drive, who makes them;
   - compute chip and battery capacity;
   - units of this model delivered to customers, and what the source counts;
   - named customers, and where the robot is built;
   - named part suppliers: roller screws, reducers (strain-wave, planetary or cycloidal), motors and magnets, force and torque sensors, hands, compute.
6. `image`: find the maker's own product image of the whole robot. Give the direct link to the image file and the page it sits on. Do not download it. If the maker shows no such image, set `image` to null.
7. `measured`: add an entry only for a result somebody measured, such as a lab test, a competition result with a number, or a maker's reported hours and parts handled at a customer. Otherwise leave the list empty.
8. Write the files named in your task. Valid JSON, UTF-8, 1-space indent.
9. Check them: `python3 pipeline/directory.py check` must end with `0 field problems` for your files. Problems in other agents' files are not yours to fix.

## Rules

- Only cite a link you opened yourself. If you saw a number only in a search result, grade it `trade` and say "seen second-hand only" in the note.
- Wikipedia and other robot directories are leads, not sources. Never cite them for a spec, a price or a count.
- Supplier links: `confirmed` only if the maker or the supplier says so. Named press or broker reports are `reported`. Unnamed sources are `rumoured`. Leave out any supplier you cannot source.
- A reducer link carries `type`: the kind of gearbox its source names, or `not stated`. Never infer the type from the supplier's name.
- Where sources disagree, keep both as a list. Do not pick a winner.
- A price target or a planned date is not a price or a date. Put it next to a `not_published` object, as a list.
- Convert to the field's unit and put the maker's wording in the note ("maker states 5 ft 8 in").
- A note is one sentence, at most 160 characters. No praise, no marketing words.
- `one_line` is one plain sentence: what it is and where it stands.
- `name` is the model's name as the maker writes it, without the maker's name and without brackets: "Digit", not "Agility Digit 5 (new)". The generation goes in `generation`.
- Use the maker's own website. If a lead gives a web address that does not load, search for the maker's real site before concluding anything.
- Set `last_reviewed` to today and `confirmed_by_maker` to null.
- If a company file already exists, do not change it. Report what you would change.
- Touch no other file. Do not run git. Do not create other files.

## File layout

Model file, top-level keys: `id, company, name, generation, predecessor, form, last_reviewed, confirmed_by_maker, one_line, status, announced, first_delivery, tasks, body, actuators, hands, sensors, compute, ai, battery, commercial, parts, image, measured`.

- `body`, `hands`, `sensors`, `compute`, `ai`, `battery`, `commercial` are objects holding the sub-fields named in the schema. `body.height_cm` is `{"body": {"height_cm": {...}}}`.
- `actuators` is `{"summary": figure, "count": figure, "groups": [...]}`. Add `"made"` (a figure: "in-house" or the supplier's name) only when a source says who makes the actuators of the whole robot and no joint group does.
- A price names what it buys: if the maker sells more than one version, give `"version"` on each price, and say in the note what the cheaper one lacks (development access, hands).
- Every sub-field named in the schema must be present: a figure, a `not_published` object, or a list.

Company file: the keys in the schema's company section. `hq` needs the city's latitude and longitude in decimal degrees. `inclusion.rule` is `west` for makers based in the US, Canada, Europe, the UK or Israel. For all others it is `volume` (a named source gives 1,000 or more humanoids shipped in one calendar year) or `reach` (a buyer in the US or Europe can order a model at a public price), with the sourced fact in `inclusion.note`.

## Final message

Under 150 words: how many model fields are published, the two figures you trust least and why, any conflict between sources, any page that refused to load.
