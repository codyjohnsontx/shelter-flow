# Start here

A plain-language walk through the Austin shelter forecast: what it tries to do, how it was tested,
and how far to trust it. Every number on this page is written by
`uv run python -m shelter_flow.publish` from [`results/results.json`](../results/results.json), so edit
`shelter_flow/start_here_template.md`, not this file.

## 1. The question

A shelter director wants to know how many animals will be in care in two, four and eight weeks, to plan
staff, kennels and foster drives. Can that be forecast from the shelter's own intake and outcome
records, and better than the obvious guesses: "same as today", "same as this time last year", or
"today plus however much it changed over the same weeks last year"?

## 2. The data

Austin Animal Center's public intake and outcome files, {first_record} to {last_record}, downloaded
{downloaded}: {intakes} rows of animals arriving and {outcomes} of animals leaving. The count is
animals in care including fosters, not kennels, and it includes every species.

Austin was chosen because its records are public domain, large, and more than eleven years long. They
stop on {last_record} because the city changed software that day. The newer files give animals new
ID numbers and change what the columns mean, so the two systems cannot be joined reliably. That makes
this a frozen study: the dashboard lets you stand on any past day and see what the forecast said and
what happened, but it cannot forecast today.

## 3. How the records were matched, and what did not add up

{paired_share} of intakes pair with an outcome. The leftovers are mostly animals already there when the
records begin ({in_care_at_start} outcomes with no intake) or still there when they end
({still_in_care} intakes with no outcome). Every raw row is accounted for:

{matching_table}

Eight kinds of record needed a judgment call, such as two intakes with no outcome between them. Each
has a default and an alternative, set out in [the findings](findings.md). The first {start_up_days}
days of the count are not used, because the files begin as if the shelter were empty.

## 4. How the forecast works, in five steps

1. **Who is here now, and for how long.** An animal on day 3 is more likely to leave tomorrow than one on day 90.
2. **How fast animals leave.** For each length of stay, take the past year and ask: of the animals
   that got this far, what share left that day? An animal still in care counts as "got this far, has
   not left". It is not dropped or treated as a short stay.
3. **How many will arrive.** The daily average of the past 8 weeks, moved up or down by how arrivals
   changed at this point in the past 3 years.
4. **Walk forward one day at a time.** Everyone gets a day older, some leave, new ones arrive.
5. **The 80% range.** Make the same forecast every 4 weeks over the past {range_years} years and see
   how far off it was. The range is the distance that 8 in 10 of those stayed within.

Dogs, cats, other species, and animals under two months old at arrival are each forecast on their own,
because they leave on different timetables.

## 5. How it was tested so it could not cheat

The method was chosen using records up to {choosing_cutoff} only, then frozen. Every forecast from
2020 on was made again from only the records on file that day, with the matching redone from scratch.
A test in the code changes the later records and checks the forecast comes out identical. If the
matching had been done once with all the records, it would have moved a forecast by {leak_average}
animals on average and {leak_most} at most, so redoing it mattered little, but it is done anyway.

One thing cannot be checked: the files show records as corrected later, not as first entered.

## 6. The honest results

Average miss from 2021 to May 2025, in animals, against the best simple guess:

{headline_table}

The last column was added after the scores were seen. It is a second reading, not a change to how
the method was chosen.

- The 80% range held the truth {coverage} of the time. It should be 80%, so the range is a little too
  wide, probably because 2020's misses stayed in its 3-year memory.
- In 2020 the forecast lost to "same as today" for every group and horizon, and the range held only
  {coverage_2020} of the time.
- The worst miss for all animals at 4 weeks was {all_4_worst}, on an average of {all_average} in care.

## 7. What it cannot do

- **Count kennels.** Animals in foster homes appear to be included, and the files cannot say how many.
- **Forecast dogs** better than today's count.
- **See eight weeks ahead** better than last year's count.
- **Foresee shocks:** 2020, outbreaks, policy changes, adoption events. It learns of them only once
  they show up in the numbers.
- **Work at another shelter** without its own test.
- **Forecast today,** because the data froze on {last_record}.

## 8. What a shelter could do with it anyway

Use it for cats 2 to 4 weeks ahead and the all-animal total 2 weeks ahead, with its range. Keep "same
as today" for dogs. To try it on another shelter's export, `shelter_flow/load.py` is the one file to
change; then run the same test before trusting it.

The dashboard's scenario page rescales the forecast's own arrival and leaving rates from
{scenario_day}, the last full day of data, to ask "what if 10% more animals arrived?" or "what if
animals left 10% faster?". Those are hypothetical and untested, and are labelled that way.

## 9. Check it yourself

- The dashboard, in [`dashboard/`](../dashboard/). How to run it is in the [README](../README.md#reproduce-it).
- [The model card](model-card.md): intended use, limits, failure modes and ethics.
- [The forecast test](forecast.md) and [the record checks](findings.md), both written by the code.
- The commands that rebuild everything from the raw files are in the README. The download is about
  55 MB and the replay takes about 20 minutes.

## Open questions

These are open, not instructions. Each would need someone who knows Austin's records.

- **Are animals in foster homes in the count?** The files have no foster record, so they appear to
  be. A kennel count from the shelter's own system would settle it.
- **How do the newer files line up with the older ones?** Intake types, outcome types and species
  lists were all replaced in May 2025. Someone who knows the shelter would need to map them.
- **Are the eight judgment calls in [the findings](findings.md) the right defaults?** Each has an
  alternative, and the shelter's staff would know which is closer to what happened.
