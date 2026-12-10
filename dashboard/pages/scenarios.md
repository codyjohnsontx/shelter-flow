---
title: What if? Hypothetical scenarios
sidebar_position: 5
---

```sql facts
select * from austin.facts
```

<div class="kicker">Hypothetical, not a forecast</div>

<p class="lede">
The last full day of Austin's records is <Value data={facts} column=scenario_day fmt="mmmm d, yyyy"/> and the forecast made that day is the starting point. Change two of its inputs: how many animals arrive, and how fast animals leave. The page reruns the forecast in your browser with those inputs and shows how the count of animals in care would respond.
</p>

<Alert status="warning">
<b>These are hypothetical scenarios.</b> They were never tested against what happened, and no policy is assumed to produce them. Use them to ask "how sensitive is the count to arrivals and stays?", not "what will happen".
</Alert>

<div class="label-row">
  <span class="label observed">Observed</span>
  <span class="label forecast">Forecast as fitted</span>
  <span class="label scenario">Hypothetical scenario</span>
</div>

<Dropdown name=group title="Animals">
    <DropdownOption value="All animals"/>
    <DropdownOption value="Cats"/>
    <DropdownOption value="Dogs"/>
</Dropdown>

<Slider name=arrivals title="Arrivals, % of expected" min=50 max=150 step=5 defaultValue=100 fmt='0"%"' size=large/>

<Slider name=leaving title="Leaving speed, % of fitted rate" min=50 max=150 step=5 defaultValue=100 fmt='0"%"' size=large/>

```sql scenario_path
-- The forecast's walk forward, written as sums so it runs as one query.
-- An animal here n days survives each coming day with chance 1 - (leaving rate at its new length of stay).
-- A scenario multiplies expected arrivals and every leaving rate. At 100% and 100% this is the forecast.
with settings as (
    select ${inputs.arrivals} / 100.0 as arrive_scale,
           ${inputs.leaving} / 100.0 as leave_scale
),
parts as (
    select * from austin.model_parts
    where '${inputs.group.value}' = 'All animals'
       or species = case '${inputs.group.value}' when 'Dogs' then 'Dog' when 'Cats' then 'Cat' end
),
oldest as (select max(days_here) as days from parts),
rates as (
    select part, days_here, here,
           ln(greatest(1 - least(leave_rate * leave_scale, 1), 1e-12)) as log_stay
    from parts cross join settings
),
steps as (select step from range(1, 57) as t(step)),
present as (
    select now.part, now.here, steps.step,
           sum(later.log_stay) over (partition by now.part, now.days_here order by steps.step) as log_survive
    from rates as now
    cross join steps
    cross join oldest
    join rates as later
      on later.part = now.part and later.days_here = least(now.days_here + steps.step, oldest.days)
    where now.here > 0
),
fresh as (
    select part, days_here as age,
           exp(sum(log_stay) over (partition by part order by days_here)) as survive
    from rates
    where days_here < 56
),
arriving as (
    select steps.step, sum(coming.arrivals * settings.arrive_scale * fresh.survive) as expected
    from steps
    join austin.model_arrivals as coming on coming.day_ahead <= steps.step
    join fresh on fresh.part = coming.part and fresh.age = steps.step - coming.day_ahead
    cross join settings
    group by steps.step
),
staying as (
    select step, sum(here * exp(log_survive)) as expected
    from present
    group by step
)
select arriving.step as day_ahead,
       arriving.expected + coalesce(staying.expected, 0) as scenario
from arriving
left join staying using (step)
order by day_ahead
```

```sql scenario_chart
-- One line per day: the 8 weeks before the last day, then the 8 weeks after.
-- The forecast and scenario lines start from the last observed count so the lines join.
with anchor as (
    select cast(scenario_day as date) as day from austin.facts
),
observed as (
    select d.date, d.in_care
    from austin.daily_in_care d, anchor
    where d."group" = '${inputs.group.value}'
      and d.date between anchor.day - interval 56 day and anchor.day
),
ahead as (
    select cast(b.date as date) as date, b.forecast, s.scenario
    from austin.model_baseline b
    join ${scenario_path} s on s.day_ahead = b.day_ahead
    where b."group" = '${inputs.group.value}'
)
select o.date,
       o.in_care as "Observed",
       case when o.date = anchor.day then o.in_care end as "Forecast",
       case when o.date = anchor.day then o.in_care end as "Scenario"
from observed o, anchor
union all
select date, null, forecast, scenario from ahead
order by date
```

```sql horizons
select b.day_ahead / 7 as weeks,
       cast(b.date as date) as date,
       b.forecast,
       b.low,
       b.high,
       s.scenario,
       s.scenario - b.forecast as change,
       (s.scenario - b.forecast) / b.forecast as change_share
from austin.model_baseline b
join ${scenario_path} s on s.day_ahead = b.day_ahead
where b."group" = '${inputs.group.value}' and b.day_ahead in (14, 28, 56)
order by b.day_ahead
```

```sql today
select in_care
from austin.daily_in_care, austin.facts
where "group" = '${inputs.group.value}' and date = cast(scenario_day as date)
```

```sql peak
select max(in_care) as peak
from austin.daily_in_care
where "group" = '${inputs.group.value}' and year(date) >= 2021
```

```sql crossing
select min(b.date) as first_day, count(*) as days_over
from austin.model_baseline b
join ${scenario_path} s on s.day_ahead = b.day_ahead
cross join ${peak} p
where b."group" = '${inputs.group.value}' and s.scenario > p.peak
```

