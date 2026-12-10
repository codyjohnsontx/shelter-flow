# How many animals will Austin's shelter be caring for in a few weeks?

A forecast of animals in care at Austin Animal Center 2, 4 and 8 weeks ahead, built only from the
shelter's own public intake and outcome records. It is tested honestly against the simple guesses a
manager would make anyway, and the dashboard lets you check every forecast it made. The headline:

**The forecast earns its place for cats 2 and 4 weeks ahead and for the all-animal total 2 weeks
ahead. For dogs, and for anything 8 weeks ahead, a simple guess did as well or better, and this page
says so.**

| | 2 weeks ahead | 4 weeks ahead | 8 weeks ahead |
|---|---|---|---|
| Dogs | No: use "same as today" | No: use "same as today" | No: use "same as today" |
| Cats | Yes, usually off by 26 | Yes, usually off by 40 | No: use "same as this time last year" |
| All animals | Yes, usually off by 43 | Not proven: "today plus last year's change" was closer from 2022 on | No: use "same as this time last year" |

"Usually off by" is the average miss in animals, scored on 113 dates from 2021 to May 2025
that the method never saw while it was being chosen.

![The dashboard's overview page](docs/screenshots/overview.png)

**Explore it:** the dashboard in [`dashboard/`](dashboard/) is a static site that opens in a browser
with nothing to install for the visitor. To run it yourself, see [Reproduce it](#reproduce-it).
**Read more:** [start here](docs/start-here.md) for a plain-language walk through,
[the model card](docs/model-card.md) for intended use and limits,
[the forecast test](docs/forecast.md) and [the record checks](docs/findings.md) for every table.

## Executive summary

- **The data is large and adds up.** 173,812 intakes and 173,775 outcomes from 2013-10-01
  to 2025-05-05. 99.4% of intakes pair with an outcome, and every raw row is accounted for.
- **The test was fair.** The method was fixed using records up to 2019-12-31 only. Every
  forecast from 2020 on was then remade using only the records on file that day.
- **Where it helps:** cats, 2 weeks ahead, off by 26.3 animals on average against
  32.8 for the best simple guess. All animals, 2 weeks ahead: 43.5 against 52.3.
- **Where it does not:** for dogs, "same as today" was closer at every horizon. Eight weeks ahead,
  "same as this time last year" was as good or better. All animals at 4 weeks is not proven.
- **What it is for:** planning staff, foster recruitment and supplies a few weeks out. Not for
  decisions about any individual animal.

## The business problem

A shelter director plans kennel staff, foster drives, transfers and supply orders weeks in advance.
The question behind each of those is the same: how many animals will we be caring for then? Most
shelters answer it by feel, or by assuming next month will look like this month or like the same
month last year. This project asks whether the shelter's own records can do better than those guesses,
and by how much.

## Objectives

1. Turn the raw intake and outcome files into one honest count of animals in care each day.
2. Estimate how long animals stay, without guessing how unfinished stays will end.
3. Forecast animals in care 2, 4 and 8 weeks ahead, for dogs, cats and all animals.
4. Test the forecast on years it never saw, against three simple guesses, and report where it loses.
5. Let a stakeholder explore the history, the forecasts and what-if scenarios without installing anything.

## Data and provenance

Austin Animal Center's intake (wter-evkm) and outcome (9t4d-g238) files from the
City of Austin open data portal, marked public domain. One row per animal arriving and one per animal
leaving, 2013-10-01 to 2025-05-05, downloaded 2026-12-10. Row counts and SHA-256 checksums are
in [`results/results.json`](results/results.json).

The records stop on 2025-05-05 because the city changed software. The newer files do not join to
the older ones (new animal IDs, new meanings for the columns, no license listed), so they are used only
as a consistency check, never forecast from. **This is a frozen study, not a live forecast.** The
dashboard shows what the forecast said on each past day and what happened next.

The forecast reads only the animal ID, species, dates, intake and outcome types, and age at arrival.
Names and breeds are never read. The dashboard shows counts only.

## Method

1. **Match each intake to its outcome.** Each animal's records are put in time order and each arrival
   is paired with the next departure. Eight judgment calls handle the records that do not add up,
   each with a default and an alternative ([findings](docs/findings.md)).
2. **Count animals in care each day:** everyone who has arrived minus everyone who has left. The first
   365 days are left out because the files begin as if the shelter were empty.
3. **Estimate how fast animals leave at each length of stay** over the past year. An animal still in
   care counts as "got this far, has not left yet", so unfinished stays are used without guessing their end.
4. **Expect arrivals** at the average of the past 8 weeks, moved up or down by how arrivals changed at
   this time of year over the past 3 years.
5. **Walk forward one day at a time** and give an 80% range from the past 3 years of misses.
   Dogs, cats, other species and animals under two months old are each forecast on their own.

## Assumptions and limitations

- **Not a kennel count.** The files have no record of an animal going to foster, so animals in foster
  homes appear to be included. Kennel use will be lower, and these files cannot say by how much.
- **The coming weeks look like the recent past.** Shocks break it: in 2020 the forecast lost to "same
  as today" everywhere and its 80% range held only 50% of the time.
- **Records as corrected today.** The files show records as they stand now, not as they were entered.
  Day-to-day use would have slightly worse information than the test had.
- **One shelter, one era.** Austin is a large municipal shelter. Another shelter needs its own test.
- **Scenarios are hypothetical.** They rescale the fitted model's own arrival and leaving rates. They
  are not forecasts and were not tested.

## Evaluation

Average miss in animals over 113 dates, two weeks apart, from 2021 to May 2025. The smallest
in each row is bold. 2020 is scored separately because no method could be expected to foresee it.

| | Ahead | Forecast | Same as today | Same as this time last year | Today plus last year's change | Truth in the 80% range |
|---|---|---:|---:|---:|---:|---:|
| Dogs | 2 weeks | 25.9 | **21.5** | 60.4 | 31.8 | 89% |
| Dogs | 4 weeks | 36.8 | **27.3** | 60.5 | 42.2 | 86% |
| Dogs | 8 weeks | 50.1 | **38.9** | 60.4 | 56.3 | 87% |
| Cats | 2 weeks | **26.3** | 42.7 | 60.4 | 32.8 | 85% |
| Cats | 4 weeks | **39.9** | 78.0 | 60.4 | 47.2 | 89% |
| Cats | 8 weeks | 61.8 | 140.5 | **60.4** | 72.5 | 91% |
| All animals | 2 weeks | **43.5** | 52.5 | 97.8 | 52.3 | 85% |
| All animals | 4 weeks | **67.7** | 92.3 | 97.8 | 74.3 | 90% |
| All animals | 8 weeks | 98.4 | 161.9 | **97.8** | 110.5 | 96% |

The 80% range should hold the truth 8 times in 10. It held 89% of the time, a little too wide,
probably because the large misses of 2020 stayed in its 3-year memory.

## Findings

| | Ahead | Forecast | Best simple guess | Which guess | Verdict | Years the forecast was closest |
|---|---|---:|---:|---|---|---|
| Dogs | 2 weeks | 25.9 | 21.5 | Same as today | No | 3 of 5 |
| Dogs | 4 weeks | 36.8 | 27.3 | Same as today | No | 1 of 5 |
| Dogs | 8 weeks | 50.1 | 38.9 | Same as today | No | 0 of 5 |
| Cats | 2 weeks | 26.3 | 32.8 | Today plus last year's change | Yes | 4 of 5 |
| Cats | 4 weeks | 39.9 | 47.2 | Today plus last year's change | Yes | 2 of 5 |
| Cats | 8 weeks | 61.8 | 60.4 | Same as this time last year | No | 2 of 5 |
| All animals | 2 weeks | 43.5 | 52.3 | Today plus last year's change | Yes | 3 of 5 |
| All animals | 4 weeks | 67.7 | 74.3 | Today plus last year's change | Not proven | 2 of 5 |
| All animals | 8 weeks | 98.4 | 97.8 | Same as this time last year | No | 2 of 5 |

"Best simple guess" is the closest of "same as today", "same as this time last year" and "today plus
last year's change". The last column was added after the scores were seen, as a second reading. It
counts the years from 2021 in which the forecast had the smallest average miss of all four methods.

- Cats move with the seasons and the forecast follows the season, so it beats "same as today" by a
  wide margin (cats, 4 weeks: 39.9 against 78.0).
- Dog numbers move less with the seasons, so today's count is already a good guess
  (dogs, 2 weeks: 21.5 for "same as today" against 25.9 for the forecast).
- Eight weeks out, "same as this time last year" does as well. The forecast's own seasonal adjustment
  is no better than copying last year.
- The worst miss for all animals at 4 weeks was 272 animals, on an average of 885 in care.

## What this means for shelter operations

- **Two-week planning for cats and the total is where the forecast adds value.** Compared with the
  best simple guess it cuts the average miss by 20% for cats and 17% for the total,
  which matters for kitten-season foster drives and staffing.
- **For dogs, keep using today's count.** A model is not needed to plan dog capacity a few weeks out.
- **Do not plan 8 weeks out from this forecast.** Use last year's count for the same weeks.
- **Treat the 80% range as a planning band.** When the upper end of the range is close to what the
  building and the foster network can hold, that is the time to line up fosters and transfers.

## Recommendations

1. Use the forecast for cats 2 to 4 weeks ahead and the all-animal total 2 weeks ahead, with its range.
2. Keep "same as today" for dogs, and "same as this time last year" for anything 8 weeks out.
3. Pair the forecast with a kennel count from the shelter's own system before using it for space.
   These files cannot separate kennels from foster homes.
4. When the shelter's records restart in a form that joins, score the same method on the new years
   before relying on it. Changing the method after seeing 2020 to 2025 would void this test.
5. Respond to a high forecast with capacity (fosters, transfers, adoption events), never by choosing
   which animals leave. The forecast gives no basis for decisions about individual animals.

## Reproduce it

You need [uv](https://docs.astral.sh/uv/), `curl` and, for the dashboard, Node.js 18 or newer.
The frozen results are committed, so the dashboard and the docs rebuild without any download:

```sh
uv run pytest                        # the tests, a few seconds, no download
uv run python -m shelter_flow.publish   # rewrite README, start-here and model card from results/

cd dashboard
npm install
npm run sources                      # load the committed tables
npm run dev                          # open the dashboard at http://localhost:3000
npm run build                        # or build the static site into dashboard/build
```

To redo everything from the raw files, run these from the repository root, in order. The download is
about 55 MB and the replay takes about 20 minutes:

```sh
uv run python -m shelter_flow.download         # save the raw files, with checksums
uv run python -m shelter_flow.match            # pair intakes with outcomes
uv run python -m shelter_flow.report           # write docs/findings.md
uv run python -m shelter_flow.choose           # compare methods on 2015 to 2019, about 3 minutes
uv run python -m shelter_flow.replay           # score the chosen one on 2020 to 2025, about 15 minutes
uv run python -m shelter_flow.forecast_report  # write docs/forecast.md and its charts
uv run python -m shelter_flow.export           # write results/ and the dashboard's tables
uv run python -m shelter_flow.publish          # write this README, start-here and the model card
```

The method was fixed before 2020 to 2025 was scored. Changing it to improve that score would make the
score meaningless.

**Deploying the dashboard.** It is a static site. On Vercel, set the project's root directory to
`dashboard`; [`dashboard/vercel.json`](dashboard/vercel.json) holds the build command and output folder.

## Tests

`uv run pytest` runs the tests of the analytical logic, all on small made-up records, so no download is
needed. They cover the matching rules, the leaving rates, the walk forward, the 80% range, a proof that
changing future records cannot change a forecast, the verdict rules, and checks that the committed
results, docs and dashboard tables agree with each other to the digit. `node --test` in `dashboard/`
checks that the scenario SQL the dashboard runs in the browser reproduces the Python forecast exactly.
Both run on every push in [GitHub Actions](.github/workflows/tests.yml).

## Screenshots

| | |
|---|---|
| ![History](docs/screenshots/history.png) | ![Stand on any day](docs/screenshots/replay.png) |
| ![Forecast accuracy](docs/screenshots/accuracy.png) | ![Hypothetical scenarios](docs/screenshots/scenarios.png) |

## What is where

| Path | What it is |
|---|---|
| `shelter_flow/download.py` | Saves the raw files, with row counts and checksums in `data/raw/manifest.json` |
| `shelter_flow/load.py` | Turns the raw files into one list of arrivals and departures. Another shelter's export would be mapped here |
| `shelter_flow/match.py` | Pairs them into visits. All the judgment calls are here |
| `shelter_flow/report.py` | Counts animals in care each day and writes the findings |
| `shelter_flow/forecast.py` | The forecast: who is here, how fast they leave, who will arrive |
| `shelter_flow/choose.py` | The simple guesses, and every method that was tried |
| `shelter_flow/replay.py` | The test on the held-back years |
| `shelter_flow/forecast_report.py` | Writes docs/forecast.md and its charts |
| `shelter_flow/export.py` | Writes `results/` and the dashboard's tables |
| `shelter_flow/publish.py` | Writes this README, docs/start-here.md and docs/model-card.md from `results/results.json` |
| `shelter_flow/*_template.md` | The wording of every generated page. Edit these, not the pages |
| `results/` | The frozen results: every forecast made, every method's scores, and `results.json` |
| `dashboard/` | The Evidence dashboard. `dashboard/sources/austin/` holds its tables, counts only |
| `data/` | Raw downloads and working files. Not committed |

## License

The code is under the [MIT License](LICENSE). The Austin Animal Center data is public domain, published
by the City of Austin.
