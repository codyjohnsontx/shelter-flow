"""Write README.md, docs/start-here.md and docs/model-card.md from results/results.json.

Run: uv run python -m shelter_flow.publish   (needs no download: results.json is committed)

The wording lives in the three templates next to this file. Every {name} in them is a number
or a table filled in here, so no number in those pages is typed by hand.
"""

import json
from pathlib import Path

from shelter_flow.export import GUESSES, METHODS, RESULTS

HERE = Path(__file__).parent
BEFORE_FIX = Path("results/before-arrival-fix.json")
PAGES = {
    "readme_template.md": Path("README.md"),
    "start_here_template.md": Path("docs/start-here.md"),
    "model_card_template.md": Path("docs/model-card.md"),
}
GROUPS = ["Dogs", "Cats", "All animals"]
WEEKS = ["2", "4", "8"]
SHORT = {"Dogs": "dogs", "Cats": "cats", "All animals": "all"}
VERDICT_WORDS = {"yes": "Yes", "not proven": "Not proven", "no": "No"}


def percent(share):
    return f"{share:.0%}"


def one_decimal(value):
    return f"{value:.1f}"


def whole(value):
    return f"{value:,.0f}"


def verdict_cell(verdict):
    """One cell of the grid: the verdict and, where it is not a yes, which guess to use instead."""
    word = VERDICT_WORDS[verdict["verdict"]]
    if verdict["verdict"] == "yes":
        return f"{word}, usually off by {whole(verdict['forecast_miss'])}"
    if verdict["verdict"] == "not proven":
        return f"{word}: \"{verdict['winner_from_2022'].lower()}\" was closer from 2022 on"
    return f"{word}: use \"{verdict['best_guess'].lower()}\""


def verdict_grid(results):
    lines = ["| | 2 weeks ahead | 4 weeks ahead | 8 weeks ahead |", "|---|---|---|---|"]
    for group in GROUPS:
        cells = [verdict_cell(results["verdicts"][group][weeks]) for weeks in WEEKS]
        lines.append(f"| {group} | " + " | ".join(cells) + " |")
    return "\n".join(lines)


def headline_table(results):
    """Forecast against the best simple guess, with the post hoc "years closest" reading."""
    lines = ["| | Ahead | Forecast | Best simple guess | Which guess | Verdict | Years the forecast was closest |",
             "|---|---|---:|---:|---|---|---|"]
    for group in GROUPS:
        for weeks in WEEKS:
            v = results["verdicts"][group][weeks]
            lines.append(f"| {group} | {weeks} weeks | {one_decimal(v['forecast_miss'])} | "
                         f"{one_decimal(v['best_guess_miss'])} | {v['best_guess']} | "
                         f"{VERDICT_WORDS[v['verdict']]} | {v['years_closest']} of {v['years']} |")
    return "\n".join(lines)


def score_table(results, period):
    """Average miss for every method, smallest in bold, and how often the 80% range held."""
    lines = ["| | Ahead | " + " | ".join(METHODS) + " | Truth in the 80% range |",
             "|---|---|" + "---:|" * (len(METHODS) + 1)]
    for group in GROUPS:
        for weeks in WEEKS:
            cell = results["scores"][period][group][weeks]
            values = [round(cell[method], 1) for method in METHODS]
            shown = [f"**{value:.1f}**" if value == min(values) else f"{value:.1f}" for value in values]
            lines.append(f"| {group} | {weeks} weeks | " + " | ".join(shown) + f" | {percent(cell['in_range'])} |")
    return "\n".join(lines)


def tried_table(results):
    lines = ["| Version | Score |", "|---|---:|"]
    lines += [f"| {name} | {one_decimal(value)} |" for name, value in results["tried"].items()]
    return "\n".join(lines)


def matching_table(results):
    lines = ["| What happened | Intake rows | Outcome rows |", "|---|---:|---:|"]
    for values in results["matching"]["categories"].values():
        lines.append(f"| {values['description']} | {values['intake_rows']:,} | {values['outcome_rows']:,} |")
    data = results["data"]
    lines.append(f"| **Total, same as the raw files** | **{data['intakes']['rows']:,}** | **{data['outcomes']['rows']:,}** |")
    return "\n".join(lines)


def fix_change(results, before):
    """How far the arrival fix moved the scores: the largest change in any method's average miss."""
    changes = [abs(results["scores"][period][group][weeks][method] - before["scores"][period][group][weeks][method])
               for period in results["scores"] for group in GROUPS for weeks in WEEKS for method in METHODS]
    same = all(results["verdicts"][group][weeks]["verdict"] == before["verdicts"][group][weeks]["verdict"]
               for group in GROUPS for weeks in WEEKS)
    return max(changes), same


