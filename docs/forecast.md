# Can the forecast be trusted?

**Not for dogs, and not 8 weeks ahead.** For dogs, simply saying "same as today" was closer at 2, 4 and 8 weeks. At 8 weeks, the forecast for cats and for all animals did no better than "same as this time last year".

**Yes, with care, for cats 2 and 4 weeks ahead and for all animals 2 weeks ahead.** There it had a smaller average miss than every simple guess from 2021 to May 2025. It was not closer every time, or in every year.

**For all animals 4 weeks ahead, not proven.** It won overall, but only because of 2021, when the guesses based on last year were copying 2020. From 2022 on, "today plus last year's change" was slightly closer.

**In 2020, when COVID hit,** it lost to "same as today" for every group and horizon.

| | 2 weeks ahead | 4 weeks ahead | 8 weeks ahead |
|---|---|---|---|
| Dogs | No: use today's count | No: use today's count | No: use today's count |
| Cats | Yes, usually off by 26 | Yes, usually off by 40 | No better than last year's count |
| All animals | Yes, usually off by 43 | Not proven, usually off by 68 | No better than last year's count |

"Usually off by" is the average miss, in animals.

**This is not a kennel count.** It counts animals in care, and that appears to include animals in foster homes. Kennel use will be lower, and these files cannot say by how much. "All animals" includes wildlife and other species.

This is a test on Austin Animal Center's records. It does not show the forecast would work at another shelter. A smaller shelter would need its own test.

This page is written by `uv run python -m shelter_flow.forecast_report`, so edit the template, not this file.

## How wrong is it?

These are 113 dates, two weeks apart, from 2021 to May 2025. The method was fixed before any of them were scored, and was not changed afterwards. Numbers are the average miss in animals, and the smallest in each row is bold. On average there were 504 dogs, 364 cats and 885 animals of all kinds in care.

| | Ahead | Forecast | Same as today | Same as this time last year | Today plus last year's change | Truth was in the 80% range |
|---|---|---:|---:|---:|---:|---:|
| Dogs | 2 weeks | 25.9 | **21.5** | 60.4 | 31.8 | 89% |
| Dogs | 4 weeks | 36.8 | **27.3** | 60.5 | 42.2 | 86% |
| Dogs | 8 weeks | 50.1 | **38.9** | 60.4 | 56.3 | 87% |
| Cats | 2 weeks | **26.2** | 42.7 | 60.4 | 32.8 | 85% |
| Cats | 4 weeks | **39.8** | 78.0 | 60.4 | 47.2 | 89% |
| Cats | 8 weeks | 61.8 | 140.5 | **60.4** | 72.5 | 91% |
| All animals | 2 weeks | **43.4** | 52.5 | 97.8 | 52.3 | 87% |
| All animals | 4 weeks | **67.7** | 92.3 | 97.8 | 74.3 | 89% |
| All animals | 8 weeks | 98.3 | 161.9 | **97.8** | 110.5 | 96% |

![Average miss by weeks ahead](forecast_errors.png)

- **Typical miss, all animals:** 5% of the count at 2 weeks, 8% at 4 and 11% at 8.
- **Worst miss, all animals:** 201 at 2 weeks, 272 at 4 and 323 at 8.
- **It does not win every time.** For all animals at 4 weeks, it was closer than "same as today" on 58% of dates. For cats it was 74%, and for dogs 39%.
- **The 80% range was a little too wide.** It should hold the truth 8 times in 10, and held it 89% of the time. The range is based on the past 3 years of misses, so the bad misses of 2020 probably kept it wide for years.

### Leaving out 2021

In 2021, any guess based on last year was copying 2020, so it was easy to beat. This check was added after seeing the scores. It changes no forecast, only how far to trust them.

| 2022 to May 2025 | Ahead | Forecast | Same as today | Same as this time last year | Today plus last year's change | Truth was in the 80% range |
|---|---|---:|---:|---:|---:|---:|
| Dogs | 2 weeks | 27.7 | **21.5** | 61.8 | 31.4 | 90% |
| Dogs | 4 weeks | 40.9 | **29.2** | 61.8 | 42.7 | 84% |
| Dogs | 8 weeks | 56.4 | **43.4** | 61.8 | 59.1 | 83% |
| Cats | 2 weeks | **26.1** | 44.9 | 51.2 | 31.2 | 84% |
| Cats | 4 weeks | **39.6** | 83.4 | 51.2 | 42.6 | 87% |
| Cats | 8 weeks | 62.0 | 146.9 | **51.2** | 61.1 | 89% |
| All animals | 2 weeks | **44.5** | 54.6 | 86.8 | 50.8 | 86% |
| All animals | 4 weeks | 70.6 | 99.4 | 86.7 | **68.9** | 86% |
| All animals | 8 weeks | 105.0 | 170.7 | **86.7** | 101.0 | 95% |

"Today plus last year's change" means today's count, plus however much the count rose or fell over the same weeks last year. It is a tougher test than the other two.

## Where it fails

**2020.** The forecast assumes the coming weeks will look something like the past. When intake collapsed in spring 2020, it kept expecting normal arrivals and ran high. From summer on it ran low. The 80% range held only 50% of the time.

