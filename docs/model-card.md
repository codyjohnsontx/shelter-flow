# Model card: Austin animals-in-care forecast

Written by `uv run python -m shelter_flow.publish` from [`results/results.json`](../results/results.json).
Edit `shelter_flow/model_card_template.md`, not this file.

## Name and version

shelter-flow animals-in-care forecast, the method in `shelter_flow/forecast.py`, fixed on records up to
2019-12-31. Results are from the 2026-12-10 download of Austin Animal Center's records, which
end on 2025-05-05.

## Intended use

- **For:** shelter operations staff planning a few weeks ahead. It gives the expected number of animals
  in care 2 and 4 weeks out, for cats and for all animals, with an 80% range. Use it to plan staffing,
  foster recruitment, transfers and supply orders.
- **Not for:** any decision about an individual animal. Not for arguing about euthanasia or space for a
  particular animal. Not for comparing shelters, or for the public to judge a shelter's performance.
  Not for dogs, or for anything 8 weeks ahead, where simple guesses did as well or better.

## Data

- Austin Animal Center intakes (dataset `wter-evkm`, 173,812 rows) and outcomes (dataset
  `9t4d-g238`, 173,775 rows) from the City of Austin open data portal, public domain,
  2013-10-01 to 2025-05-05.
- SHA-256 of the files used: intakes `3473ac90f82fa2c159d49c8803f7e94286afc9388db21b939378c48238a4cabb`, outcomes `54c34ab839ae1b2e5564293040930deb69f9ce098c2c903bc6a5b999f818499d`.
- The city's newer datasets (from May 2025) are downloaded for a consistency check only and are never
  forecast from. No license is listed for them.
- Fields used: animal ID, species, dates, intake and outcome type, and age at arrival. Names and breeds
  are never read.

## Method, fixed before scoring

The five steps are in [start here](start-here.md#4-how-the-forecast-works-in-five-steps). The rule for
keeping a step (it must take at least 2 points off the score) and the cutoff date (2019-12-31)
were set before 2020 to 2025 was touched. 11 versions were tried on 110 dates
from 2015 to 2019. The score is the average miss as a percent of the "same as today" miss, lower is better:

| Version | Score |
|---|---:|
| Same as today | 100.0 |
| Same as this time last year | 151.8 |
| Today plus last year's change | 91.1 |
| Simplest: one leaving rate from the past year, arrivals like the past 4 weeks | 90.2 |
| + arrivals follow the season of the past 3 years | 81.7 |
| + recent arrivals averaged over 8 weeks, not 4 | 79.5 |
| + each species on its own | 77.0 |
| + very young animals on their own (the chosen method) | 73.4 |
| Chosen, but season from last year only | 75.8 |
| Chosen, but leaving rate from the past 13 weeks | 82.1 |
| Chosen, but leaving rate from the past 2 years | 74.5 |
| Chosen, plus leaving rate follows last year's season | 72.7 |
| Chosen, plus half-year leaving rate that follows last year's season | 71.9 |
| Chosen, plus intake type on its own | 73.7 |

The chosen method scored 73.4. Two variants scored a little lower but did not clear the
2-point rule, so they were not kept.

## Evaluation

- 113 forecast dates two weeks apart, 2021 to May 2025, plus 2020 reported on its own.
- Three simple guesses as baselines: "same as today", "same as this time last year" and "today plus
  last year's change".
- Measures: average miss in animals, share of forecasts closer than "same as today", how often the
  truth fell in the 80% range, the worst miss, and each year on its own.
- A "leaving out 2021" reading in [the forecast test](forecast.md) was added after seeing the results,
  and is labelled that way there.

## Results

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

The 80% range held the truth 89% of the time from 2021, and 50% in 2020.

## Limits

- **Not a kennel count.** Animals in foster homes appear to be included; the files cannot say how many.
- **All species in the total,** including wildlife.
- **The first 365 days are unusable,** because the files begin as if the shelter were empty.
- **Records as corrected today,** not as entered at the time.
- **One shelter, one city, one era,** frozen at 2025-05-05.

## Failure modes

- **Shocks.** In 2020 the forecast ran high through the spring, then low. It lost to "same as today"
  everywhere, and the 80% range held 50% of the time.
- **Dogs when the shelter fills up.** The 8-week dog forecast ran low by an average of 34
  dogs in 2022 and 46 in 2023.
- **Cats in late summer.** For July to September, the 8-week cat forecast ran high by an average of
  83 cats.
- **Anything not yet in the numbers:** adoption events, outbreaks, staffing, changes in intake policy.

## Ethics of animal-outcome data

- **Outcomes include euthanasia and death in care.** The forecast treats every outcome only as "no
  longer in care". It never models or predicts the kind of outcome, and it should not be extended to.
- **Counts only.** Individual animal IDs appear in [the findings](findings.md) only as examples of
  record problems. The dashboard shows counts, never a per-animal lookup, and no names.
- **A high forecast is a call for capacity, not for choosing animals.** An occupancy forecast can be
  read as pressure to clear space. The right response to a high forecast is capacity: fosters,
  transfers, adoption events, staff. The forecast gives no basis for choosing which animals leave.
- **Context matters.** Austin is a large municipal shelter with a live-release policy. These results
  say nothing about shelters with other policies or sizes.
- **Scenarios are hypothetical.** The dashboard's what-if page rescales the model's own arrival and
  leaving rates. It is a way to think about pressure, not a prediction of what any policy would do.

## Changes since the first scoring

On 2026-12-10, after the test had first been scored, a bug was found and fixed: the walk forward
stored the count of animals as whole numbers, so the fraction of an animal in the expected arrivals on
the first coming day was dropped. The method did not change. Choosing and the test
were run again with the fix. No average miss moved by more than 0.17 animals, and no
verdict changed. The fix did not flatter the forecast: for cats at 2 weeks the average miss went from
26.2 to 26.3. The scores before the fix are kept in
[`results/before-arrival-fix.json`](../results/before-arrival-fix.json).

## Maintenance

- **To re-score when data changes:** rerun the commands in the README in order. The results, the
  dashboard tables and these pages are all rewritten from the data.
- **Do not change the method after looking at 2020 to 2025.** That would void this test. Any change
  needs a new test period it has never seen.
- **If Austin's records become joinable again,** score the frozen method on the new years before
  using it.
