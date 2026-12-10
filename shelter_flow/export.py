"""Write the small, frozen tables the dashboard reads, and every quotable number.

Run: uv run python -m shelter_flow.export   (after match, choose and replay)

Writes:
    results/results.json        every number the README, start-here page and model card quote
    dashboard/sources/austin/   the tables the dashboard reads: counts only, no animal IDs or names

Nothing here changes the forecast. The scenario tables are the forecast's own parts on the last
full day of data, so the dashboard can rerun the walk forward in the browser.
"""

import json
from pathlib import Path

import numpy as np
import pandas as pd

from shelter_flow.choose import CHOOSE, LAST_CHOOSING_DAY, STEP, TRIED, average_error, score
from shelter_flow.download import RAW
from shelter_flow.forecast import (GROUPS, HORIZONS, OLDEST, RANGE_YEARS, YEAR, day_number,
                                   expected_arrivals, forecast, known_stays, leaving_rate, pick,
                                   walk_forward)
from shelter_flow.load import load_events
from shelter_flow.match import CATEGORIES, OPEN_DAYS, START_DAYS, VISITS, count_rows
from shelter_flow.replay import REPLAY
from shelter_flow.report import IN_CARE, daily_in_care

RESULTS = Path("results/results.json")
DASHBOARD = Path("dashboard/sources/austin")

GUESSES = ["Same as today", "Same as this time last year", "Today plus last year's change"]
METHODS = ["Forecast", *GUESSES]
COLUMNS = {"Forecast": "forecast", "low": "low", "high": "high", "Same as today": "same_as_today",
           "Same as this time last year": "same_as_last_year",
           "Today plus last year's change": "today_plus_change"}
PERIODS = {
    "test": "Test: 2021 to May 2025",
    "test_2022": "Test without 2021: 2022 to May 2025",
    "covid": "2020 (COVID)",
    "choosing": "Used to choose the method: 2015 to 2019",
}
STAY_BINS = [(0, 0, "Same day"), (1, 3, "1 to 3 days"), (4, 7, "4 to 7 days"), (8, 14, "1 to 2 weeks"),
             (15, 30, "2 weeks to 1 month"), (31, 60, "1 to 2 months"), (61, 90, "2 to 3 months"),
             (91, 180, "3 to 6 months"), (181, 10**6, "Over 6 months")]


def to_date(days):
    return pd.to_datetime(days, unit="D")


# Forecast results -----------------------------------------------------------------------------

def wide_forecasts(path, period_of):
    """One line per forecast: every method's prediction for the same date, group and horizon."""
    results = pd.read_csv(path)
    results = results[results["method"].isin(COLUMNS)]
    table = results.pivot(index=["made_on", "target", "group", "ahead", "actual"],
                          columns="method", values="predicted").reset_index()
    table = table.rename(columns=COLUMNS)
    table["year"] = to_date(table["target"]).dt.year
    table["period"] = table["year"].map(period_of)
    return table


def all_forecasts():
    """The choosing years and the held-back years together, each forecast once."""
    chosen_on = wide_forecasts(CHOOSE, lambda year: "choosing")
    held_back = wide_forecasts(REPLAY, lambda year: "covid" if year == 2020 else "test")
    table = pd.concat([chosen_on, held_back], ignore_index=True)
    table["in_range"] = table["actual"].between(table["low"], table["high"])
    return table.sort_values(["made_on", "group", "ahead"], ignore_index=True)


def period_rows(table, period):
    if period == "test_2022":
        return table[(table["period"] == "test") & (table["year"] >= 2022)]
    return table[table["period"] == period]


def misses(rows):
    """Average miss in animals for each method."""
    return {method: float((rows[COLUMNS[method]] - rows["actual"]).abs().mean()) for method in METHODS}


