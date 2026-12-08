# Can the forecast be trusted?

**Not for dogs, and not 8 weeks ahead.** For dogs, simply saying "same as today" was closer at 2, 4 and 8 weeks. At 8 weeks, the forecast for cats and for all animals did no better than "same as this time last year".

**Yes, with care, for cats 2 and 4 weeks ahead and for all animals 2 weeks ahead.** There it had a smaller average miss than every simple guess from 2021 to May 2025. It was not closer every time, or in every year.

**For all animals 4 weeks ahead, not proven.** It won overall, but only because of 2021, when the guesses based on last year were copying 2020. From 2022 on, "today plus last year's change" was slightly closer.

**In 2020, when COVID hit,** it lost to "same as today" for every group and horizon.

| | 2 weeks ahead | 4 weeks ahead | 8 weeks ahead |
|---|---|---|---|
| Dogs | No: use today's count | No: use today's count | No: use today's count |
| Cats | Yes, usually off by {cats_14} | Yes, usually off by {cats_28} | No better than last year's count |
| All animals | Yes, usually off by {all_14} | Not proven, usually off by {all_28} | No better than last year's count |

"Usually off by" is the average miss, in animals.

**This is not a kennel count.** It counts animals in care, and that appears to include animals in foster homes. Kennel use will be lower, and these files cannot say by how much. "All animals" includes wildlife and other species.

This is a test on Austin Animal Center's records. It does not show the forecast would work at another shelter. A smaller shelter would need its own test.

This page is written by `uv run python -m shelter_flow.forecast_report`, so edit the template, not this file.

## How wrong is it?

These are {dates} dates, two weeks apart, from 2021 to May 2025. The method was fixed before any of them were scored, and was not changed afterwards. Numbers are the average miss in animals, and the smallest in each row is bold. On average there were {dogs_average} dogs, {cats_average} cats and {all_average} animals of all kinds in care.

| | Ahead | Forecast | Same as today | Same as this time last year | Today plus last year's change | Truth was in the 80% range |
|---|---|---:|---:|---:|---:|---:|
{table}

![Average miss by weeks ahead](forecast_errors.png)

- **Typical miss, all animals:** {all_14_percent} of the count at 2 weeks, {all_28_percent} at 4 and {all_56_percent} at 8.
- **Worst miss, all animals:** {all_14_worst} at 2 weeks, {all_28_worst} at 4 and {all_56_worst} at 8.
- **It does not win every time.** For all animals at 4 weeks, it was closer than "same as today" on {all_28_closer} of dates. For cats it was {cats_28_closer}, and for dogs {dogs_28_closer}.
- **The 80% range was a little too wide.** It should hold the truth 8 times in 10, and held it {in_range} of the time. The range is based on the past 3 years of misses, so the bad misses of 2020 probably kept it wide for years.

### Leaving out 2021

In 2021, any guess based on last year was copying 2020, so it was easy to beat. This check was added after seeing the scores. It changes no forecast, only how far to trust them.

| 2022 to May 2025 | Ahead | Forecast | Same as today | Same as this time last year | Today plus last year's change | Truth was in the 80% range |
|---|---|---:|---:|---:|---:|---:|
{table_2022}

"Today plus last year's change" means today's count, plus however much the count rose or fell over the same weeks last year. It is a tougher test than the other two.

## Where it fails

**2020.** The forecast assumes the coming weeks will look something like the past. When intake collapsed in spring 2020, it kept expecting normal arrivals and ran high. From summer on it ran low. The 80% range held only {in_range_2020} of the time.

| 2020 only | Ahead | Forecast | Same as today | Same as this time last year | Today plus last year's change | Truth was in the 80% range |
|---|---|---:|---:|---:|---:|---:|
{table_2020}

![Forecast made 4 weeks earlier against what happened](forecast_replay.png)

**Dogs when the shelter is filling up.** The forecast uses the past year to judge how fast dogs leave. In 2022 and 2023 the 8-week dog forecast ran low by an average of {dogs_lean_2022} and {dogs_lean_2023} dogs. Dog numbers move less with the seasons than cat numbers, so today's count is already a good guess.

**Cats in late summer.** For July to September, the 8-week cat forecast ran high by an average of {cats_summer_lean} cats.

**Anything it has no record of.** It does not know about adoption events, outbreaks, staffing, or a change in intake rules until they show up in the numbers.

### Year by year

2025 stops in May.

**All animals**

| Year | Ahead | Forecast | Same as today | Same as this time last year | Today plus last year's change | Truth was in the 80% range |
|---|---|---:|---:|---:|---:|---:|
{all_years}

**Cats**

| Year | Ahead | Forecast | Same as today | Same as this time last year | Today plus last year's change | Truth was in the 80% range |
|---|---|---:|---:|---:|---:|---:|
{cats_years}

**Dogs**

| Year | Ahead | Forecast | Same as today | Same as this time last year | Today plus last year's change | Truth was in the 80% range |
|---|---|---:|---:|---:|---:|---:|
{dogs_years}

## How it works

1. **Who is here now, and for how long.** An animal on day 3 is more likely to leave tomorrow than one on day 90.
2. **How fast animals leave.** For each length of stay, take the past year and ask: of the animals that got this far, what share left that day? An animal still in care counts as "got this far, has not left". It is not dropped or treated as a short stay. Animals here 180 days or more share one rate.
3. **How many will arrive.** Take the daily average of the past 8 weeks. Move it up or down by how arrivals changed at this point in the past 3 years.
4. **Walk forward one day at a time.** Everyone gets a day older, some leave, new ones arrive.
5. **The 80% range.** Make the same forecast every 4 weeks over the past 3 years and see how far off it was. The range is the distance that 8 in 10 of those stayed within.

Each species is done separately, and so are animals under two months old at arrival, because they leave on a different timetable.

## How the method was chosen

Only records up to the end of 2019 were used. Each version made a forecast every two weeks from late 2015. The score is the average miss as a percent of the "same as today" miss, so lower is better. A step was kept if it took at least 2 points off.

| Version | Score |
|---|---:|
{tried}

**What did not help enough to keep:** intake type, a leaving rate that follows the season, and a shorter or longer memory for the leaving rate.

On those earlier years the chosen method already only tied with "same as today" for dogs. These results flatter the forecast, because it was picked on them:

| 2015 to 2019 | Ahead | Forecast | Same as today | Same as this time last year | Today plus last year's change | Truth was in the 80% range |
|---|---|---:|---:|---:|---:|---:|
{table_choosing}

## Did it peek at the future?

No. For each date in the 2020 to 2025 test, every raw record after that day is thrown away and the matching is done again from scratch. A test in `tests/test_forecast.py` changes the later records and checks that the forecast comes out identical.

- **The matching step could have leaked a little.** A later record can change how an earlier one is paired. Matching once with all the records would have moved a forecast by {leak_average} animals on average and {leak_most} at most. That is small, but the test avoids it anyway.
- **Choosing the method used one matching,** done with records up to the end of 2019.
- **One thing cannot be checked.** The files show records as they stand now, not as they stood then. If staff entered an outcome late or corrected an age, the test sees the corrected version. In daily use the forecast would have slightly worse information.
- **The first 365 days are skipped,** because the count is too low there. The first replayed date is a year after that, so that "this time last year" is fair too.
