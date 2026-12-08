"""Turn Austin's raw files into one plain list of events.

An event is one raw row: an animal arriving ("intake") or leaving ("outcome").
Another shelter's export only has to be turned into these same columns:

    kind       "intake" or "outcome"
    row        row number in the raw file, 1 = first row under the header
    animal_id, species, time, type
    age        age as written on that record, such as "4 weeks"
    raw        every original field joined together, used to spot exact duplicates
"""

import pandas as pd

from shelter_flow.download import RAW


def read_raw(name):
    """Read a raw file as plain text, so nothing is changed or guessed."""
    return pd.read_csv(RAW / f"{name}.csv", dtype=str, keep_default_na=False)


def to_events(raw, kind, times):
    return pd.DataFrame({
        "kind": kind,
        "row": range(1, len(raw) + 1),
        "animal_id": raw["Animal ID"],
        "species": raw["Animal Type"],
        "time": times,
        "type": raw[f"{kind.title()} Type"],
        "age": raw[f"Age upon {kind.title()}"],
        "raw": raw.agg("|".join, axis=1),
    })


def intake_times(text):
    return pd.to_datetime(text, format="%m/%d/%Y %I:%M:%S %p")


def outcome_times(text):
    """Outcome times are Austin clock time. Some end in "-05:00", always at
    midnight and even in winter, so that ending is ignored, not converted."""
    return pd.to_datetime(text.str[:19], format="%Y-%m-%dT%H:%M:%S")


def load_events():
    intakes = read_raw("intakes")
    outcomes = read_raw("outcomes")
    return pd.concat([
        to_events(intakes, "intake", intake_times(intakes["DateTime"])),
        to_events(outcomes, "outcome", outcome_times(outcomes["DateTime"])),
    ], ignore_index=True)
