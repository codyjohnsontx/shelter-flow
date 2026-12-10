---
title: What happened, 2013 to 2025
sidebar_position: 2
---

```sql facts
select * from austin.facts
```

<div class="kicker">Observed history</div>

<p class="lede">
Every number on this page is counted from Austin Animal Center's public records from <Value data={facts} column=first_record fmt="mmmm yyyy"/> to <Value data={facts} column=last_record fmt="mmmm yyyy"/> and nothing here is a forecast.</p>

## Animals in care each day

```sql in_care
select date, "group", in_care
from austin.daily_in_care
where not start_up
order by date
```

```sql start_up
select min(date) as first_day, max(date) as last_day from austin.daily_in_care where start_up
```

<LineChart data={in_care} x=date y=in_care series=group yFmt=num0 chartAreaHeight=300 title="Dogs, cats and all animals" subtitle="End of day, including fosters" seriesColors={{"All animals": "#3f4b57", "Dogs": "#2b5c8a", "Cats": "#c7782e"}} seriesOrder={["All animals", "Dogs", "Cats"]}>
  <ReferenceArea xMin='2020-03-15' xMax='2020-12-31' label="COVID" color="#a8453a" opacity=0.08/>
</LineChart>

<p class="note">This is a count of animals in care, not of kennels: the records have no entry for going to a foster home, so animals in foster appear to be included. "All animals" also includes wildlife, birds and livestock.</p>

## The seasons

<Dropdown name=group title="Animals">
    <DropdownOption value="All animals"/>
    <DropdownOption value="Cats"/>
    <DropdownOption value="Dogs"/>
</Dropdown>

```sql seasonal
select strftime(date, '%b') as month,
       month(date) as month_number,
       case when year(date) between 2015 and 2019 then '2015 to 2019' else '2021 to 2024' end as years,
       avg(in_care) as in_care
from austin.daily_in_care
where "group" = '${inputs.group.value}'
  and (year(date) between 2015 and 2019 or year(date) between 2021 and 2024)
group by all
order by month_number
```

```sql seasonal_flow
select strftime(month, '%b') as month_name,
       month(month) as month_number,
       sum(arrivals) / sum(days) as "Arrivals",
       sum(departures) / sum(days) as "Departures"
from austin.monthly_flows
where "group" = '${inputs.group.value}'
  and full_month
  and year(month) between 2015 and 2024 and year(month) <> 2020
group by all
order by month_number
```

<Grid cols=2>
  <LineChart data={seasonal} x=month y=in_care series=years sort=false xType=category yFmt=num0 markers=true chartAreaHeight=240 title="Average in care, by month" subtitle="{inputs.group.label}" seriesColors={{"2015 to 2019": "#a9a291", "2021 to 2024": "#2b5c8a"}}/>
  <BarChart data={seasonal_flow} x=month_name y={["Arrivals", "Departures"]} type=grouped sort=false yFmt=num1 chartAreaHeight=240 title="Arrivals and departures per day" subtitle="{inputs.group.label}, 2015 to 2024 less 2020" seriesColors={{"Arrivals": "#2b5c8a", "Departures": "#c7782e"}}/>
</Grid>

<p class="note">Spring and early summer bring kittens: cat arrivals rise ahead of departures, and the count climbs until late summer. Dog numbers move much less with the seasons, which is why "same as today" is hard to beat for dogs.</p>

## Arrivals and departures, month by month

```sql flows
select month, arrivals as "Arrivals", departures as "Departures"
from austin.monthly_flows
where "group" = '${inputs.group.value}' and full_month and month >= '2014-10-01'
order by month
```

<LineChart data={flows} x=month y={["Arrivals", "Departures"]} yFmt=num0 chartAreaHeight=260 title="Arrivals and departures per month" seriesColors={{"Arrivals": "#2b5c8a", "Departures": "#c7782e"}}/>

<p class="note">When arrivals run above departures, the count of animals in care rises. Months that are only partly covered by the records are left out.</p>

