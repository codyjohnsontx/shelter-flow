"""Write docs/forecast.md and its charts. Run: uv run python -m shelter_flow.forecast_report

Needs the results of choose and replay. The wording lives in forecast_template.md.
"""

from pathlib import Path

import pandas as pd

from shelter_flow.choose import CHOOSE, TRIED, average_error, score
from shelter_flow.forecast import GROUPS, HORIZONS
from shelter_flow.replay import REPLAY
from shelter_flow.report import DOCS, SOURCE, plt

TEMPLATE = Path(__file__).with_name("forecast_template.md")
METHODS = ["Forecast", "Same as today", "Same as this time last year", "Today plus last year's change"]
COLORS = ["#2a78d6", "#eb6834", "#1baf7a", "#4a3aa7"]
MARKERS = ["o", "s", "^", "D"]


def one_line_per_forecast(path):
    """Put every method's prediction for the same date, group and horizon side by side."""
    results = pd.read_csv(path)
    table = results.pivot(index=["made_on", "target", "group", "ahead", "actual"],
                          columns="method", values="predicted").reset_index()
    table["date"] = pd.to_datetime(table["target"], unit="D")
    table["year"] = table["date"].dt.year
    table["in_range"] = table["actual"].between(table["low"], table["high"])
    return table


def errors(table):
    """Average miss in animals for each method."""
    return table[METHODS].sub(table["actual"], axis=0).abs().mean()


def pick(table, group, ahead):
    return table[(table["group"] == group) & (table["ahead"] == ahead)]


def score_cells(table):
    """Average miss per method with the smallest in bold, then how often the range held."""
    miss = errors(table).round(1)
    cells = [f"**{value:.1f}**" if value == miss.min() else f"{value:.1f}" for value in miss]
    return " | ".join([*cells, f"{table['in_range'].mean():.0%}"])


def main_table(table):
    return "\n".join(f"| {group} | {ahead // 7} weeks | {score_cells(pick(table, group, ahead))} |"
                     for group in GROUPS for ahead in HORIZONS)


def year_table(table, group):
    return "\n".join(f"| {year} | {ahead // 7} weeks | {score_cells(rows)} |"
                     for ahead in HORIZONS for year, rows in pick(table, group, ahead).groupby("year"))


def tried_table():
    results = pd.read_csv(CHOOSE)
    scores = score(average_error(results[~results["method"].isin(["low", "high"])]))
    return "\n".join(f"| {name} | {scores[name]:.1f} |" for name in [*METHODS[1:], *TRIED])


def tidy(ax):
    ax.grid(axis="y", alpha=0.3)
    ax.spines[["top", "right"]].set_visible(False)


