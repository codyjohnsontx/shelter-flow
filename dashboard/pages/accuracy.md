---
title: How good is the forecast?
sidebar_position: 4
---

```sql facts
select * from austin.facts
```

<div class="kicker">Evaluation against simple guesses</div>

<p class="lede">
Every two weeks from 2015 to 2025 the forecast was made again, as if standing on that day, and compared with three guesses a manager could make without a model. The method was chosen on 2015 to 2019 and frozen before 2020 to 2025 was scored. Where a simple guess did better, this page says so.
</p>

<div class="card-grid">
  <div class="card"><h4>Same as today</h4><p>The count in a few weeks will be what it is today.</p></div>
  <div class="card"><h4>Same as last year</h4><p>The count will be what it was on the same date last year.</p></div>
  <div class="card"><h4>Today plus last year's change</h4><p>Today's count, moved by however much it rose or fell over the same weeks last year.</p></div>
</div>

## The verdict

```sql verdict_grid
select "group",
       max(case when weeks = 2 then verdict end) as two,
       max(case when weeks = 4 then verdict end) as four,
       max(case when weeks = 8 then verdict end) as eight
from (
    select "group", weeks,
           case verdict
             when 'yes' then 'Yes, beats every guess'
             when 'not proven' then 'Not proven'
             else 'No: use ' || case best_guess when 'Same as today' then 'today''s count' when 'Same as this time last year' then 'last year''s count' else 'today + last year''s change' end
           end as verdict
    from austin.verdicts
)
group by "group"
order by case "group" when 'Dogs' then 1 when 'Cats' then 2 else 3 end
```

<DataTable data={verdict_grid} rows=all>
  <Column id=group title=" "/>
  <Column id=two title="2 weeks ahead"/>
  <Column id=four title="4 weeks ahead"/>
  <Column id=eight title="8 weeks ahead"/>
</DataTable>

<p class="note">"Yes" means a smaller average miss than every simple guess from 2021 to May 2025, and also from 2022 on. "Not proven" means it won from 2021 but not from 2022 on: in 2021 the guesses based on last year were copying the strange year of 2020, which made them easy to beat.</p>

## Average miss, in animals

<Dropdown name=period title="Dates scored" defaultValue="test">
    <DropdownOption value="test" valueLabel="Test: 2021 to May 2025"/>
    <DropdownOption value="test_2022" valueLabel="Test without 2021: 2022 to May 2025"/>
    <DropdownOption value="covid" valueLabel="2020 (COVID)"/>
    <DropdownOption value="choosing" valueLabel="Used to choose the method: 2015 to 2019"/>
</Dropdown>

```sql scores
select "group",
       weeks,
       count(distinct made_on) as dates,
       avg(abs(forecast - actual)) as forecast,
       avg(abs(same_as_today - actual)) as same_as_today,
       avg(abs(same_as_last_year - actual)) as same_as_last_year,
       avg(abs(today_plus_change - actual)) as today_plus_change,
       avg(case when in_range then 1.0 else 0.0 end) as in_range
from austin.forecasts
where case '${inputs.period.value}'
        when 'test_2022' then period = 'test' and year >= 2022
        else period = '${inputs.period.value}'
      end
group by "group", weeks
```

```sql score_dates
select max(dates) as dates from ${scores}
```

```sql score_table
select "group", weeks, dates, forecast, same_as_today, same_as_last_year, today_plus_change, in_range,
       case least(round(forecast, 1), round(same_as_today, 1), round(same_as_last_year, 1), round(today_plus_change, 1))
         when round(forecast, 1) then 'Forecast'
         when round(same_as_today, 1) then 'Same as today'
         when round(same_as_last_year, 1) then 'Same as last year'
         else 'Today plus last year''s change'
       end as closest
from ${scores}
order by case "group" when 'Dogs' then 1 when 'Cats' then 2 else 3 end, weeks
```

<DataTable data={score_table} rows=all>
  <Column id=group title="Animals"/>
  <Column id=weeks title="Weeks"/>
  <Column id=forecast title="Forecast" fmt=num1 contentType=colorscale colorScale={['#eef3f8', '#9fbcd6']}/>
  <Column id=same_as_today title="Same as today" fmt=num1/>
  <Column id=same_as_last_year title="Same as last year" fmt=num1/>
  <Column id=today_plus_change title="Today + change" fmt=num1/>
  <Column id=closest title="Closest"/>
  <Column id=in_range title="In 80% range" fmt=pct0/>
</DataTable>

<p class="note">Average distance between each method's number and what happened, over <Value data={score_dates} column=dates/> forecast dates. Lower is better. The 80% range should hold the truth about 80% of the time.</p>

<Dropdown name=group title="Animals">
    <DropdownOption value="All animals"/>
    <DropdownOption value="Cats"/>
    <DropdownOption value="Dogs"/>
</Dropdown>

```sql by_method
select cast(weeks as integer) || ' weeks ahead' as horizon, method, miss from (
    select weeks, 'Forecast' as method, forecast as miss, 1 as o from ${scores} where "group" = '${inputs.group.value}'
    union all select weeks, 'Same as today', same_as_today, 2 from ${scores} where "group" = '${inputs.group.value}'
    union all select weeks, 'Same as last year', same_as_last_year, 3 from ${scores} where "group" = '${inputs.group.value}'
    union all select weeks, 'Today plus last year''s change', today_plus_change, 4 from ${scores} where "group" = '${inputs.group.value}'
)
order by weeks, o
```

