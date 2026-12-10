---
title: How many animals will the shelter be caring for in a few weeks?
---

```sql facts
select * from austin.facts
```

```sql verdicts
select * from austin.verdicts
```

```sql headline
select v."group", v.weeks, v.forecast_miss, v.best_guess_miss, v.best_guess,
       1 - v.forecast_miss / v.best_guess_miss as gain
from austin.verdicts v
```

<div class="kicker">Austin Animal Center · public records · frozen study</div>

<p class="lede">
A shelter plans staff, foster drives and transfers weeks ahead, and every one of those plans rests on one number: how many animals will be in care then. This dashboard tests whether Austin Animal Center's own intake and outcome records can forecast that number <b>2, 4 and 8 weeks ahead</b> better than the guesses a manager would make anyway, and shows exactly where they cannot.
</p>

<Grid cols=4>
  <BigValue data={facts} value=paired_share title="Intakes matched to an outcome" fmt=pct1/>
  <BigValue data={facts} value=test_dates title="Forecast dates in the fair test" fmt=num0/>
  <BigValue data={headline.filter(d => d.group === 'Cats' && d.weeks === 2)} value=gain title="Cats, 2 weeks: smaller miss than the best guess" fmt=pct0/>
  <BigValue data={facts} value=range_coverage title="Truth inside the 80% range" fmt=pct0/>
</Grid>

## The answer

```sql grid
select "group" as animals,
       max(case when weeks = 2 then label end) as two,
       max(case when weeks = 4 then label end) as four,
       max(case when weeks = 8 then label end) as eight
from (
    select "group", weeks,
           case verdict
             when 'yes' then 'Yes · off by ' || cast(round(forecast_miss) as integer) || ' on average'
             when 'not proven' then 'Not proven'
             else 'No · use ' || case best_guess when 'Same as today' then 'today''s count' when 'Same as this time last year' then 'last year''s count' else 'today + last year''s change' end
           end as label
    from austin.verdicts
)
group by "group"
order by case "group" when 'Cats' then 1 when 'All animals' then 2 else 3 end
```

<DataTable data={grid} rows=all>
  <Column id=animals title="Does the forecast beat every simple guess?"/>
  <Column id=two title="2 weeks ahead"/>
  <Column id=four title="4 weeks ahead"/>
  <Column id=eight title="8 weeks ahead"/>
</DataTable>

<p class="note">Scored on <Value data={facts} column=test_dates/> dates from 2021 to May 2025 that the method never saw while it was being chosen. The method was fixed using records up to <Value data={facts} column=choosing_cutoff fmt="mmmm d, yyyy"/> only.</p>

<div class="card-grid two">
  <div class="card"><h4>Use it for cats and the total, 2 to 4 weeks out</h4><p>That is where it beat every simple guess. Kitten season makes cat numbers swing, and the forecast follows the season.</p></div>
  <div class="card"><h4>Keep today's count for dogs</h4><p>Dog numbers barely move with the seasons. "Same as today" was closer than the forecast at every horizon.</p></div>
  <div class="card"><h4>Do not plan 8 weeks out from it</h4><p>Two months ahead, copying last year's count did as well. The forecast adds nothing there.</p></div>
  <div class="card"><h4>Answer a high forecast with capacity</h4><p>Fosters, transfers and adoption events. The forecast says nothing about any individual animal.</p></div>
</div>

## What the forecast said, and what happened

```sql replay_all
select cast(target as date) as date,
       actual as "What happened",
       forecast as "Forecast",
       low as band_low,
       high - low as "Range"
from austin.forecasts
where period in ('test', 'covid') and "group" = 'All animals' and weeks = 2
order by date
```

<div class="label-row">
  <span class="label observed">What happened</span>
  <span class="label forecast">Forecast made 2 weeks earlier, with its 80% range shaded</span>
</div>

<Chart data={replay_all} x=date yFmt=num0 legend=false chartAreaHeight=300 title="All animals in care, 2020 to 2025" subtitle="Blue: forecast made 2 weeks before" seriesColors={{"Band Low": "rgba(0,0,0,0)", "Range": "rgba(43,92,138,0.18)"}}>
  <Area y={["band_low", "Range"]} line=false fillOpacity=1/>
  <Line y="What happened" lineColor="#3f4b57" lineWidth=1.8/>
  <Line y="Forecast" lineColor="#2b5c8a" lineWidth=2/>
  <ReferenceArea xMin='2020-01-01' xMax='2020-12-31' label="2020: COVID" color="#a8453a" opacity=0.1/>
</Chart>

## Explore

<div class="card-grid">
  <div class="card"><h4><a href="/history">What happened, 2013 to 2025</a></h4><p>Animals in care each day, the seasons, arrivals and departures, and how long animals stay.</p></div>
  <div class="card"><h4><a href="/replay">Stand on any day</a></h4><p>Pick a day from 2015 to 2025 and see what the forecast said, the simple guesses, and what happened next.</p></div>
  <div class="card"><h4><a href="/accuracy">How good is the forecast?</a></h4><p>Every method's average miss, year by year, where the simple guesses win, and how the method was chosen.</p></div>
  <div class="card"><h4><a href="/scenarios">What if?</a></h4><p>Hypothetical: change arrivals or how fast animals leave, and see how the count would respond.</p></div>
  <div class="card"><h4><a href="/method">Method, data and limits</a></h4><p>Where the data comes from, how records were matched, how the test was kept fair, and what the forecast cannot do.</p></div>
</div>

<p class="note">
Source: Austin Animal Center intake and outcome records from the City of Austin open data portal, public domain. They run from <Value data={facts} column=first_record fmt="mmm d, yyyy"/> to <Value data={facts} column=last_record fmt="mmm d, yyyy"/> and were downloaded on <Value data={facts} column=downloaded fmt="mmm d, yyyy"/> for this study. The records stop when the city changed software, so this is a study of the past, not today's forecast. The count includes animals in foster homes: it is not a kennel count.
</p>
