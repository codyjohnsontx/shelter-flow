"""Write docs/findings.md and its chart. Run: uv run python -m shelter_flow.report

The wording lives in findings_template.md. Every {name} in it is filled in here.
"""

import json
from pathlib import Path

import matplotlib
import pandas as pd

from shelter_flow.download import RAW
from shelter_flow.load import intake_times, load_events, read_raw
from shelter_flow.match import CATEGORIES, OPEN_DAYS, START_DAYS, VISITS, count_rows

matplotlib.use("Agg")  # draw to a file, no window
import matplotlib.pyplot as plt  # noqa: E402

TEMPLATE = Path(__file__).with_name("findings_template.md")
DAILY = Path("data/processed/daily_in_care.csv")
SOURCE = "Source: Austin Animal Center intake and outcome records, City of Austin open data portal (public domain)"
DOCS = Path("docs")
IN_CARE = ["matched", "matched_same_day", "still_in_care"]


def daily_in_care(visits, last_day):
    """Animals in care at the end of each day: everyone who has arrived, minus everyone who has left."""
    visits = visits[visits["category"].isin(IN_CARE)]
    arrived = visits["intake_time"].dt.normalize().value_counts()
    left = visits["outcome_time"].dt.normalize().value_counts()
    days = pd.date_range(arrived.index.min(), last_day, name="date")
    change = arrived.reindex(days, fill_value=0) - left.reindex(days, fill_value=0)
    return change.cumsum().rename("in_care")


def draw(daily, path):
    reliable_from = daily.index[0] + pd.Timedelta(days=START_DAYS)
    fig, ax = plt.subplots(figsize=(10, 4.5))
    ax.plot(daily.index, daily, color="#1f5f8b", linewidth=1.2)
    ax.axvspan(daily.index[0], reliable_from, color="#d9d9d9", label="Start-up period: count is too low")
    ax.set_title("Austin Animal Center: animals in care at the end of each day")
    ax.set_ylabel("Animals")
    ax.set_xlim(daily.index[0], daily.index[-1])
    ax.set_ylim(0, daily.max() * 1.15)
    ax.grid(axis="y", alpha=0.3)
    ax.spines[["top", "right"]].set_visible(False)
    ax.legend(loc="upper right", frameon=False)
    fig.text(0.01, 0.01, SOURCE, fontsize=7.5, color="#666666")
    fig.tight_layout(rect=(0, 0.03, 1, 1))
    fig.savefig(path, dpi=130)
    plt.close(fig)


def examples(events, rows, how_many=2):
    """The full record of the first few animals in these visits that have a short history."""
    lines = []
    history_length = events["animal_id"].value_counts()
    ids = rows["animal_id"].drop_duplicates()
    for animal_id in ids[ids.map(history_length) <= 5].head(how_many):
        history = events[events["animal_id"] == animal_id].sort_values("time", kind="stable")
        steps = [f"{e.kind} {e.time:%Y-%m-%d %H:%M} ({e.type or 'blank'})" for e in history.itertuples()]
        lines.append(f"- {animal_id}, {history['species'].iloc[0].lower()}: " + "; ".join(steps))
    return "\n".join(lines)


def clean_name(names):
    return names.str.strip("* ").str.lower()


def compare_new_system(visits, end):
    """How the newer pair of files lines up with the older pair."""
    old, new_in, new_out = read_raw("intakes"), read_raw("new_intakes"), read_raw("new_outcomes")
    new_out["day"] = intake_times(new_out["Intake Date"]).dt.normalize()
    new_out["name"] = clean_name(new_out["Name"])
    carried = new_out[new_out["day"] < end.normalize()]

    # Old intakes with no outcome, linked to the new system by arrival day and name.
    waiting = visits[visits["category"].isin(["still_in_care", "open_too_long"])].copy()
    waiting["day"] = waiting["intake_time"].dt.normalize()
    waiting["name"] = clean_name(old["Name"]).iloc[waiting["intake_row"].astype(int) - 1].values
    linked = waiting[waiting["name"] != ""].merge(carried, on=["day", "name"])["animal_id"]
    year_old = waiting[waiting["intake_time"] < end - pd.Timedelta(days=365)]
    too_long = waiting[waiting["category"] == "open_too_long"]

    new_days = intake_times(new_in["Source Date"])
    return {
        "new_intakes": len(new_in),
        "new_outcomes": len(new_out),
        "new_first": f"{new_days.min():%Y-%m-%d %H:%M}",
        "new_last": f"{new_days.max():%Y-%m-%d}",
        "new_overlap": (new_days <= end).sum(),
        "new_shared_ids": len((set(new_in["Animal ID"]) | set(new_out["Animal ID"])) & set(old["Animal ID"])),
        "carried": len(carried),
        "carried_no_time": carried["Intake Date"].str.endswith("12:00:00 AM").sum(),
        "waiting": len(waiting),
        "linked": linked.nunique(),
        "year_old": len(year_old),
        "year_old_linked": year_old["animal_id"].isin(linked).sum(),
        "too_long_linked": too_long["animal_id"].isin(linked).sum(),
    }