<BarChart data={by_method} x=horizon y=miss series=method type=grouped yFmt=num0 yAxisTitle="Average miss, animals" chartAreaHeight=260 title="Average miss by method" seriesColors={{"Forecast": "#2b5c8a", "Same as today": "#a9a291", "Same as last year": "#8c826d", "Today plus last year's change": "#6f8aa3"}} sort=false/>

## Forecast against what happened, 2020 to 2025

<Dropdown name=weeks title="Made how far ahead" defaultValue=4>
    <DropdownOption valueLabel="2 weeks" value=2/>
    <DropdownOption valueLabel="4 weeks" value=4/>
    <DropdownOption valueLabel="8 weeks" value=8/>
</Dropdown>

```sql over_time
select cast(target as date) as date,
       actual as "What happened",
       forecast as "Forecast",
       low as band_low,
       high - low as "Range"
from austin.forecasts
where period in ('test', 'covid')
  and "group" = '${inputs.group.value}'
  and weeks = ${inputs.weeks.value}
order by date
```

<div class="label-row">
  <span class="label observed">What happened</span>
  <span class="label forecast">Forecast made earlier, with its 80% range shaded</span>
</div>

<Chart data={over_time} x=date yFmt=num0 legend=false chartAreaHeight=300 title="{inputs.group.label}: forecast against truth" seriesColors={{"Band Low": "rgba(0,0,0,0)", "Range": "rgba(43,92,138,0.18)"}}>
  <Area y={["band_low", "Range"]} line=false fillOpacity=1/>
  <Line y="What happened" lineColor="#3f4b57" lineWidth=1.8/>
  <Line y="Forecast" lineColor="#2b5c8a" lineWidth=2/>
  <ReferenceArea xMin='2020-01-01' xMax='2020-12-31' label="2020" color="#a8453a" opacity=0.1/>
</Chart>

### Year by year

```sql by_year
select make_date(cast(year as integer), 1, 1) as year, method, miss from (
    select year, 'Forecast' as method, avg(abs(forecast - actual)) as miss from austin.forecasts
      where period in ('test', 'covid') and "group" = '${inputs.group.value}' and weeks = ${inputs.weeks.value} group by year
    union all
    select year, 'Same as today', avg(abs(same_as_today - actual)) from austin.forecasts
      where period in ('test', 'covid') and "group" = '${inputs.group.value}' and weeks = ${inputs.weeks.value} group by year
    union all
    select year, 'Same as last year', avg(abs(same_as_last_year - actual)) from austin.forecasts
      where period in ('test', 'covid') and "group" = '${inputs.group.value}' and weeks = ${inputs.weeks.value} group by year
    union all
    select year, 'Today plus last year''s change', avg(abs(today_plus_change - actual)) from austin.forecasts
      where period in ('test', 'covid') and "group" = '${inputs.group.value}' and weeks = ${inputs.weeks.value} group by year
)
order by year
```

<LineChart data={by_year} x=year y=miss series=method xFmt=yyyy yFmt=num0 markers=true yAxisTitle="Average miss, animals" chartAreaHeight=260 title="Average miss each year, in animals" subtitle="{inputs.group.label}, {inputs.weeks.value} weeks ahead" seriesColors={{"Forecast": "#2b5c8a", "Same as today": "#a9a291", "Same as last year": "#8c826d", "Today plus last year's change": "#6f8aa3"}}/>

## Why the simple guesses sometimes win

- **Dogs:** dog numbers move less with the seasons, so today's count is already a good guess, and the forecast's seasonal adjustment adds noise. When the shelter filled up in 2022 and 2023, the 8-week dog forecast also ran low, because it judged how fast dogs leave from a past year when dogs left faster.
- **Eight weeks ahead:** the forecast's seasonal adjustment is, in the end, built from past years. Over two months, copying last year's count does about as well.
- **2020:** the forecast assumes the coming weeks look like the recent past. When arrivals collapsed in spring 2020 it kept expecting normal ones, so it ran high, then low. Every method had a bad year, and "same as today" had the least bad one.
- **Cats:** cat numbers swing with kitten season. The forecast follows the season and the length of stay, so it beats "same as today" by a wide margin and the best simple guess by a smaller one.

## How the method was chosen

```sql tried
select version, score, case when chosen then 'Chosen' when version like 'Same%' or version like 'Today%' then 'Simple guess' else 'Tried' end as kind
from austin.tried_methods
order by "order"
```

<p class="lede" style="font-size:1rem">
Using records up to <Value data={facts} column=choosing_cutoff fmt="mmmm d, yyyy"/> only, the forecast started as simply as possible and added one idea at a time. A step was kept only if it took at least 2 points off the score: the average miss as a percent of the "same as today" miss, over dogs, cats and all animals at 2, 4 and 8 weeks. Lower is better; "same as today" is 100.
</p>

<BarChart data={tried} x=version y=score series=kind swapXY=true sort=false yFmt=num1 labels=true stackTotalLabel=false xLabelWrap=true chartAreaHeight=460 seriesColors={{"Chosen": "#2b5c8a", "Simple guess": "#a9a291", "Tried": "#c7cfd7"}} xAxisLabels=true/>

<p class="note">Two variants scored slightly lower than the chosen method but did not clear the 2-point rule, so they were not kept. Keeping the rule fixed, rather than picking the lowest score, is what makes the later test fair.</p>