| 2020 only | Ahead | Forecast | Same as today | Same as this time last year | Today plus last year's change | Truth was in the 80% range |
|---|---|---:|---:|---:|---:|---:|
| Dogs | 2 weeks | 30.1 | **23.8** | 159.9 | 37.2 | 63% |
| Dogs | 4 weeks | 44.9 | **31.6** | 159.9 | 52.2 | 63% |
| Dogs | 8 weeks | 75.3 | **47.4** | 159.9 | 77.5 | 48% |
| Cats | 2 weeks | 45.0 | **36.9** | 213.6 | 60.2 | 59% |
| Cats | 4 weeks | 78.5 | **66.7** | 213.6 | 105.3 | 48% |
| Cats | 8 weeks | 135.9 | **126.0** | 213.7 | 171.9 | 22% |
| All animals | 2 weeks | 72.0 | **48.7** | 358.6 | 84.3 | 63% |
| All animals | 4 weeks | 121.5 | **80.2** | 358.6 | 137.8 | 56% |
| All animals | 8 weeks | 208.5 | **152.4** | 358.7 | 218.7 | 26% |

![Forecast made 4 weeks earlier against what happened](forecast_replay.png)

**Dogs when the shelter is filling up.** The forecast uses the past year to judge how fast dogs leave. In 2022 and 2023 the 8-week dog forecast ran low by an average of 34 and 46 dogs. Dog numbers move less with the seasons than cat numbers, so today's count is already a good guess.

**Cats in late summer.** For July to September, the 8-week cat forecast ran high by an average of 83 cats.

**Anything it has no record of.** It does not know about adoption events, outbreaks, staffing, or a change in intake rules until they show up in the numbers.

### Year by year

2025 stops in May.

**All animals**

| Year | Ahead | Forecast | Same as today | Same as this time last year | Today plus last year's change | Truth was in the 80% range |
|---|---|---:|---:|---:|---:|---:|
| 2020 | 2 weeks | 72.0 | **48.7** | 358.6 | 84.3 | 63% |
| 2021 | 2 weeks | **39.9** | 45.6 | 134.7 | 57.1 | 88% |
| 2022 | 2 weeks | 62.0 | **55.5** | 88.5 | 58.5 | 73% |
| 2023 | 2 weeks | **41.1** | 50.7 | 146.7 | 58.4 | 92% |
| 2024 | 2 weeks | 36.8 | 62.3 | 43.1 | **36.7** | 92% |
| 2025 | 2 weeks | **25.8** | 41.1 | 34.8 | 47.8 | 89% |
| 2020 | 4 weeks | 121.5 | **80.2** | 358.6 | 137.8 | 56% |
| 2021 | 4 weeks | **57.9** | 68.5 | 134.8 | 92.6 | 100% |
| 2022 | 4 weeks | 94.2 | 95.3 | 88.4 | **71.9** | 73% |
| 2023 | 4 weeks | **71.0** | 99.0 | 146.7 | 88.6 | 88% |
| 2024 | 4 weeks | 57.8 | 112.8 | **43.1** | 53.3 | 92% |
| 2025 | 4 weeks | 38.3 | 74.2 | **34.8** | 48.2 | 100% |
| 2020 | 8 weeks | 208.5 | **152.4** | 358.7 | 218.7 | 26% |
| 2021 | 8 weeks | **76.0** | 132.4 | 135.0 | 142.5 | 100% |
| 2022 | 8 weeks | 113.0 | 164.8 | **88.5** | 93.8 | 92% |
| 2023 | 8 weeks | **138.2** | 157.1 | 146.6 | 146.4 | 92% |
| 2024 | 8 weeks | 86.0 | 203.5 | **43.0** | 79.2 | 100% |
| 2025 | 8 weeks | 41.1 | 131.7 | **34.8** | 53.3 | 100% |

**Cats**

| Year | Ahead | Forecast | Same as today | Same as this time last year | Today plus last year's change | Truth was in the 80% range |
|---|---|---:|---:|---:|---:|---:|
| 2020 | 2 weeks | 45.0 | **36.9** | 213.6 | 60.2 | 59% |
| 2021 | 2 weeks | **26.5** | 35.2 | 91.3 | 38.3 | 88% |
| 2022 | 2 weeks | 27.7 | 39.9 | 49.7 | **27.4** | 77% |
| 2023 | 2 weeks | **24.4** | 48.3 | 78.9 | 36.5 | 96% |
| 2024 | 2 weeks | **27.5** | 49.5 | 34.7 | 29.7 | 85% |
| 2025 | 2 weeks | **22.3** | 36.3 | 22.7 | 31.1 | 67% |
| 2020 | 4 weeks | 78.5 | **66.7** | 213.6 | 105.3 | 48% |
| 2021 | 4 weeks | **40.4** | 59.7 | 91.3 | 62.4 | 96% |
| 2022 | 4 weeks | 43.4 | 75.2 | 49.7 | **36.2** | 77% |
| 2023 | 4 weeks | **33.6** | 89.1 | 78.9 | 58.8 | 92% |
| 2024 | 4 weeks | 43.9 | 91.7 | **34.7** | 36.6 | 88% |
| 2025 | 4 weeks | 33.1 | 66.8 | **22.7** | 31.7 | 100% |
| 2020 | 8 weeks | 135.9 | **126.0** | 213.7 | 171.9 | 22% |
| 2021 | 8 weeks | **61.1** | 118.8 | 91.3 | 110.7 | 100% |
| 2022 | 8 weeks | 66.9 | 141.1 | **49.7** | 53.8 | 85% |
| 2023 | 8 weeks | **61.7** | 139.1 | 78.9 | 85.5 | 88% |
| 2024 | 8 weeks | 64.0 | 167.4 | **34.7** | 50.1 | 88% |
| 2025 | 8 weeks | 43.0 | 127.3 | **22.7** | 43.3 | 100% |