def numbers(results, before):
    """Every value the templates use, already formatted."""
    data, forecast, matching = results["data"], results["forecast"], results["matching"]
    categories = matching["categories"]
    test, covid = results["scores"]["test"], results["scores"]["covid"]
    failures = results["failure_modes"]
    n = {
        "first_record": data["first_record"], "last_record": data["last_record"],
        "last_full_day": data["last_full_day"], "downloaded": data["downloaded"],
        "intakes": f"{data['intakes']['rows']:,}", "outcomes": f"{data['outcomes']['rows']:,}",
        "intakes_dataset": data["intakes"]["dataset"], "outcomes_dataset": data["outcomes"]["dataset"],
        "intakes_sha": data["intakes"]["sha256"], "outcomes_sha": data["outcomes"]["sha256"],
        "start_up_days": f"{data['start_up_days']}", "open_years": f"{data['open_years']}",
        "paired": f"{matching['paired']:,}", "paired_share": f"{matching['paired_share']:.1%}",
        "still_in_care": f"{categories['still_in_care']['intake_rows']:,}",
        "in_care_at_start": f"{categories['in_care_at_start']['outcome_rows']:,}",
        "test_dates": f"{forecast['test_dates']}", "choosing_dates": f"{forecast['choosing_dates']}",
        "choosing_cutoff": forecast["choosing_cutoff"], "step_days": f"{forecast['step_days']}",
        "range_years": f"{forecast['range_years']}", "oldest_days": f"{forecast['oldest_days']}",
        "first_forecast": forecast["first_forecast"], "last_forecast": forecast["last_forecast"],
        "coverage": percent(results["coverage"]["test"]), "coverage_2020": percent(results["coverage"]["covid"]),
        "verdict_grid": verdict_grid(results), "headline_table": headline_table(results),
        "score_table": score_table(results, "test"), "score_table_2020": score_table(results, "covid"),
        "score_table_choosing": score_table(results, "choosing"), "tried_table": tried_table(results),
        "matching_table": matching_table(results),
        "dogs_low_2022": whole(failures["dogs_8_weeks_low_by"]["2022"]),
        "dogs_low_2023": whole(failures["dogs_8_weeks_low_by"]["2023"]),
        "cats_summer_high": whole(failures["cats_8_weeks_summer_high_by"]),
        "leak_average": one_decimal(failures["hindsight_matching_moves_forecast_average"]),
        "leak_most": one_decimal(failures["hindsight_matching_moves_forecast_most"]),
        "scenario_day": results["scenario"]["day"],
        "tried_count": f"{len(results['tried']) - len(GUESSES)}",
        "chosen_score": one_decimal(results["tried"]["+ very young animals on their own (the chosen method)"]),
        "last_year_score": one_decimal(results["tried"]["Same as this time last year"]),
        "change_score": one_decimal(results["tried"]["Today plus last year's change"]),
    }
    largest, same = fix_change(results, before)
    if not same:
        raise ValueError("the arrival fix changed a verdict: rewrite the model card's change note")
    n["fix_largest_change"] = f"{largest:.2f}"
    n["fix_cats_2_before"] = one_decimal(before["scores"]["test"]["Cats"]["2"]["Forecast"])
    for group in GROUPS:
        short = SHORT[group]
        n[f"{short}_last_day"] = f"{results['in_care'][group]['last_day']:,}"
        n[f"{short}_high_2021"] = f"{results['in_care'][group]['high_since_2021']:,}"
        n[f"{short}_median_stay_2024"] = whole(results["stays"][group]["median_2024"])
        n[f"{short}_average"] = whole(test[group]["4"]["average_in_care"])
        for weeks in WEEKS:
            cell, verdict = test[group][weeks], results["verdicts"][group][weeks]
            key = f"{short}_{weeks}"
            n[f"{key}_miss"] = one_decimal(cell["Forecast"])
            n[f"{key}_today"] = one_decimal(cell["Same as today"])
            n[f"{key}_guess"] = one_decimal(verdict["best_guess_miss"])
            n[f"{key}_worst"] = whole(cell["worst_miss"])
            n[f"{key}_closer"] = percent(cell["closer_than_today"])
            n[f"{key}_share"] = percent(cell["Forecast"] / cell["average_in_care"])
            n[f"{key}_gain"] = percent(1 - verdict["forecast_miss"] / verdict["best_guess_miss"])
            n[f"{key}_years"] = f"{verdict['years_closest']} of {verdict['years']}"
            n[f"{key}_covid_miss"] = one_decimal(covid[group][weeks]["Forecast"])
            n[f"{key}_covid_today"] = one_decimal(covid[group][weeks]["Same as today"])
            n[f"{key}_scenario"] = whole(results["scenario"]["forecast"][group][weeks])
    return n


def render(results, before):
    """The three pages as text, keyed by where each is written."""
    values = numbers(results, before)
    return {path: (HERE / template).read_text().format(**values) for template, path in PAGES.items()}


def main():
    results, before = json.loads(RESULTS.read_text()), json.loads(BEFORE_FIX.read_text())
    for path, text in render(results, before).items():
        path.write_text(text)
        print("Wrote", path)


if __name__ == "__main__":
    main()