## Where animals came from, and how they left

```sql by_type
-- Types that make up under 3% of a direction over all the years are shown together as "Other".
with yearly as (
    select year, direction, type, sum("count") as animals
    from austin.flows_by_type
    where "group" = '${inputs.group.value}' and year between 2014 and 2024
    group by year, direction, type
),
totals as (
    select direction, type, sum(animals) as total
    from yearly
    group by direction, type
),
named as (
    select direction, type, total / sum(total) over (partition by direction) >= 0.03 as kept
    from totals
)
select make_date(cast(y.year as integer), 1, 1) as year,
       y.direction,
       case when n.kept then y.type else 'Other' end as type,
       sum(y.animals) as animals
from yearly y join named n on n.direction = y.direction and n.type = y.type
group by 1, 2, 3
order by 1
```

<Grid cols=2>
  <BarChart data={by_type.filter(d => d.direction === 'Arrivals')} x=year y=animals series=type type=stacked100 xFmt=yyyy yFmt=pct0 chartAreaHeight=260 title="How animals arrived" subtitle="{inputs.group.label}, share each year"/>
  <BarChart data={by_type.filter(d => d.direction === 'Departures')} x=year y=animals series=type type=stacked100 xFmt=yyyy yFmt=pct0 chartAreaHeight=260 title="How animals left" subtitle="{inputs.group.label}, share each year"/>
</Grid>

<p class="note">Departures include euthanasia and deaths in care. The forecast treats every departure the same way, as "no longer in care", and never predicts the kind of departure.</p>

## How long animals stay

<Dropdown name=stay_year title="Year the animal left" defaultValue=2024>
    <DropdownOption value=2015/>
    <DropdownOption value=2016/>
    <DropdownOption value=2017/>
    <DropdownOption value=2018/>
    <DropdownOption value=2019/>
    <DropdownOption value=2020/>
    <DropdownOption value=2021/>
    <DropdownOption value=2022/>
    <DropdownOption value=2023/>
    <DropdownOption value=2024/>
</Dropdown>

```sql bands
select band, band_order, stays, stays / sum(stays) over () as share
from austin.stay_bands
where "group" = '${inputs.group.value}' and year = ${inputs.stay_year.value}
order by band_order
```

```sql stay_years
select make_date(cast(year as integer), 1, 1) as year,
       median_days as "Median",
       p75_days as "3 in 4 left within",
       p90_days as "9 in 10 left within"
from austin.stay_summary
where "group" = '${inputs.group.value}' and year between 2015 and 2024
order by year
```

```sql stay_now
select * from austin.stay_summary where "group" = '${inputs.group.value}' and year = ${inputs.stay_year.value}
```

<Grid cols=3>
  <BigValue data={stay_now} value=median_days title="Median stay, days" fmt=num0/>
  <BigValue data={stay_now} value=p90_days title="9 in 10 left within, days" fmt=num0/>
  <BigValue data={stay_now} value=stays title="Stays that ended" fmt=num0/>
</Grid>

<Grid cols=2>
  <BarChart data={bands} x=band y=share sort=false swapXY=true yFmt=pct0 chartAreaHeight=260 title="Length of completed stays" subtitle="{inputs.group.label}, left in {inputs.stay_year.label}" fillColor="#2b5c8a"/>
  <LineChart data={stay_years} x=year y={["Median", "3 in 4 left within", "9 in 10 left within"]} xFmt=yyyy yFmt=num0 markers=true chartAreaHeight=260 title="Stay length over the years, in days" subtitle="{inputs.group.label}, by year of leaving"/>
</Grid>

<p class="note">These are completed stays, counted in the year the animal left, from the day it arrived to the day it left. Most stays are short and a few are very long, so the median is much lower than the average. The forecast does not use these numbers directly: it estimates the chance of leaving at each length of stay, counting animals still in care as "has not left yet", so unfinished stays are used without guessing how they end. The <a href="/scenarios">scenario page</a> shows that estimate.</p>