**Dogs**

| Year | Ahead | Forecast | Same as today | Same as this time last year | Today plus last year's change | Truth was in the 80% range |
|---|---|---:|---:|---:|---:|---:|
| 2020 | 2 weeks | 30.1 | **23.8** | 159.9 | 37.2 | 63% |
| 2021 | 2 weeks | **20.0** | 21.8 | 55.8 | 33.2 | 88% |
| 2022 | 2 weeks | 36.1 | **25.8** | 94.0 | 38.0 | 81% |
| 2023 | 2 weeks | 27.9 | **15.4** | 73.1 | 33.4 | 88% |
| 2024 | 2 weeks | **21.8** | 23.2 | 30.8 | 24.5 | 96% |
| 2025 | 2 weeks | **20.1** | 21.3 | 26.2 | 27.0 | 100% |
| 2020 | 4 weeks | 44.9 | **31.6** | 159.9 | 52.2 | 63% |
| 2021 | 4 weeks | 23.1 | **21.0** | 55.8 | 40.4 | 92% |
| 2022 | 4 weeks | 57.0 | **42.5** | 93.9 | 49.9 | 69% |
| 2023 | 4 weeks | 49.1 | **22.4** | 73.1 | 52.8 | 81% |
| 2024 | 4 weeks | **25.0** | 27.4 | 30.8 | 29.0 | 96% |
| 2025 | 4 weeks | 16.4 | **15.4** | 26.2 | 32.8 | 100% |
| 2020 | 8 weeks | 75.3 | **47.4** | 159.9 | 77.5 | 48% |
| 2021 | 8 weeks | 29.2 | **23.9** | 55.8 | 46.8 | 100% |
| 2022 | 8 weeks | 67.1 | 66.9 | 93.8 | **61.8** | 65% |
| 2023 | 8 weeks | 83.0 | **27.9** | 73.0 | 79.3 | 77% |
| 2024 | 8 weeks | 31.0 | 43.0 | **30.8** | 42.7 | 100% |
| 2025 | 8 weeks | 21.8 | **21.3** | 26.2 | 40.8 | 100% |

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
| Chosen, plus intake type on its own | 73.6 |

**What did not help enough to keep:** intake type, a leaving rate that follows the season, and a shorter or longer memory for the leaving rate.

On those earlier years the chosen method already only tied with "same as today" for dogs. These results flatter the forecast, because it was picked on them:

| 2015 to 2019 | Ahead | Forecast | Same as today | Same as this time last year | Today plus last year's change | Truth was in the 80% range |
|---|---|---:|---:|---:|---:|---:|
| Dogs | 2 weeks | 31.0 | **29.8** | 85.9 | 42.5 | 77% |
| Dogs | 4 weeks | 40.0 | **39.4** | 86.1 | 54.7 | 78% |
| Dogs | 8 weeks | **52.1** | 53.5 | 87.2 | 76.6 | 81% |
| Cats | 2 weeks | **39.7** | 56.9 | 90.4 | 40.2 | 84% |
| Cats | 4 weeks | 54.8 | 98.3 | 89.1 | **53.1** | 80% |
| Cats | 8 weeks | **66.4** | 164.2 | 85.4 | 71.1 | 87% |
| All animals | 2 weeks | **59.0** | 74.5 | 149.4 | 67.7 | 81% |
| All animals | 4 weeks | **81.8** | 127.0 | 149.1 | 92.6 | 83% |
| All animals | 8 weeks | **92.3** | 192.4 | 146.6 | 121.6 | 86% |

## Did it peek at the future?

No. For each date in the 2020 to 2025 test, every raw record after that day is thrown away and the matching is done again from scratch. A test in `tests/test_forecast.py` changes the later records and checks that the forecast comes out identical.

- **The matching step could have leaked a little.** A later record can change how an earlier one is paired. Matching once with all the records would have moved a forecast by 1.3 animals on average and 4.3 at most. That is small, but the test avoids it anyway.
- **Choosing the method used one matching,** done with records up to the end of 2019.
- **One thing cannot be checked.** The files show records as they stand now, not as they stood then. If staff entered an outcome late or corrected an age, the test sees the corrected version. In daily use the forecast would have slightly worse information.
- **The first 365 days are skipped,** because the count is too low there. The first replayed date is a year after that, so that "this time last year" is fair too.