def scores(table):
    """Average miss per period, group and horizon, plus how often the truth was in the 80% range."""
    out = {}
    for period in PERIODS:
        rows = period_rows(table, period)
        out[period] = {
            group: {str(ahead // 7): misses(part) | {
                "in_range": float(part["in_range"].mean()),
                "dates": int(part["made_on"].nunique()),
                "closer_than_today": float(((part["forecast"] - part["actual"]).abs()
                                            < (part["same_as_today"] - part["actual"]).abs()).mean()),
                "worst_miss": float((part["forecast"] - part["actual"]).abs().max()),
                "average_in_care": float(part["actual"].mean()),
            } for ahead, part in rows[rows["group"] == group].groupby("ahead")}
            for group in GROUPS}
    return out


def by_year(table):
    """Average miss per year of the target date, from 2020 on."""
    rows = table[table["period"] != "choosing"]
    return {str(year): {group: {str(ahead // 7): misses(part) | {"in_range": float(part["in_range"].mean())}
                                for ahead, part in year_rows[year_rows["group"] == group].groupby("ahead")}
                        for group in GROUPS}
            for year, year_rows in rows.groupby("year")}


def verdicts(score_table, years):
    """Does the forecast beat the best simple guess? Read from the scores, never typed.

    yes: smaller average miss than every simple guess, 2021 to May 2025 and also from 2022 on.
    not proven: smaller from 2021, but not from 2022 on (2021's guesses were copying 2020).
    no: a simple guess had the smaller average miss.
    The "years closest" count is a second reading added after the scores were seen.
    """
    out = {}
    for group in GROUPS:
        out[group] = {}
        for weeks in [str(ahead // 7) for ahead in HORIZONS]:
            test, later = score_table["test"][group][weeks], score_table["test_2022"][group][weeks]
            best = min(GUESSES, key=lambda name: test[name])
            wins = test["Forecast"] < test[best]
            wins_later = later["Forecast"] < min(later[name] for name in GUESSES)
            verdict = "yes" if wins and wins_later else "not proven" if wins else "no"
            test_years = [year for year in years if int(year) > 2020]
            closest = sum(min(METHODS, key=lambda m: years[year][group][weeks][m]) == "Forecast"
                          for year in test_years)
            out[group][weeks] = {
                "verdict": verdict,
                "forecast_miss": test["Forecast"],
                "best_guess": best,
                "best_guess_miss": test[best],
                "winner_from_2022": min(METHODS, key=lambda name: later[name]),
                "years_closest": int(closest),
                "years": len(test_years),
            }
    return out


def failure_modes(table):
    """Where the forecast went wrong, as numbers the model card quotes."""
    test = table[table["period"] == "test"]
    dogs = test[(test["group"] == "Dogs") & (test["ahead"] == 56)]
    lean = (dogs["actual"] - dogs["forecast"]).groupby(dogs["year"]).mean()
    cats = test[(test["group"] == "Cats") & (test["ahead"] == 56)]
    summer = cats[to_date(cats["target"]).dt.month.isin([7, 8, 9])]
    held_back = pd.read_csv(REPLAY)
    hindsight = held_back.pivot_table(index=["made_on", "group", "ahead"], columns="method", values="predicted")
    leak = (hindsight["Matched with hindsight"] - hindsight["Forecast"]).abs()
    return {
        "dogs_8_weeks_low_by": {str(year): float(value) for year, value in lean.items()},
        "cats_8_weeks_summer_high_by": float((summer["forecast"] - summer["actual"]).mean()),
        "hindsight_matching_moves_forecast_average": float(leak.mean()),
        "hindsight_matching_moves_forecast_most": float(leak.max()),
    }


def tried_scores():
    results = pd.read_csv(CHOOSE)
    table = score(average_error(results[~results["method"].isin(["low", "high"])]))
    return {name: float(table[name]) for name in [*GUESSES, *TRIED]}


# History --------------------------------------------------------------------------------------

def daily_by_group(visits, first, last):
    days = pd.date_range(first, last, name="date")
    frames = []
    for group, species in GROUPS.items():
        part = visits if species is None else visits[visits["species"].isin(species)]
        count = daily_in_care(part, last).reindex(days).ffill().fillna(0).astype(int)
        frames.append(pd.DataFrame({"date": days, "group": group, "in_care": count.to_numpy()}))
    daily = pd.concat(frames, ignore_index=True)
    daily["start_up"] = daily["date"] < first + pd.Timedelta(days=START_DAYS)
    return daily


def monthly_flows(visits, last):
    """Arrivals and departures per calendar month for the visits counted as in care."""
    visits = visits[visits["category"].isin(IN_CARE)]
    frames = []
    for group, species in GROUPS.items():
        part = visits if species is None else visits[visits["species"].isin(species)]
        arrivals = part["intake_time"].dt.to_period("M").value_counts()
        departures = part["outcome_time"].dropna().dt.to_period("M").value_counts()
        months = pd.period_range(arrivals.index.min(), last.to_period("M"), freq="M")
        frames.append(pd.DataFrame({
            "month": months.to_timestamp(), "group": group,
            "arrivals": arrivals.reindex(months, fill_value=0).to_numpy(),
            "departures": departures.reindex(months, fill_value=0).to_numpy(),
        }))
    flows = pd.concat(frames, ignore_index=True)
    flows["days"] = flows["month"].dt.days_in_month
    flows.loc[flows["month"] == last.to_period("M").to_timestamp(), "days"] = last.day
    flows["full_month"] = flows["days"] == flows["month"].dt.days_in_month
    return flows


def flows_by_type(visits):
    """Arrivals by intake type and departures by outcome type, per year. Counts only."""
    visits = visits[visits["category"].isin(IN_CARE)]
    frames = []
    for group, species in GROUPS.items():
        part = visits if species is None else visits[visits["species"].isin(species)]
        for direction, time, kind in [("Arrivals", "intake_time", "intake_type"),
                                      ("Departures", "outcome_time", "outcome_type")]:
            rows = part.dropna(subset=[time])
            counts = (rows.assign(year=rows[time].dt.year, type=rows[kind].fillna("").replace("", "Not recorded"))
                      .groupby(["year", "type"]).size().rename("count").reset_index())
            frames.append(counts.assign(group=group, direction=direction))
    return pd.concat(frames, ignore_index=True)[["year", "group", "direction", "type", "count"]]


def stay_lengths(visits):
    """Completed stays, by the year the animal left: counts per length band, and percentiles."""
    stays = visits[visits["category"].isin(["matched", "matched_same_day"])]
    stays = stays.assign(days=(stays["outcome_time"].dt.normalize() - stays["intake_time"].dt.normalize()).dt.days,
                         year=stays["outcome_time"].dt.year)
    stays = stays[stays["year"] >= 2015]  # earlier departures miss the long stays already in care
    bins, summary = [], []
    for group, species in GROUPS.items():
        part = stays if species is None else stays[stays["species"].isin(species)]
        for year, rows in part.groupby("year"):
            days = rows["days"].clip(lower=0)
            for order, (low, high, label) in enumerate(STAY_BINS):
                bins.append({"group": group, "year": year, "band_order": order, "band": label,
                             "stays": int(days.between(low, high).sum())})
            summary.append({"group": group, "year": year, "stays": len(days),
                            "median_days": float(days.median()), "p75_days": float(days.quantile(0.75)),
                            "p90_days": float(days.quantile(0.9)), "mean_days": float(days.mean())})
    return pd.DataFrame(bins), pd.DataFrame(summary)


# Scenario parts -------------------------------------------------------------------------------

def model_parts(events, day, first_day):
    """The chosen forecast taken apart, on one day: who is here, how fast they leave, who arrives.

    The forecast for a group is the sum of its parts. The dashboard reruns the walk forward
    from these with the arrivals and leaving rates scaled, which is what a scenario is.
    """
    known = known_stays(events, day)
    parts, arrivals, paths = [], [], []
    for (species, very_young), part in known.groupby(["species", "very_young"]):
        present = part[part["left"] > day]
        here = np.bincount(np.minimum(day - present["arrived"], OLDEST), minlength=OLDEST + 1)
        leave = leaving_rate(part, day, 365)
        coming = expected_arrivals(part, day, first_day, 56, 3)
        name = f"{species}, {'under 2 months' if very_young else '2 months or older'} at arrival"
        parts += [{"part": name, "species": species, "very_young": bool(very_young), "days_here": age,
                   "here": int(here[age]), "leave_rate": float(leave[age])} for age in range(OLDEST + 1)]
        arrivals += [{"part": name, "species": species, "day_ahead": ahead + 1, "arrivals": float(value)}
                     for ahead, value in enumerate(coming)]
        paths.append((species, walk_forward(here, leave, coming)))
    baseline = []
    for group, species in GROUPS.items():
        total = sum(path for kind, path in paths if species is None or kind in species)
        middle, low, high = forecast(pick(known, species), day, first_day)
        for ahead in range(1, max(HORIZONS) + 1):
            row = {"group": group, "day_ahead": ahead, "date": to_date(day + ahead), "forecast": float(total[ahead - 1])}
            if ahead in HORIZONS:
                i = HORIZONS.index(ahead)
                if not np.isclose(middle[i], total[ahead - 1]):
                    raise ValueError("the parts do not add up to the forecast")
                row |= {"low": float(low[i]), "high": float(high[i])}
            baseline.append(row)
    return pd.DataFrame(parts), pd.DataFrame(arrivals), pd.DataFrame(baseline)


# Everything together --------------------------------------------------------------------------

def facts_row(results):
    """One row of the plain facts the dashboard quotes in its text."""
    data, matching = results["data"], results["matching"]
    return pd.DataFrame([{
        "first_record": data["first_record"], "last_record": data["last_record"],
        "last_full_day": data["last_full_day"], "downloaded": data["downloaded"],
        "intake_rows": data["intakes"]["rows"], "outcome_rows": data["outcomes"]["rows"],
        "paired": matching["paired"], "paired_share": matching["paired_share"],
        "start_up_days": data["start_up_days"], "test_dates": results["forecast"]["test_dates"],
        "choosing_cutoff": results["forecast"]["choosing_cutoff"],
        "range_coverage": results["coverage"]["test"],
        "range_coverage_2020": results["coverage"]["covid"],
        "scenario_day": results["scenario"]["day"],
    }])


def write_csv(table, name, float_format="%.4f"):
    """The model parts keep full precision, so the dashboard's scenario reproduces the forecast exactly."""
    DASHBOARD.mkdir(parents=True, exist_ok=True)
    table.to_csv(DASHBOARD / f"{name}.csv", index=False, float_format=float_format, date_format="%Y-%m-%d")


def main():
    events = load_events()
    visits = pd.read_csv(VISITS, parse_dates=["intake_time", "outcome_time"])
    manifest = json.loads((RAW / "manifest.json").read_text())
    start, end = events["time"].min(), events["time"].max()
    first_day, last_full_day = day_number(start), day_number(end) - 1
    last = to_date(last_full_day)

    table = all_forecasts()
    score_table = scores(table)
    years = by_year(table)
    counts = count_rows(visits)
    paired = int(visits.dropna(subset=["intake_row", "outcome_row"]).shape[0])
    daily = daily_by_group(visits, start.normalize(), last)
    settled = daily[~daily["start_up"]]
    parts, arrivals, baseline = model_parts(events, last_full_day, first_day)
    bins, summary = stay_lengths(visits)

    results = {
        "data": {
            "source": "Austin Animal Center intakes and outcomes, City of Austin open data portal",
            "first_record": f"{start:%Y-%m-%d}", "last_record": f"{end:%Y-%m-%d}",
            "last_full_day": f"{last:%Y-%m-%d}",
            "downloaded": manifest["intakes"]["downloaded_at"][:10],
            "intakes": manifest["intakes"], "outcomes": manifest["outcomes"],
            "start_up_days": START_DAYS, "open_years": OPEN_DAYS // 365,
        },
        "matching": {
            "categories": {name: {"description": text, "intake_rows": int(counts.loc[name, "intake_row"]),
                                  "outcome_rows": int(counts.loc[name, "outcome_row"])}
                           for name, text in CATEGORIES.items()},
            "paired": paired,
            "paired_share": paired / int(counts["intake_row"].sum()),
        },
        "in_care": {group: {
            "last_day": int(rows["in_care"].iloc[-1]),
            "low": int(rows["in_care"].min()), "low_day": f"{rows.loc[rows['in_care'].idxmin(), 'date']:%Y-%m-%d}",
            "high": int(rows["in_care"].max()), "high_day": f"{rows.loc[rows['in_care'].idxmax(), 'date']:%Y-%m-%d}",
            "high_since_2021": int(rows.loc[rows["date"].dt.year >= 2021, "in_care"].max()),
        } for group, rows in settled.groupby("group")},
        "forecast": {
            "horizons_days": HORIZONS, "choosing_cutoff": f"{to_date(LAST_CHOOSING_DAY):%Y-%m-%d}",
            "step_days": STEP, "range_years": RANGE_YEARS, "year_days": YEAR, "oldest_days": OLDEST,
            "test_dates": int(period_rows(table, "test")["target"].nunique()),
            "choosing_dates": int(period_rows(table, "choosing")["made_on"].nunique()),
            "first_forecast": f"{to_date(table['made_on'].min()):%Y-%m-%d}",
            "last_forecast": f"{to_date(table['made_on'].max()):%Y-%m-%d}",
        },
        "periods": PERIODS,
        "scores": score_table,
        "coverage": {period: float(period_rows(table, period)["in_range"].mean()) for period in PERIODS},
        "failure_modes": failure_modes(table),
        "by_year": years,
        "verdicts": verdicts(score_table, years),
        "tried": tried_scores(),
        "stays": {group: {"stays": int(rows["stays"].sum()),
                          "median_2024": float(rows.loc[rows["year"] == 2024, "median_days"].iloc[0])}
                  for group, rows in summary.groupby("group")},
        "scenario": {"day": f"{last:%Y-%m-%d}", "parts": int(parts["part"].nunique()),
                     "forecast": {group: {str(ahead // 7): float(baseline.loc[(baseline["group"] == group)
                                                                              & (baseline["day_ahead"] == ahead), "forecast"].iloc[0])
                                          for ahead in HORIZONS} for group in GROUPS}},
    }
    RESULTS.parent.mkdir(exist_ok=True)
    RESULTS.write_text(json.dumps(results, indent=2) + "\n")

    write_csv(facts_row(results), "facts")
    write_csv(daily, "daily_in_care")
    write_csv(monthly_flows(visits, last), "monthly_flows")
    write_csv(flows_by_type(visits), "flows_by_type")
    write_csv(bins, "stay_bands")
    write_csv(summary, "stay_summary")
    forecasts = table.assign(made_on=to_date(table["made_on"]), target=to_date(table["target"]),
                             weeks=table["ahead"] // 7, period_name=table["period"].map(PERIODS))
    write_csv(forecasts.drop(columns="ahead"), "forecasts")
    write_csv(pd.DataFrame([{"order": i, "version": name, "score": value, "chosen": "chosen method" in name}
                            for i, (name, value) in enumerate(results["tried"].items())]), "tried_methods")
    write_csv(pd.DataFrame([{"group": group, "weeks": int(weeks), **verdict}
                            for group, rows in results["verdicts"].items() for weeks, verdict in rows.items()]),
              "verdicts")
    write_csv(pd.DataFrame([{"category": name, **values} for name, values in results["matching"]["categories"].items()]),
              "matching")
    write_csv(parts, "model_parts", "%.12g")
    write_csv(arrivals, "model_arrivals", "%.12g")
    write_csv(baseline, "model_baseline", "%.12g")
    print("Wrote", RESULTS, "and", DASHBOARD)


if __name__ == "__main__":
    main()
