---
title: Method, data and limits
sidebar_position: 6
---

```sql facts
select * from austin.facts
```

```sql timeline
select cast(first_record as date) as first_day,
       cast(first_record as date) + cast(start_up_days as integer) - 1 as start_up_end,
       (select count(*) from austin.tried_methods
         where not (version like 'Same%' or version like 'Today%')) as versions_tried
from austin.facts
```

```sql matching
select category, description, intake_rows, outcome_rows from austin.matching
```

<div class="kicker">How it was built and tested</div>

<p class="lede">
The business question, the data and where it comes from, how the records were matched, how the forecast works, how the test was kept fair, and what the forecast cannot do.
</p>

## The business problem and the objectives

A shelter director plans kennel staff, foster drives, transfers and supply orders weeks in advance, and each of those plans needs the number of animals that will be in care. The objectives were to:

1. turn the raw intake and outcome files into one honest daily count of animals in care;
2. estimate how long animals stay, without guessing how unfinished stays will end;
3. forecast animals in care 2, 4 and 8 weeks ahead, for dogs, cats and all animals;
4. test the forecast on years it never saw, against three simple guesses, and report where it loses;
5. let anyone explore the history, the forecasts and what-if scenarios without installing anything.

## The data and where it comes from

<Grid cols=3>
  <BigValue data={facts} value=intake_rows title="Intake records" fmt=num0/>
  <BigValue data={facts} value=outcome_rows title="Outcome records" fmt=num0/>
  <BigValue data={facts} value=paired title="Matched visits" fmt=num0/>
</Grid>

Austin Animal Center's intake and outcome files from the City of Austin open data portal, marked public domain: one row per animal arriving and one per animal leaving. They run from <Value data={facts} column=first_record fmt="mmmm d, yyyy"/> to <Value data={facts} column=last_record fmt="mmmm d, yyyy"/> and were downloaded on <Value data={facts} column=downloaded fmt="mmmm d, yyyy"/> for this study. Only the animal ID, species, dates, intake and outcome types and age at arrival are read. Names and breeds are never read, and this dashboard holds counts only.

The records stop in May 2025 because the city changed software. The newer files give animals new ID numbers and change what the columns mean, so the two systems cannot be joined reliably, and the newer files list no license. They are used only as a consistency check.

## How the records were matched

Each animal's records were put in time order and each arrival was paired with the next departure. Every raw row is accounted for:

<DataTable data={matching} rows=all>
  <Column id=description title="What happened"/>
  <Column id=intake_rows title="Intake rows" fmt=num0/>
  <Column id=outcome_rows title="Outcome rows" fmt=num0/>
</DataTable>

Eight kinds of record needed a judgment call, such as two intakes with no outcome between them. Each has a default and an alternative, set out in `docs/findings.md` in the repository. The first <Value data={facts} column=start_up_days/> days are not used, because the files begin as if the shelter were empty.

## How the forecast works

1. **Who is here now, and for how long.** An animal on day 3 is more likely to leave tomorrow than one on day 90.
2. **How fast animals leave.** For each length of stay, over the past year: of the animals that got this far, what share left that day? An animal still in care counts as "got this far, has not left", so unfinished stays are used without guessing their end.
3. **How many will arrive.** The daily average of the past 8 weeks, moved up or down by how arrivals changed at this point in the past 3 years.
4. **Walk forward one day at a time.** Everyone gets a day older, some leave, new ones arrive.
5. **The 80% range.** The same forecast, made every 4 weeks over the past 3 years: the range is the distance that 8 in 10 of its misses stayed within.

Dogs, cats, other species and animals under two months old at arrival are each forecast on their own, because they leave on different timetables.

## How the test was kept fair

<div class="card-grid">
  <div class="card"><h4><Value data={timeline} column=first_day fmt="mmm yyyy"/> to <Value data={timeline} column=start_up_end fmt="mmm yyyy"/></h4><p>Start-up. The count is too low because the files begin as if the shelter were empty. Not used.</p></div>
  <div class="card"><h4>2015 to 2019</h4><p>Used to choose the method. <Value data={timeline} column=versions_tried/> versions tried; a step was kept only if it cut the score by 2 points. Then frozen.</p></div>
  <div class="card"><h4>2020</h4><p>Scored, but reported on its own: COVID emptied the shelter and no method could foresee it.</p></div>
  <div class="card"><h4>2021 to May 2025</h4><p>The fair test. Every two weeks the forecast was remade from only the records on file that day.</p></div>
</div>

- **No peeking.** For every test date, all records after that day were thrown away and the matching was redone from scratch. A test in the code changes later records and checks the forecast does not move.
- **Three simple guesses as the bar to beat:** "same as today", "same as this time last year", and "today plus last year's change".
- **One thing cannot be checked.** The files show records as corrected later, not as first entered, so the test saw slightly cleaner information than daily use would.

## Assumptions and limitations

- **Not a kennel count.** Animals in foster homes appear to be included; the files cannot say how many.
- **The coming weeks look like the recent past.** Shocks break that assumption, as 2020 showed.
- **All species in the total,** including wildlife.
- **One shelter, one city, one era.** Austin is a large municipal shelter with a live-release policy; another shelter would need its own test.
- **Frozen at May 2025.** This is a study of the past, not a live forecast.
- **Scenarios are hypothetical.** They rescale the fitted model's own arrival and leaving rates, and were never tested.

## Ethics of animal-outcome data

- Outcomes include euthanasia and death in care. The forecast treats every outcome only as "no longer in care" and never predicts the kind of outcome.
- The dashboard shows counts only: no per-animal lookup and no names.
- A high forecast is a call for capacity (fosters, transfers, adoption events, staff), never for choosing which animals leave. The forecast gives no basis for decisions about individual animals.
- It is not a tool for comparing shelters or judging a shelter's performance.

## Reproduce it

Everything here is rebuilt from the public records by the Python code in the repository, and the dashboard reads small tables that code writes. The README lists the commands, the model card (`docs/model-card.md`) covers intended use and failure modes, and `docs/forecast.md` and `docs/findings.md` hold every table.
