"""Forecast animals in care 2, 4 and 8 weeks ahead.

Run: uv run python -m shelter_flow.forecast              (from the last full day of data)
     uv run python -m shelter_flow.forecast 2024-06-30   (as if standing on that day)

The idea, one day at a time: everyone here gets a day older, some leave, new ones arrive.
Days are whole numbers (days since 1970) so they are easy to subtract.
"""

import sys

import numpy as np
import pandas as pd

from shelter_flow.load import load_events
from shelter_flow.match import START_DAYS, match
from shelter_flow.report import IN_CARE

HORIZONS = [14, 28, 56]   # days ahead
YEAR = 364                # 52 whole weeks, so a Sunday is compared with a Sunday
RANGE_YEARS = 3           # the 80% range comes from this many years of past misses
NOT_YET = 10**6           # "left" day for an animal that is still in care
OLDEST = 180              # animals here this long or longer share one leaving rate
VERY_YOUNG = r"day|week|^1 month$"  # age at arrival: under two months
GROUPS = {"Dogs": ["Dog"], "Cats": ["Cat"], "All animals": None}


def day_number(time):
    return (pd.Timestamp(time).normalize() - pd.Timestamp(0)).days


def to_stays(visits, intake_ages):
    """One line per stay, with the arrival and leaving days as whole numbers."""
    visits = visits[visits["category"].isin(IN_CARE)]
    days = lambda times: (times.dt.normalize() - pd.Timestamp(0)).dt.days
    return pd.DataFrame({
        "species": visits["species"],
        "intake_type": visits["intake_type"],
        "very_young": visits["intake_row"].map(intake_ages).str.contains(VERY_YOUNG),
        "arrived": days(visits["intake_time"]).astype(int),
        "left": days(visits["outcome_time"]).fillna(NOT_YET).astype(int),
    }).reset_index(drop=True)


def known_stays(events, day):
    """Throw away every record after this day, then match what is left."""
    known = events[events["time"] < pd.Timestamp(day + 1, unit="D")]
    intakes = known[known["kind"] == "intake"]
    return to_stays(match(known), intakes.set_index("row")["age"])


def hide_after(stays, day):
    """The stays as they looked on an earlier day: later arrivals gone, later leavers still here."""
    stays = stays[stays["arrived"] <= day]
    return stays.assign(left=stays["left"].where(stays["left"] <= day, NOT_YET))


def pick(stays, species):
    return stays if species is None else stays[stays["species"].isin(species)]


def in_care(stays, day):
    """Animals in care at the end of the day."""
    return int(((stays["arrived"] <= day) & (stays["left"] > day)).sum())


def leaving_counts(stays, first, last):
    """For each length of stay: animals that could have left, and animals that did, between two days.

    An animal still in care counts in "could have left" for every day it has been here,
    and never in "did". That is how an unfinished stay is used without guessing its end.
    """
    stays = stays[(stays["left"] >= first) & (stays["arrived"] <= last)]
    arrived, left = stays["arrived"].to_numpy(), stays["left"].to_numpy()
    youngest = np.maximum(first - arrived, 0)       # days here when we start watching
    oldest = np.minimum(left, last) - arrived       # days here when we stop watching
    size = max(OLDEST, oldest.max(initial=0)) + 2
    could = np.cumsum(np.bincount(youngest, minlength=size) - np.bincount(oldest + 1, minlength=size))
    did = np.bincount(oldest[left <= last], minlength=size)
    # Very long stays are rare, so everything from OLDEST up is one pool.
    pool = lambda counts: np.append(counts[:OLDEST], counts[OLDEST:].sum())
    return pool(could), pool(did)


def leaving_rate(stays, day, window, season=False):
    """Chance of leaving today, for an animal that has been here 0, 1, 2, ... days."""
    could, did = leaving_counts(stays, day - window + 1, day)
    if season:  # also learn from the coming 8 weeks, as they went last year
        more_could, more_did = leaving_counts(stays, day - YEAR + 1, day - YEAR + max(HORIZONS))
        could, did = could + more_could, did + more_did
    return did / np.maximum(could, 1)


