"""Choose the forecast method using records up to the end of 2019 only.

Run: uv run python -m shelter_flow.choose

Starts with the simplest version and adds one thing at a time. A step is kept if it
takes at least 2 points off the score. The score is the average error as a percent of
the "same as today" error, averaged over dogs, cats and all animals at 2, 4 and 8 weeks.
"""

from pathlib import Path

import numpy as np
import pandas as pd

from shelter_flow.forecast import (GROUPS, HORIZONS, YEAR, day_number, expected_in_care, forecast,
                                   hide_after, in_care, known_stays, pick)
from shelter_flow.load import load_events
from shelter_flow.match import START_DAYS

CHOOSE = Path("data/processed/choose.csv")
LAST_CHOOSING_DAY = day_number("2019-12-31")
STEP = 14  # days between replayed dates

SIMPLEST = dict(split=None, recent=28, years=0)
SEASON = dict(split=None, recent=28, years=3)
EIGHT_WEEKS = dict(split=None, recent=56, years=3)
SPECIES = dict(split=["species"], recent=56, years=3)
CHOSEN = {}  # the defaults of expected_in_care
TRIED = {
    "Simplest: one leaving rate from the past year, arrivals like the past 4 weeks": SIMPLEST,
    "+ arrivals follow the season of the past 3 years": SEASON,
    "+ recent arrivals averaged over 8 weeks, not 4": EIGHT_WEEKS,
    "+ each species on its own": SPECIES,
    "+ very young animals on their own (the chosen method)": CHOSEN,
    "Chosen, but season from last year only": dict(years=1),
    "Chosen, but leaving rate from the past 13 weeks": dict(window=91),
    "Chosen, but leaving rate from the past 2 years": dict(window=730),
    "Chosen, plus leaving rate follows last year's season": dict(season=True),
    "Chosen, plus half-year leaving rate that follows last year's season": dict(window=182, season=True),
    "Chosen, plus intake type on its own": dict(split=["species", "very_young", "intake_type"]),
}


def guesses(stays, day):
    """The simple guesses a forecast has to beat, at each horizon."""
    today = in_care(stays, day)
    last_year = np.array([in_care(stays, day + ahead - YEAR) for ahead in HORIZONS])
    return {
        "Same as today": np.full(len(HORIZONS), today),
        "Same as this time last year": last_year,
        "Today plus last year's change": today + last_year - in_care(stays, day - YEAR),
    }


def replay_days(first_day, last_day):
    """Every second week, once there is a year of good counts to look back on."""
    return range(first_day + START_DAYS + YEAR, last_day - min(HORIZONS) + 1, STEP)


def result_rows(day, group, predictions, truth, last_day):
    """One line per method and horizon. Targets after last_day have no known answer."""
    return [{"made_on": day, "target": day + ahead, "group": group, "ahead": ahead, "method": method,
             "predicted": values[i], "actual": in_care(truth, day + ahead)}
            for method, values in predictions.items()
            for i, ahead in enumerate(HORIZONS) if day + ahead <= last_day]


def with_range(stays, day, first_day):
    middle, low, high = forecast(stays, day, first_day)
    return {"Forecast": middle, "low": low, "high": high}


def average_error(results):
    """Average miss in animals: one row per method, one column per group and horizon."""
    miss = (results["predicted"] - results["actual"]).abs()
    keys = [results[name] for name in ["method", "group", "ahead"]]
    return miss.groupby(keys, sort=False).mean().unstack(["group", "ahead"])


def score(errors):
    return 100 * (errors / errors.loc["Same as today"]).mean(axis=1)


def main():
    events = load_events()
    first_day = day_number(events["time"].min())
    truth = known_stays(events, LAST_CHOOSING_DAY)  # nothing from 2020 on is in here
    rows = []
    for day in replay_days(first_day, LAST_CHOOSING_DAY):
        known = hide_after(truth, day)
        for group, species in GROUPS.items():
            stays = pick(known, species)
            predictions = guesses(stays, day) | with_range(stays, day, first_day)
            predictions |= {name: expected_in_care(stays, day, first_day, **settings)
                            for name, settings in TRIED.items()}
            rows += result_rows(day, group, predictions, pick(truth, species), LAST_CHOOSING_DAY)
    results = pd.DataFrame(rows)
    results.to_csv(CHOOSE, index=False)
    errors = average_error(results[~results["method"].isin(["low", "high"])])
    print(errors.round(0).astype(int).to_string())
    print(score(errors).round(1).to_string())


if __name__ == "__main__":
    main()