def draw_errors(table, path):
    fig, axes = plt.subplots(1, 3, figsize=(10, 4.4), sharey=True)
    for ax, group in zip(axes, GROUPS):
        miss = pd.DataFrame({ahead // 7: errors(pick(table, group, ahead)) for ahead in HORIZONS})
        for method, color, marker in zip(METHODS, COLORS, MARKERS):
            ax.plot(miss.columns, miss.loc[method], color=color, marker=marker, label=method,
                    linewidth=2, markersize=7)
        ax.set_title(group)
        ax.set_xticks(miss.columns)
        ax.set_xlabel("Weeks ahead")
        tidy(ax)
    axes[0].set_ylim(bottom=0)
    axes[0].set_ylabel("Average miss, in animals")
    fig.suptitle("Average miss, 2021 to May 2025 (lower is better)")
    fig.legend(*axes[0].get_legend_handles_labels(), loc="lower center", ncol=4, frameon=False,
               bbox_to_anchor=(0.5, 0.035))
    fig.text(0.01, 0.01, SOURCE, fontsize=7.5, color="#666666")
    fig.tight_layout(rect=(0, 0.1, 1, 1))
    fig.savefig(path, dpi=130)
    plt.close(fig)


def draw_replay(table, path):
    rows = pick(table, "All animals", 28).sort_values("date")
    fig, ax = plt.subplots(figsize=(10, 4.5))
    ax.fill_between(rows["date"], rows["low"], rows["high"], color=COLORS[0], alpha=0.2, linewidth=0, label="80% range")
    ax.plot(rows["date"], rows["Forecast"], color=COLORS[0], linewidth=2, label="Forecast made 4 weeks earlier")
    ax.plot(rows["date"], rows["actual"], color="#222222", linewidth=1.5, label="What happened")
    ax.set_title("All animals in care: what was forecast 4 weeks earlier, and what happened")
    ax.set_ylabel("Animals, including fosters")
    ax.set_xlim(rows["date"].min(), rows["date"].max())
    ax.set_ylim(0, rows["high"].max() * 1.2)
    ax.legend(loc="upper right", ncol=3, frameon=False)
    tidy(ax)
    fig.text(0.01, 0.01, SOURCE, fontsize=7.5, color="#666666")
    fig.tight_layout(rect=(0, 0.03, 1, 1))
    fig.savefig(path, dpi=130)
    plt.close(fig)


def main():
    held_back, chosen_on = one_line_per_forecast(REPLAY), one_line_per_forecast(CHOOSE)
    normal, covid = held_back[held_back["year"] > 2020], held_back[held_back["year"] == 2020]
    draw_errors(normal, DOCS / "forecast_errors.png")
    draw_replay(held_back, DOCS / "forecast_replay.png")

    numbers = {
        "dates": normal["target"].nunique(),
        "table": main_table(normal),
        "table_2022": main_table(held_back[held_back["year"] >= 2022]),
        "table_2020": main_table(covid),
        "table_choosing": main_table(chosen_on),
        "tried": tried_table(),
        "in_range": f"{normal['in_range'].mean():.0%}",
        "in_range_2020": f"{covid['in_range'].mean():.0%}",
        "leak_average": f"{(held_back['Matched with hindsight'] - held_back['Forecast']).abs().mean():.1f}",
        "leak_most": f"{(held_back['Matched with hindsight'] - held_back['Forecast']).abs().max():.1f}",
    }
    for group in GROUPS:
        name = group.split()[0].lower()
        numbers[f"{name}_years"] = year_table(held_back, group)
        numbers[f"{name}_average"] = f"{pick(normal, group, 28)['actual'].mean():.0f}"
        for ahead in HORIZONS:
            rows = pick(normal, group, ahead)
            miss = rows["Forecast"] - rows["actual"]
            numbers[f"{name}_{ahead}"] = f"{miss.abs().mean():.0f}"
            numbers[f"{name}_{ahead}_percent"] = f"{miss.abs().mean() / rows['actual'].mean():.0%}"
            numbers[f"{name}_{ahead}_worst"] = f"{miss.abs().max():.0f}"
            numbers[f"{name}_{ahead}_today"] = f"{errors(rows)['Same as today']:.0f}"
            numbers[f"{name}_{ahead}_last_year"] = f"{errors(rows)['Same as this time last year']:.0f}"
            numbers[f"{name}_{ahead}_closer"] = f"{(miss.abs() < (rows['Same as today'] - rows['actual']).abs()).mean():.0%}"
    dogs = pick(normal, "Dogs", 56)
    lean = (dogs["actual"] - dogs["Forecast"]).groupby(dogs["year"]).mean()
    numbers |= {"dogs_lean_2022": f"{lean[2022]:.0f}", "dogs_lean_2023": f"{lean[2023]:.0f}"}
    cats = pick(normal, "Cats", 56)
    summer = cats[cats["date"].dt.month.isin([7, 8, 9])]
    numbers["cats_summer_lean"] = f"{(summer['Forecast'] - summer['actual']).mean():.0f}"

    (DOCS / "forecast.md").write_text(TEMPLATE.read_text().format(**numbers))
    print("Wrote docs/forecast.md, docs/forecast_errors.png and docs/forecast_replay.png")


if __name__ == "__main__":
    main()