def expected_arrivals(stays, day, first_day, recent, years):
    """Arrivals per day for each coming day: the recent average, moved up or down by
    what happened next at this time of year in the past (years=0 skips that)."""
    per_day = np.bincount(stays["arrived"] - first_day, minlength=day - first_day + 1)
    total = lambda first, last: per_day[first - first_day:last - first_day + 1].sum()
    coming = np.full(max(HORIZONS), total(day - recent + 1, day) / recent)
    past = [day - YEAR * y for y in range(1, years + 1) if day - YEAR * y - recent + 1 >= first_day]
    before = sum(total(then - recent + 1, then) for then in past) / recent
    if before == 0:
        return coming
    # 29 days around each coming date, so one busy day does not matter.
    after = [sum(total(then + ahead - 14, then + ahead + 14) for then in past) / 29
             for ahead in range(1, len(coming) + 1)]
    return coming * np.array(after) / before


def walk_forward(here, leave, arrivals):
    """Expected animals in care at the end of each coming day.

    here[n] is how many animals have been here n days; leave[n] is their chance of leaving.
    """
    totals = []
    for new in arrivals:
        older = np.append(0.0, here[:-1])  # everyone gets a day older; 0.0 keeps fractions
        older[-1] += here[-1]            # the last group only grows older together
        older[0] = new
        here = older * (1 - leave)
        totals.append(here.sum())
    return np.array(totals)


def expected_in_care(stays, day, first_day, split=("species", "very_young"),
                     window=365, season=False, recent=56, years=3):
    """Expected animals in care at each horizon. `stays` must hold only what was known by `day`.

    The defaults are the chosen method. choose.py shows what else was tried.
    """
    parts = [part for _, part in stays.groupby(list(split))] if split else [stays]
    result = np.zeros(len(HORIZONS))
    for part in parts:
        present = part[part["left"] > day]
        here = np.bincount(np.minimum(day - present["arrived"], OLDEST), minlength=OLDEST + 1)
        leave = leaving_rate(part, day, window, season)
        arrivals = expected_arrivals(part, day, first_day, recent, years)
        result += walk_forward(here, leave, arrivals)[np.array(HORIZONS) - 1]
    return result


def usual_miss(stays, day, first_day):
    """How far off this method would have been lately, as a share of the forecast.

    Repeats the forecast every 4 weeks over the past 3 years, using only what was known
    by `day`, and returns the distance that 8 in 10 of those forecasts stayed within.
    """
    misses = [[] for _ in HORIZONS]
    earliest = max(first_day + START_DAYS, day - RANGE_YEARS * YEAR)
    for past in range(day - min(HORIZONS), earliest - 1, -28):
        expected = expected_in_care(hide_after(stays, past), past, first_day)
        for i, ahead in enumerate(HORIZONS):
            if past + ahead <= day:
                misses[i].append(abs(in_care(stays, past + ahead) / expected[i] - 1))
    return np.array([np.quantile(miss, 0.8) for miss in misses])


def forecast(stays, day, first_day):
    """Middle value and 80% range for each horizon, as three rows: middle, low, high."""
    middle = expected_in_care(stays, day, first_day)
    miss = usual_miss(stays, day, first_day)
    return np.array([middle, middle * (1 - miss), middle * (1 + miss)])


def main():
    events = load_events()
    # The data stops partway through its last day, so the last full day is the one before.
    last_full_day = day_number(events["time"].max()) - 1
    first_day = day_number(events["time"].min())
    day = day_number(sys.argv[1]) if len(sys.argv) > 1 else last_full_day
    if not first_day + START_DAYS + YEAR <= day <= last_full_day:
        sys.exit("Pick a day from {:%Y-%m-%d} to {:%Y-%m-%d}".format(
            pd.Timestamp(first_day + START_DAYS + YEAR, unit="D"), pd.Timestamp(last_full_day, unit="D")))
    known = known_stays(events, day)
    print(f"Animals in care, including fosters. Not a kennel count. Forecast made at the end of "
          f"{pd.Timestamp(day, unit='D'):%Y-%m-%d}.\n"
          "In testing, today's count was a better guess for dogs, and 8 weeks was no better than\n"
          "last year's count for cats and all animals. See docs/forecast.md.")
    for name, species in GROUPS.items():
        stays = pick(known, species)
        print(f"\n{name}: {in_care(stays, day):,} today")
        for ahead, middle, low, high in zip(HORIZONS, *forecast(stays, day, first_day)):
            print(f"  {pd.Timestamp(day + ahead, unit='D'):%Y-%m-%d} ({ahead // 7} weeks): "
                  f"{middle:,.0f}, 80% range {low:,.0f} to {high:,.0f}")


if __name__ == "__main__":
    main()
