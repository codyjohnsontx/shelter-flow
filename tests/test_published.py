"""The committed results, the generated pages and the dashboard's tables all agree. No download needed.

Every number in README.md, docs/start-here.md, docs/model-card.md and docs/forecast.md is written
from results/. These tests rebuild those pages from the committed results and check they are
unchanged, and check the dashboard's tables give the same scores.
"""

import json
from pathlib import Path

import pandas as pd
import pytest

from shelter_flow import export, forecast_report, publish

ROOT = Path(__file__).parent.parent
RESULTS = json.loads((ROOT / "results/results.json").read_text())
BEFORE = json.loads((ROOT / "results/before-arrival-fix.json").read_text())
TABLES = ROOT / "dashboard/sources/austin"


@pytest.fixture
def in_root(monkeypatch):
    monkeypatch.chdir(ROOT)


def test_readme_start_here_and_model_card_are_written_from_the_results(in_root):
    for path, text in publish.render(RESULTS, BEFORE).items():
        assert path.read_text() == text, f"{path} is out of date: run uv run python -m shelter_flow.publish"


def test_forecast_page_is_written_from_the_results(in_root, tmp_path, monkeypatch):
    monkeypatch.setattr(forecast_report, "DOCS", tmp_path)
    forecast_report.main()
    assert (tmp_path / "forecast.md").read_text() == (ROOT / "docs/forecast.md").read_text()


def test_the_dashboard_scores_equal_the_results():
    table = pd.read_csv(TABLES / "forecasts.csv")
    columns = {"Forecast": "forecast", "Same as today": "same_as_today",
               "Same as this time last year": "same_as_last_year",
               "Today plus last year's change": "today_plus_change"}
    for period in RESULTS["periods"]:
        rows = table[(table["period"] == "test") & (table["year"] >= 2022)] if period == "test_2022" \
            else table[table["period"] == period]
        for (group, weeks), part in rows.groupby(["group", "weeks"]):
            expected = RESULTS["scores"][period][group][str(weeks)]
            for method, column in columns.items():
                miss = (part[column] - part["actual"]).abs().mean()
                assert round(miss, 1) == round(expected[method], 1), (period, group, weeks, method)


def test_the_dashboard_verdicts_equal_the_results():
    verdicts = pd.read_csv(TABLES / "verdicts.csv")
    for row in verdicts.itertuples():
        assert row.verdict == RESULTS["verdicts"][row.group][str(row.weeks)]["verdict"]


def test_the_scenario_parts_add_up_to_the_forecast():
    baseline = pd.read_csv(TABLES / "model_baseline.csv")
    for group, rows in RESULTS["scenario"]["forecast"].items():
        for weeks, value in rows.items():
            row = baseline[(baseline["group"] == group) & (baseline["day_ahead"] == int(weeks) * 7)]
            assert row["forecast"].iloc[0] == pytest.approx(value)
            assert row["low"].iloc[0] < value < row["high"].iloc[0]


def test_the_words_in_the_pages_match_the_results():
    """The prose says where the forecast wins. If the results ever change, this fails first."""
    verdicts = {group: {weeks: v["verdict"] for weeks, v in rows.items()} for group, rows in RESULTS["verdicts"].items()}
    assert verdicts == {
        "Dogs": {"2": "no", "4": "no", "8": "no"},
        "Cats": {"2": "yes", "4": "yes", "8": "no"},
        "All animals": {"2": "yes", "4": "not proven", "8": "no"},
    }
    for group in ["Cats", "All animals"]:
        assert RESULTS["verdicts"][group]["8"]["best_guess"] == "Same as this time last year"
    for weeks in ["2", "4", "8"]:
        assert RESULTS["verdicts"]["Dogs"][weeks]["best_guess"] == "Same as today"
    covid = RESULTS["scores"]["covid"]
    assert all(min(export.METHODS, key=lambda m: covid[g][w][m]) == "Same as today" for g in covid for w in covid[g])
    # The model card says two variants scored lower than the chosen one but missed the 2-point rule.
    chosen = RESULTS["tried"]["+ very young animals on their own (the chosen method)"]
    lower = [score for score in RESULTS["tried"].values() if score < chosen]
    assert len(lower) == 2 and all(chosen - score < 2 for score in lower)
    # The model card says the arrival fix made cats at 2 weeks slightly worse, not better.
    assert RESULTS["scores"]["test"]["Cats"]["2"]["Forecast"] > BEFORE["scores"]["test"]["Cats"]["2"]["Forecast"]


def make_scores(forecast, today, last_year, change, later_forecast, later_best):
    """Scores for one group and horizon, from 2021 and from 2022, in the shape export writes."""
    test = {"Forecast": forecast, "Same as today": today, "Same as this time last year": last_year,
            "Today plus last year's change": change}
    later = {"Forecast": later_forecast, "Same as today": later_best, "Same as this time last year": 999,
             "Today plus last year's change": 999}
    years = {str(year): {"Dogs": {"2": dict(test)}} for year in range(2021, 2026)}
    return {"test": {"Dogs": {"2": test}}, "test_2022": {"Dogs": {"2": later}}}, years


@pytest.mark.parametrize("scores, verdict", [
    ((10, 12, 20, 15, 10, 12), "yes"),          # wins from 2021 and from 2022
    ((10, 12, 20, 15, 13, 12), "not proven"),   # wins from 2021 only
    ((13, 12, 20, 15, 10, 12), "no"),           # "same as today" closer from 2021
])
def test_the_verdict_rules(monkeypatch, scores, verdict):
    monkeypatch.setattr(export, "GROUPS", {"Dogs": ["Dog"]})
    monkeypatch.setattr(export, "HORIZONS", [14])
    score_table, years = make_scores(*scores)
    result = export.verdicts(score_table, years)["Dogs"]["2"]
    assert result["verdict"] == verdict
    assert result["best_guess"] == "Same as today"
    assert result["years"] == 5


def test_a_forecast_that_loses_is_reported_as_losing(monkeypatch):
    """No rounding or rule lets a smaller simple-guess miss read as a forecast win."""
    monkeypatch.setattr(export, "GROUPS", {"Dogs": ["Dog"]})
    monkeypatch.setattr(export, "HORIZONS", [14])
    score_table, years = make_scores(12.04, 12.0, 20, 15, 12.04, 12.0)
    assert export.verdicts(score_table, years)["Dogs"]["2"]["verdict"] == "no"
