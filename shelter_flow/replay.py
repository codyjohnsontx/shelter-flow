"""Score the chosen method on the held-back years, 2020 to May 2025. Takes several minutes.

Run: uv run python -m shelter_flow.replay

For every replayed date the raw records after that date are thrown away and the
matching is done again, so the forecast sees only what was on file by then.
"""

from pathlib import Path

import pandas as pd

from shelter_flow.choose import LAST_CHOOSING_DAY, guesses, replay_days, result_rows, with_range
from shelter_flow.forecast import (GROUPS, HORIZONS, day_number, expected_in_care, hide_after,
                                   in_care, known_stays, pick)
from shelter_flow.load import load_events

REPLAY = Path("data/processed/replay.csv")


def replay(events, days, last_day):
    first_day = day_number(events["time"].min())
    truth = known_stays(events, day_number(events["time"].max()))
    rows = []
    for day in days:
        known = known_stays(events, day)
        for group, species in GROUPS.items():
            stays, answer = pick(known, species), pick(truth, species)
            predictions = guesses(stays, day) | with_range(stays, day, first_day)
            # Not a fair forecast: matched with all the records, to see how much that would leak.
            predictions["Matched with hindsight"] = expected_in_care(hide_after(answer, day), day, first_day)
            rows += result_rows(day, group, predictions, answer, last_day)
        print(pd.Timestamp(day, unit="D").date(), in_care(known, day), flush=True)
    return pd.DataFrame(rows)


def main():
    events = load_events()
    last_day = day_number(events["time"].max()) - 1  # the last full day
    days = [day for day in replay_days(day_number(events["time"].min()), last_day)
            if day + max(HORIZONS) > LAST_CHOOSING_DAY]
    results = replay(events, days, last_day)
    results[results["target"] > LAST_CHOOSING_DAY].to_csv(REPLAY, index=False)
    print("Wrote", REPLAY)


if __name__ == "__main__":
    main()
