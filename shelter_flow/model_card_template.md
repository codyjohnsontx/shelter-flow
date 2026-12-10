# Model card: Austin animals-in-care forecast

Written by `uv run python -m shelter_flow.publish` from [`results/results.json`](../results/results.json).
Edit `shelter_flow/model_card_template.md`, not this file.

## Name and version

shelter-flow animals-in-care forecast, the method in `shelter_flow/forecast.py`, fixed on records up to
{choosing_cutoff}. Results are from the {downloaded} download of Austin Animal Center's records, which
end on {last_record}.

## Intended use

- **For:** shelter operations staff planning a few weeks ahead. It gives the expected number of animals
  in care 2 and 4 weeks out, for cats and for all animals, with an 80% range. Use it to plan staffing,
  foster recruitment, transfers and supply orders.
- **Not for:** any decision about an individual animal. Not for arguing about euthanasia or space for a
  particular animal. Not for comparing shelters, or for the public to judge a shelter's performance.
  Not for dogs, or for anything 8 weeks ahead, where simple guesses did as well or better.

## Data

- Austin Animal Center intakes (dataset `{intakes_dataset}`, {intakes} rows) and outcomes (dataset
  `{outcomes_dataset}`, {outcomes} rows) from the City of Austin open data portal, public domain,
  {first_record} to {last_record}.
- SHA-256 of the files used: intakes `{intakes_sha}`, outcomes `{outcomes_sha}`.
- The city's newer datasets (from May 2025) are downloaded for a consistency check only and are never
  forecast from. No license is listed for them.
- Fields used: animal ID, species, dates, intake and outcome type, and age at arrival. Names and breeds
  are never read.

## Method, fixed before scoring

The five steps are in [start here](start-here.md#4-how-the-forecast-works-in-five-steps). The rule for
keeping a step (it must take at least 2 points off the score) and the cutoff date ({choosing_cutoff})
were set before 2020 to 2025 was touched. {tried_count} versions were tried on {choosing_dates} dates
from 2015 to 2019. The score is the average miss as a percent of the "same as today" miss, lower is better:

{tried_table}

The chosen method scored {chosen_score}. Two variants scored a little lower but did not clear the
2-point rule, so they were not kept.

## Evaluation

- {test_dates} forecast dates two weeks apart, 2021 to May 2025, plus 2020 reported on its own.
- Three simple guesses as baselines: "same as today", "same as this time last year" and "today plus
  last year's change".
- Measures: average miss in animals, share of forecasts closer than "same as today", how often the
  truth fell in the 80% range, the worst miss, and each year on its own.
- A "leaving out 2021" reading in [the forecast test](forecast.md) was added after seeing the results,
  and is labelled that way there.

## Results

{headline_table}

{score_table}

The 80% range held the truth {coverage} of the time from 2021, and {coverage_2020} in 2020.

## Limits

- **Not a kennel count.** Animals in foster homes appear to be included; the files cannot say how many.
- **All species in the total,** including wildlife.
- **The first {start_up_days} days are unusable,** because the files begin as if the shelter were empty.
- **Records as corrected today,** not as entered at the time.
- **One shelter, one city, one era,** frozen at {last_record}.

## Failure modes

- **Shocks.** In 2020 the forecast ran high through the spring, then low. It lost to "same as today"
  everywhere, and the 80% range held {coverage_2020} of the time.
- **Dogs when the shelter fills up.** The 8-week dog forecast ran low by an average of {dogs_low_2022}
  dogs in 2022 and {dogs_low_2023} in 2023.
- **Cats in late summer.** For July to September, the 8-week cat forecast ran high by an average of
  {cats_summer_high} cats.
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
were run again with the fix. No average miss moved by more than {fix_largest_change} animals, and no
verdict changed. The fix did not flatter the forecast: for cats at 2 weeks the average miss went from
{fix_cats_2_before} to {cats_2_miss}. The scores before the fix are kept in
[`results/before-arrival-fix.json`](../results/before-arrival-fix.json).

## Maintenance

- **To re-score when data changes:** rerun the commands in the README in order. The results, the
  dashboard tables and these pages are all rewritten from the data.
- **Do not change the method after looking at 2020 to 2025.** That would void this test. Any change
  needs a new test period it has never seen.
- **If Austin's records become joinable again,** score the frozen method on the new years before
  using it.
