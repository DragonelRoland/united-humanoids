# Corrections

A figure is wrong, out of date or missing? There are three ways to say so. Each needs a link to the page that states the right figure.

| Way | Needs | What you do |
|---|---|---|
| Report it | A GitHub account | [Open an issue](https://github.com/DragonelRoland/united-humanoids/issues/new/choose) and fill in the form. On the site, the link at the end of a robot's sheet names the robot for you. |
| Change it yourself | A GitHub account | Open the model's file in `data/models/`, click the pencil and edit. GitHub copies the repository for you and turns your edit into a pull request. |
| Write a mail | Nothing | roland@unitedhumanoids.org |

## What counts as a source

- The maker's own page, spec sheet, manual, filing or launch post counts most. Trade press and broker notes are entered with their grade. The grades are in `data/SCHEMA.md`.
- Wikipedia and other robot directories are leads, not sources.
- A plan or a target is never entered as a fact.
- Where two sources disagree, both figures are shown. Nobody picks a winner by deleting the other.

## If you work for the maker

Say so. Your confirmation is shown on the robot's sheet with its date. You may be asked to confirm from a company mail address. An image is changed or removed the same day.

## A pull request

- One file per robot in `data/models/`, one per maker in `data/companies/`. Makers that were checked and are not listed are in `data/watchlist.json`.
- A figure is an object with `value`, `as_of`, `source`, `url` and `grade`. The exact shapes are in `data/SCHEMA.md`.
- Leave `data/directory.json` alone. It is built from the other files when your change is merged.
- `python3 pipeline/directory.py check` must end with `0 field problems`. It needs Python 3 and nothing else, and it runs on every pull request.

## What happens next

Every report is read against its source. If the source states the figure, the entry is changed and the issue or pull request is closed with a link to the change. If not, you get the reason.

## Licence

What you send is published with the rest of the data under CC BY 4.0.
