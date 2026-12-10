---
title: Stand on any day
sidebar_position: 3
---

<div class="kicker">Replay: what the forecast said, and what happened</div>

<p class="lede">
Pick a day from 2015 to 2025. The chart shows the count of animals in care up to that day, the forecast made that day for 2, 4 and 8 weeks ahead with its 80% range, the three simple guesses, and what actually happened next. Each forecast used only the records on file that day.
</p>


```sql day_range
-- Slider values are days since 1899-12-30, the spreadsheet date count, so they can be shown as dates.
-- It opens on the first forecast made in June 2024.
select min(cast(made_on as date) - date '1899-12-30') as first_day,
       max(cast(made_on as date) - date '1899-12-30') as last_day,
       min(cast(made_on as date) - date '1899-12-30') filter (where made_on >= '2024-06-01') as opening_day
from austin.forecasts
```

<Grid cols=2>
<Dropdown name=group title="Animals">
    <DropdownOption value="All animals"/>
    <DropdownOption value="Cats"/>
    <DropdownOption value="Dogs"/>
</Dropdown>
</Grid>

<Slider name=day title="Forecast made on" data={day_range} minColumn=first_day maxColumn=last_day step=14 defaultValue=opening_day fmt="mmm d, yyyy" size=full/>

<p class="note">Tip: try March 2020, when COVID emptied the shelter and the forecast was caught out, or any spring, when kitten season starts.</p>

```sql chosen
select date '1899-12-30' + cast(${inputs.day} as integer) as day
```

```sql made
select f.*
from austin.forecasts f, ${chosen} c
where cast(f.made_on as date) = c.day and f."group" = '${inputs.group.value}'
order by f.weeks
```

```sql today_row
select min(same_as_today) as in_care,
       any_value(period_name) as period_name,
       any_value(period) as period
from ${made}
```

```sql fan
-- The forecast fan: today's count, then the forecast and its range at each horizon.
select c.day as date, t.in_care as forecast, t.in_care as band_low, 0 as band_width,
       null as same_as_today, null as same_as_last_year, null as today_plus_change
from ${chosen} c, ${today_row} t
union all
select cast(target as date), forecast, low, high - low,
       same_as_today, same_as_last_year, today_plus_change
from ${made}
```

```sql fan_daily
-- The fan drawn day by day: straight lines between today's count and each horizon,
-- so the band has no gaps. Only the four points themselves are forecasts.
with points as (
    select date, forecast, band_low, band_width,
           lead(date) over (order by date) as next_date,
           lead(forecast) over (order by date) as next_forecast,
           lead(band_low) over (order by date) as next_low,
           lead(band_width) over (order by date) as next_width
    from ${fan}
),
days as (
    select p.*, cast(p.date + d.n * interval 1 day as date) as day,
           d.n / (p.next_date - p.date) as t
    from points p, range(0, 28) as d(n)
    where p.next_date is not null and d.n < p.next_date - p.date
)
select day as date,
       band_low + t * (next_low - band_low) as band_low,
       band_width + t * (next_width - band_width) as band_width
from days
union all
select date, band_low, band_width from ${fan} where date = (select max(date) from ${fan})
```

```sql replay_chart
with window_days as (
    select d.date, d.in_care, c.day
    from austin.daily_in_care d, ${chosen} c
    where d."group" = '${inputs.group.value}'
      and d.date between c.day - interval 112 day and c.day + interval 56 day
)
select w.date,
       case when w.date <= w.day then w.in_care end as "Up to that day",
       case when w.date >= w.day then w.in_care end as "What happened",
       f.forecast as "Forecast",
       b.band_low,
       b.band_width as "Range",
       f.same_as_today as "Same as today",
       f.same_as_last_year as "Same as last year",
       f.today_plus_change as "Today plus last year's change"
from window_days w
left join ${fan} f on f.date = w.date
left join ${fan_daily} b on b.date = w.date
order by w.date
```

```sql axis
select floor(least(min(in_care), (select min(band_low) from ${fan_daily})) * 0.85 / 100) * 100 as low
from austin.daily_in_care d, ${chosen} c
where d."group" = '${inputs.group.value}'
  and d.date between c.day - interval 112 day and c.day + interval 56 day
```

```sql scored
select weeks,
       cast(target as date) as target,
       actual,
       forecast,
       low,
       high,
       same_as_today,
       same_as_last_year,
       today_plus_change,
       forecast - actual as miss,
       format('{:,d}', cast(round(low) as integer)) || ' to ' || format('{:,d}', cast(round(high) as integer)) as range_text,
       case
         when abs(forecast - actual) <= least(abs(same_as_today - actual), abs(same_as_last_year - actual), abs(today_plus_change - actual)) then 'Forecast'
         when abs(same_as_today - actual) <= least(abs(same_as_last_year - actual), abs(today_plus_change - actual)) then 'Same as today'
         when abs(same_as_last_year - actual) <= abs(today_plus_change - actual) then 'Same as last year'
         else 'Today plus last year''s change'
       end as closest,
       case when in_range then 'Yes' else 'No' end as inside
from ${made}
order by weeks
```