def main():
    events = load_events()
    visits = pd.read_csv(VISITS, parse_dates=["intake_time", "outcome_time"])
    manifest = json.loads((RAW / "manifest.json").read_text())
    start, end = events["time"].min(), events["time"].max()
    counts = count_rows(visits)
    if counts.sum().tolist() != [manifest["intakes"]["rows"], manifest["outcomes"]["rows"]]:
        raise ValueError("visits do not add up to the downloaded files; run match again")

    # The data stops partway through its last day, so the daily count stops the day before.
    daily = daily_in_care(visits, end.normalize() - pd.Timedelta(days=1))
    daily.to_csv(DAILY)
    DOCS.mkdir(exist_ok=True)
    draw(daily, DOCS / "animals_in_care.png")

    group = {name: visits[visits["category"] == name] for name in CATEGORIES}
    paired = visits.dropna(subset=["intake_row", "outcome_row"])
    same_day = group["matched_same_day"]
    no_time = same_day["outcome_time"] == same_day["outcome_time"].dt.normalize()
    same_minute = same_day["outcome_time"] == same_day["intake_time"]
    outcomes = events[events["kind"] == "outcome"]
    intake_species = events[events["kind"] == "intake"].set_index("row")["species"]
    outcome_species = outcomes.set_index("row")["species"]
    stay = (paired["outcome_time"].dt.normalize() - paired["intake_time"].dt.normalize()).dt.days
    at_start = group["in_care_at_start"]
    first_day_ids = events[(events["kind"] == "intake") & (events["time"] < start.normalize() + pd.Timedelta(days=1))]
    settled = daily[start + pd.Timedelta(days=START_DAYS):]
    by_year = settled.groupby(settled.index.year).mean()
    blank = outcomes[outcomes["type"] == ""]

    numbers = {name: int(counts.loc[name].sum()) for name in CATEGORIES}
    numbers |= compare_new_system(visits, end)
    numbers |= {
        "downloaded": manifest["intakes"]["downloaded_at"][:10],
        "intakes": counts["intake_row"].sum(),
        "outcomes": counts["outcome_row"].sum(),
        "paired": len(paired),
        "paired_intake_share": f"{len(paired) / counts['intake_row'].sum():.1%}",
        "paired_outcome_share": f"{len(paired) / counts['outcome_row'].sum():.1%}",
        "table": "\n".join(
            f"| {text} | `{name}` | {counts.intake_row[name]:,} | {counts.outcome_row[name]:,} |"
            for name, text in CATEGORIES.items()),
        "matched_same_day": len(same_day),
        "same_day_no_time": (no_time & ~same_minute).sum(),
        "same_day_same_minute": same_minute.sum(),
        "same_day_earlier": (~no_time & ~same_minute).sum(),
        "no_time": (outcomes["time"] == outcomes["time"].dt.normalize()).sum(),
        "nine_am": (outcomes["time"].dt.strftime("%H:%M:%S") == "09:00:00").sum(),
        "species_differs": (paired["intake_row"].map(intake_species) != paired["outcome_row"].map(outcome_species)).sum(),
        "blank": len(blank),
        "nested": group["intake_then_intake"]["animal_id"].isin(group["outcome_then_outcome"]["animal_id"]).sum(),
        "duplicate_intakes": counts.intake_row["exact_duplicate"],
        "duplicate_outcomes": counts.outcome_row["exact_duplicate"],
        "start_days": START_DAYS,
        "open_years": OPEN_DAYS // 365,
        "longest_stay": stay.max(),
        "median_stay": f"{stay.median():.0f}",
        "start_90": (at_start["outcome_time"] > start + pd.Timedelta(days=90)).sum(),
        "start_180": (at_start["outcome_time"] > start + pd.Timedelta(days=180)).sum(),
        "start_new_ids": (at_start["animal_id"] > first_day_ids["animal_id"].max()).sum(),
        "first_day": daily.iloc[0],
        "last_day": f"{daily.index[-1]:%Y-%m-%d}",
        "last_count": daily.iloc[-1],
        "low": settled.min(), "low_day": f"{settled.idxmin():%Y-%m-%d}",
        "high": settled.max(), "high_day": f"{settled.idxmax():%Y-%m-%d}",
        "by_year": "\n".join(f"| {year} | {count:,.0f} |" for year, count in by_year.items()),
    }
    example_rows = {
        "same_day": same_day[~same_minute],
        "intakes": group["intake_then_intake"],
        "outcomes": group["outcome_then_outcome"],
        "too_long": group["open_too_long"],
        "outcome_only": group["outcome_only"],
        "repeat": group["same_minute_repeat"],
        "duplicate": group["exact_duplicate"],
        "blank": blank,
    }
    for name, rows in example_rows.items():
        numbers[f"examples_{name}"] = examples(events, rows)

    text = {name: value if isinstance(value, str) else f"{value:,}" for name, value in numbers.items()}
    (DOCS / "findings.md").write_text(TEMPLATE.read_text().format(**text))
    print("Wrote docs/findings.md, docs/animals_in_care.png and", DAILY)


if __name__ == "__main__":
    main()