<Grid cols=4>
  <BigValue data={today} value=in_care title="In care, last day" fmt=num0/>
  <BigValue data={horizons.filter(d => d.weeks === 4)} value=forecast title="Forecast, 4 weeks" fmt=num0/>
  <BigValue data={horizons.filter(d => d.weeks === 4)} value=scenario title="Scenario, 4 weeks" fmt=num0/>
  <BigValue data={horizons.filter(d => d.weeks === 4)} value=change title="Difference" fmt='+#,##0;-#,##0;0'/>
</Grid>

<Chart data={scenario_chart} x=date yFmt=num0 yMax={Math.ceil(peak[0].peak * 1.04 / 100) * 100} chartAreaHeight=320 title="{inputs.group.label} in care" subtitle="Dashed: hypothetical scenario" legend=true>
  <Line y="Observed" lineColor="#3f4b57" lineWidth=2/>
  <Line y="Forecast" lineColor="#2b5c8a" lineWidth=2.5/>
  <Line y="Scenario" lineColor="#c7782e" lineWidth=2.5 lineType=dashed/>
  <ReferenceLine data={peak} y=peak label="Highest count from 2021 to 2025" color="#a8453a" lineType=dotted labelPosition=aboveStart/>
</Chart>

{#if crossing[0].days_over > 0}
<Alert status="negative">
Under this scenario the count passes <Value data={peak} column=peak fmt=num0/> animals, the highest level seen from 2021 to 2025, on <Value data={crossing} column=first_day fmt="mmmm d"/> and stays above it on <Value data={crossing} column=days_over/> of the 56 days.
</Alert>
{:else}
<Alert status="positive">
Under this scenario the count stays below <Value data={peak} column=peak fmt=num0/> animals, the highest level seen from 2021 to 2025, for all 56 days.
</Alert>
{/if}

<DataTable data={horizons} rows=all>
  <Column id=weeks title="Weeks ahead"/>
  <Column id=date title="Date" fmt="mmm d, yyyy"/>
  <Column id=forecast title="Forecast" fmt=num0/>
  <Column id=low title="80% range, low" fmt=num0/>
  <Column id=high title="80% range, high" fmt=num0/>
  <Column id=scenario title="Scenario" fmt=num0/>
  <Column id=change title="Change" fmt='+#,##0;-#,##0;0'/>
  <Column id=change_share title="Change, %" fmt='+0.0%;-0.0%;0.0%'/>
</DataTable>

<p class="note">The 80% range belongs to the forecast, not to the scenario. Compare the change with the width of that range: a change smaller than the range is within the forecast's usual error.</p>

## How long stays would be

```sql stay_curve
-- Share of new arrivals still in care after each number of days, from the same leaving rates.
-- Each part is weighted by how many arrivals it expects over the coming 8 weeks.
with settings as (
    select ${inputs.leaving} / 100.0 as leave_scale
),
parts as (
    select * from austin.model_parts
    where '${inputs.group.value}' = 'All animals'
       or species = case '${inputs.group.value}' when 'Dogs' then 'Dog' when 'Cats' then 'Cat' end
),
weights as (
    select part, sum(arrivals) as arrivals
    from austin.model_arrivals
    where part in (select part from parts)
    group by part
),
curves as (
    select p.part, p.days_here,
           exp(sum(ln(greatest(1 - least(p.leave_rate, 1), 1e-12))) over w) as fitted,
           exp(sum(ln(greatest(1 - least(p.leave_rate * settings.leave_scale, 1), 1e-12))) over w) as scenario
    from parts p cross join settings
    window w as (partition by p.part order by p.days_here)
)
select c.days_here,
       sum(c.fitted * w.arrivals) / sum(w.arrivals) as "Forecast",
       sum(c.scenario * w.arrivals) / sum(w.arrivals) as "Scenario"
from curves c join weights w using (part)
where c.days_here <= 120
group by c.days_here
order by c.days_here
```

```sql stay_median
select min(days_here) filter (where "Forecast" <= 0.5) as fitted,
       min(days_here) filter (where "Scenario" <= 0.5) as scenario
from ${stay_curve}
```

<Grid cols=2>
  <BigValue data={stay_median} value=fitted title="Typical stay, as fitted (days)" fmt=num0/>
  <BigValue data={stay_median} value=scenario title="Typical stay, scenario (days)" fmt=num0/>
</Grid>

<LineChart data={stay_curve} x=days_here y={["Forecast", "Scenario"]} yFmt=pct0 xAxisTitle="Days since arrival" yAxisTitle="Share still in care" seriesColors={{"Forecast": "#2b5c8a", "Scenario": "#c7782e"}} chartAreaHeight=240 title="New arrivals still in care"/>

<p class="note">"Typical stay" is the day by which half of new arrivals have left, from the fitted leaving rates on the last day. Leaving speed works like stay length: at 80% speed, stays get longer; at 120%, shorter.</p>

## What makes these scenarios defensible, and what does not

- **They are built only from the fitted model's own parts.** The forecast already holds who is here and for how long, the chance of leaving at each length of stay, and the expected arrivals for each coming day. A scenario multiplies the arrivals, or every leaving rate, by one number, then walks forward exactly as the forecast does. At 100% and 100% it reproduces the forecast to the animal, and a test checks that.
- **Leaving speed stands in for adoptions, transfers and returns together.** The model does not know why animals leave, so it cannot separate "more adoptions" from "more transfers". A 10% rise in adoptions alone would raise the overall leaving speed by less than 10%, by roughly the share of departures that are adoptions (see the history page).
- **The difference is more trustworthy than the level.** The forecast's own errors are shared by the scenario, so the change between them is the useful number. The forecast was only shown to beat simple guesses for cats at 2 to 4 weeks and all animals at 2 weeks.
- **Knock-on effects are not modelled.** If arrivals rise, staff time per animal falls and stays may lengthen; none of that is in here.
- **The highest count since 2021 is a reference, not a capacity.** These records count animals in foster homes too, and say nothing about kennels.
