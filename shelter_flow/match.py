"""Pair each intake with its outcome. Run: uv run python -m shelter_flow.match

The result has one line per visit. A row that could not be paired still gets a
line, with the other half blank, so no raw row is ever dropped.
"""

from itertools import groupby
from pathlib import Path

import pandas as pd

from shelter_flow.load import load_events

VISITS = Path("data/processed/visits.csv")

# Judgment calls that are a number. The others are the numbered rules below.
START_DAYS = 365      # an outcome this soon after the data starts: already in care
OPEN_DAYS = 5 * 365  # an intake open longer than this when the data ends: lost record

CATEGORIES = {
    "matched": "Intake paired with the next outcome",
    "matched_same_day": "Paired, but the outcome is stamped at or before the intake on the same day",
    "still_in_care": "Intake with no outcome yet when the data ends",
    "open_too_long": "Intake with no outcome, too old to believe the animal is still there",
    "intake_then_intake": "Intake followed by another intake with no outcome between",
    "in_care_at_start": "Outcome for an animal already in care when the data starts",
    "outcome_only": "Animal's first record is an outcome, more than a year after the data starts",
    "outcome_then_outcome": "Outcome after another outcome with no intake between",
    "exact_duplicate": "Exact copy of another row",
    "same_minute_repeat": "Same animal, same minute, same kind of record, different details",
}


def pair_one_animal(events):
    """Walk one animal's events in time order. Returns [intake, outcome, category] lists."""
    visits = []
    waiting = None  # the intake that has no outcome yet
    for event in events:
        if event.kind == "intake":
            if waiting:
                # Rule 1: the newer intake takes the next outcome.
                visits.append([waiting, None, "intake_then_intake"])
            waiting = event
        elif waiting:
            visits.append([waiting, event, "matched"])
            waiting = None
        else:
            # Rule 2: the first outcome ends the visit. Later ones are left over.
            category = "outcome_then_outcome" if visits else "outcome_only"
            visits.append([None, event, category])
    if waiting:
        visits.append([waiting, None, "still_in_care"])
    return join_same_day(visits)


def join_same_day(visits):
    """Rule 3: a left-over outcome, then a left-over intake on the same day, is one visit."""
    joined = []
    for intake, outcome, category in visits:
        before = joined[-1] if joined else None
        if (before and before[0] is None and outcome is None
                and before[1].time.date() == intake.time.date()):
            joined[-1] = [intake, before[1], "matched_same_day"]
        else:
            joined.append([intake, outcome, category])
    return joined


def match(events):
    """Return the visits table. Every event appears in it exactly once."""
    start, end = events["time"].min(), events["time"].max()

    # Set repeats aside first. Rule 4: of two same-minute records, keep the first in the file.
    copies = events.duplicated(["kind", "raw"])
    repeats = events.duplicated(["kind", "animal_id", "time"]) & ~copies
    visits = []
    for extra, category in [(copies, "exact_duplicate"), (repeats, "same_minute_repeat")]:
        for event in events[extra].itertuples():
            pair = [event, None] if event.kind == "intake" else [None, event]
            visits.append([*pair, category])

    # In the same minute an outcome goes first: it ends the old visit before a new one starts.
    # If there was no old visit, rule 3 pairs the two.
    ordered = events[~copies & ~repeats].sort_values(
        ["animal_id", "time", "kind"], ascending=[True, True, False])
    for _, animal in groupby(ordered.itertuples(), key=lambda event: event.animal_id):
        visits.extend(pair_one_animal(animal))

    table = pd.DataFrame([as_row(*visit) for visit in visits])
    early = table["outcome_time"] <= start + pd.Timedelta(days=START_DAYS)
    table.loc[(table["category"] == "outcome_only") & early, "category"] = "in_care_at_start"
    old = table["intake_time"] < end - pd.Timedelta(days=OPEN_DAYS)
    table.loc[(table["category"] == "still_in_care") & old, "category"] = "open_too_long"
    check_nothing_lost(events, table)
    return table


def as_row(intake, outcome, category):
    either = intake or outcome
    return {
        "animal_id": either.animal_id,
        "species": either.species,
        "intake_time": intake.time if intake else pd.NaT,
        "intake_type": intake.type if intake else None,
        "outcome_time": outcome.time if outcome else pd.NaT,
        "outcome_type": outcome.type if outcome else None,
        "category": category,
        "intake_row": intake.row if intake else None,
        "outcome_row": outcome.row if outcome else None,
    }


def check_nothing_lost(events, visits):
    """Stop if any raw row is missing, used twice, or has an unknown category."""
    for kind in ["intake", "outcome"]:
        expected = sorted(events.loc[events["kind"] == kind, "row"])
        used = sorted(visits[f"{kind}_row"].dropna())
        if used != expected:
            raise ValueError(f"{kind} rows do not add up: {len(used)} used, {len(expected)} in file")
    if not visits["category"].isin(CATEGORIES).all():
        raise ValueError("a visit has an unknown category")


def count_rows(visits):
    """Raw rows per category, for each raw file."""
    counts = visits.groupby("category")[["intake_row", "outcome_row"]].count()
    return counts.reindex(CATEGORIES, fill_value=0)


def main():
    visits = match(load_events())
    visits = visits.astype({"intake_row": "Int64", "outcome_row": "Int64"})
    VISITS.parent.mkdir(parents=True, exist_ok=True)
    visits.to_csv(VISITS, index=False)
    counts = count_rows(visits)
    print(counts.to_string())
    print("total", counts.sum().to_dict())


if __name__ == "__main__":
    main()