{#if today_row[0].period === 'choosing'}
<Alert status="info">
This forecast is from the years used to <b>choose</b> the method (2015 to 2019). It looks better than it would have been in real use, because the method was picked on these dates. The fair test starts in 2020.
</Alert>
{:else if today_row[0].period === 'covid'}
<Alert status="warning">
This forecast is from <b>2020</b>. When COVID hit, arrivals collapsed and the forecast kept expecting normal ones. It lost to "same as today" for every group and horizon in 2020.
</Alert>
{:else}
<Alert status="positive">
This forecast is from the <b>held-back test</b> (2021 to May 2025). The method was fixed before any of these dates were scored.
</Alert>
{/if}

<Grid cols=4>
  <BigValue data={today_row} value=in_care title="In care that day" fmt=num0/>
  <BigValue data={scored.filter(d => d.weeks === 2)} value=forecast title="Forecast, 2 weeks" fmt=num0/>
  <BigValue data={scored.filter(d => d.weeks === 2)} value=actual title="What happened, 2 weeks" fmt=num0/>
  <BigValue data={scored.filter(d => d.weeks === 2)} value=miss title="Miss, 2 weeks" fmt='+#,##0;-#,##0;0'/>
</Grid>

<div class="label-row">
  <span class="label observed">Observed up to that day</span>
  <span class="label observed">Dotted: what happened next</span>
  <span class="label forecast">Forecast, with its 80% range shaded</span>
  <span class="label guess symbol">&#9632; Same as today</span>
  <span class="label guess symbol">&#9650; Same as last year</span>
  <span class="label guess symbol">&#9670; Today plus last year's change</span>
</div>

<Chart data={replay_chart} x=date yFmt=num0 yMin={axis[0].low} legend=false chartAreaHeight=340 seriesColors={{"Band Low": "rgba(0,0,0,0)", "Range": "rgba(43,92,138,0.18)"}} echartsOptions={{legend: {data: ["Up To That Day", "What Happened", "Forecast", "Range", "Same As Today", "Same As Last Year", "Today Plus Last Year's Change"]}}} title="{inputs.group.label} in care" subtitle="Forecasts made on the dashed line">
  <Area y={["band_low", "Range"]} line=false fillOpacity=1/>
  <Line y="Up to that day" lineColor="#3f4b57" lineWidth=2/>
  <Line y="What happened" lineColor="#3f4b57" lineWidth=1.5 lineType=dotted/>
  <Line y="Forecast" lineColor="#2b5c8a" lineWidth=2.5 handleMissing=connect markers=true markerSize=7/>
  <Scatter y="Same as today" fillColor="#a9a291" shape=rect pointSize=10 opacity=1/>
  <Scatter y="Same as last year" fillColor="#8c826d" shape=triangle pointSize=11 opacity=1/>
  <Scatter y="Today plus last year's change" fillColor="#6f8aa3" shape=diamond pointSize=11 opacity=1/>
  <ReferenceLine data={chosen} x=day color="#3f4b57" lineType=dashed/>
</Chart>

<DataTable data={scored} rows=all>
  <Column id=weeks title="Weeks"/>
  <Column id=target title="Date" fmt="mmm d, yyyy"/>
  <Column id=actual title="Actual" fmt=num0/>
  <Column id=forecast title="Forecast" fmt=num0/>
  <Column id=range_text title="80% range"/>
  <Column id=same_as_today title="Today" fmt=num0/>
  <Column id=same_as_last_year title="Last year" fmt=num0/>
  <Column id=today_plus_change title="Today + change" fmt=num0/>
  <Column id=closest title="Closest"/>
</DataTable>

<p class="note">Forecasts made within 8 weeks of the end of the records (May 4, 2025) have no answer yet at the longer horizons, so they show fewer rows. The count shown before the chosen day is from all the records, as matched today; the forecast itself saw only what was on file that day, which can differ by a few animals.</p>

## How to read one day

- **One day is an anecdote.** The forecast can lose on any single day and still be the better method on average. The [accuracy page](/accuracy) scores every day together.
- **The range is about the past.** It is the distance that 8 in 10 of the forecast's misses stayed within over the previous 3 years, so it is wider after bad years such as 2020.
- **"What happened" is a count of animals in care, including fosters.** It is not a kennel count.
