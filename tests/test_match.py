"""Each test is a small story about one animal, with the answer a shelter worker would expect."""

import pandas as pd
import pytest

from shelter_flow.load import outcome_times
from shelter_flow.match import check_nothing_lost, count_rows, match
from shelter_flow.report import daily_in_care


def make_events(*records):
    """Each record: animal, "in" or "out", time, and optionally a type."""
    rows = {"intake": 0, "outcome": 0}
    events = []
    for animal, direction, time, *kind_of in records:
        kind = {"in": "intake", "out": "outcome"}[direction]
        rows[kind] += 1
        type_ = kind_of[0] if kind_of else "Any"
        events.append({"kind": kind, "row": rows[kind], "animal_id": animal, "species": "Dog",
                       "time": pd.Timestamp(time), "type": type_, "raw": f"{animal}|{time}|{type_}"})
    return pd.DataFrame(events)


# Other animals that make the data run from 2014 to 2024.
START = ("first", "in", "2014-01-01 09:00"), ("first", "out", "2014-01-02 09:00")
END = ("last", "in", "2023-12-30 09:00"), ("last", "out", "2023-12-31 09:00")


def visits_for_rex(*records):
    """Match Rex's records and return (category, intake day and time, outcome day and time)."""
    events = make_events(*START, *[("rex", *record) for record in records], *END)
    visits = match(events)
    assert count_rows(visits).sum().sum() == len(events)
    show = lambda time: None if pd.isna(time) else f"{time:%Y-%m-%d %H:%M}"
    rex = visits[visits["animal_id"] == "rex"]
    return {(v.category, show(v.intake_time), show(v.outcome_time)) for v in rex.itertuples()}


def test_repeat_visits_are_separate_stays_even_if_the_file_is_out_of_order():
    assert visits_for_rex(
        ("out", "2020-06-09 12:00"), ("in", "2020-06-01 12:00"),
        ("in", "2020-01-01 12:00"), ("out", "2020-01-05 12:00"),
    ) == {
        ("matched", "2020-01-01 12:00", "2020-01-05 12:00"),
        ("matched", "2020-06-01 12:00", "2020-06-09 12:00"),
    }


def test_already_in_care_when_the_data_starts():
    assert visits_for_rex(("out", "2014-01-20 12:00")) == {("in_care_at_start", None, "2014-01-20 12:00")}


def test_only_an_outcome_years_later_is_a_missing_intake():
    assert visits_for_rex(("out", "2019-01-20 12:00")) == {("outcome_only", None, "2019-01-20 12:00")}


def test_still_in_care_when_the_data_ends():
    assert visits_for_rex(("in", "2023-12-01 12:00")) == {("still_in_care", "2023-12-01 12:00", None)}


def test_a_long_stay_dog_is_still_in_care_after_four_years():
    assert visits_for_rex(("in", "2020-01-10 12:00")) == {("still_in_care", "2020-01-10 12:00", None)}


def test_open_for_nine_years_is_a_lost_record():
    assert visits_for_rex(("in", "2014-12-01 12:00")) == {("open_too_long", "2014-12-01 12:00", None)}


def test_exact_duplicates_count_once():
    events = make_events(*START, ("rex", "in", "2020-01-01 12:00"), ("rex", "in", "2020-01-01 12:00"),
                         ("rex", "out", "2020-01-05 12:00"), ("rex", "out", "2020-01-05 12:00"), *END)
    counts = count_rows(match(events))
    assert counts.loc["exact_duplicate"].tolist() == [1, 1]
    assert counts.loc["matched"].tolist() == [3, 3]  # rex, first and last


def test_outcome_with_no_time_entered_is_a_same_day_visit():
    assert visits_for_rex(("out", "2020-01-01 00:00"), ("in", "2020-01-01 15:00")) == {
        ("matched_same_day", "2020-01-01 15:00", "2020-01-01 00:00")}


def test_returned_the_day_it_was_adopted_is_two_stays():
    assert visits_for_rex(
        ("in", "2020-01-01 12:00"), ("out", "2020-01-05 11:00"),
        ("in", "2020-01-05 16:00"), ("out", "2020-01-09 12:00"),
    ) == {
        ("matched", "2020-01-01 12:00", "2020-01-05 11:00"),
        ("matched", "2020-01-05 16:00", "2020-01-09 12:00"),
    }


def test_outcome_the_day_before_an_intake_is_not_paired():
    assert visits_for_rex(("out", "2019-12-31 12:00"), ("in", "2020-01-01 12:00")) == {
        ("outcome_only", None, "2019-12-31 12:00"), ("still_in_care", "2020-01-01 12:00", None)}


def test_two_intakes_with_no_outcome_between():
    assert visits_for_rex(("in", "2020-01-01 12:00"), ("in", "2020-01-10 12:00"), ("out", "2020-01-12 12:00")) == {
        ("intake_then_intake", "2020-01-01 12:00", None),
        ("matched", "2020-01-10 12:00", "2020-01-12 12:00"),
    }


def test_two_outcomes_with_no_intake_between():
    assert visits_for_rex(("in", "2020-01-01 12:00"), ("out", "2020-01-03 12:00"), ("out", "2020-01-04 12:00")) == {
        ("matched", "2020-01-01 12:00", "2020-01-03 12:00"),
        ("outcome_then_outcome", None, "2020-01-04 12:00"),
    }


def test_in_and_out_in_the_same_minute_is_one_visit():
    assert visits_for_rex(("in", "2020-01-01 12:00"), ("out", "2020-01-01 12:00")) == {
        ("matched_same_day", "2020-01-01 12:00", "2020-01-01 12:00")}


def test_out_and_back_in_the_same_minute_ends_the_old_stay_first():
    assert visits_for_rex(
        ("in", "2020-01-01 12:00"), ("in", "2020-01-05 12:00"),
        ("out", "2020-01-05 12:00"), ("out", "2020-01-09 12:00"),
    ) == {
        ("matched", "2020-01-01 12:00", "2020-01-05 12:00"),
        ("matched", "2020-01-05 12:00", "2020-01-09 12:00"),
    }


def test_two_different_intakes_in_the_same_minute_keep_the_first():
    events = make_events(*START, ("rex", "in", "2020-01-01 12:00", "Stray"),
                         ("rex", "in", "2020-01-01 12:00", "Owner Surrender"), ("rex", "out", "2020-01-05 12:00"), *END)
    rex = match(events).query("animal_id == 'rex'").set_index("category")["intake_type"]
    assert rex.to_dict() == {"matched": "Stray", "same_minute_repeat": "Owner Surrender"}


def test_a_lost_row_or_a_row_used_twice_is_an_error():
    events = make_events(*START, *END)
    visits = match(events)
    with pytest.raises(ValueError):
        check_nothing_lost(events, visits.iloc[1:])
    with pytest.raises(ValueError):
        check_nothing_lost(events, pd.concat([visits, visits.iloc[:1]]))


def test_midnight_outcomes_keep_their_date():
    times = outcome_times(pd.Series(["2013-12-02T00:00:00-05:00", "2020-07-01T16:30:00"]))
    assert times.tolist() == [pd.Timestamp("2013-12-02"), pd.Timestamp("2020-07-01 16:30")]


def test_daily_count_is_animals_there_overnight():
    visits = match(make_events(
        ("a", "in", "2020-01-01 09:00"), ("a", "out", "2020-01-03 09:00"),
        ("b", "in", "2020-01-02 09:00"), ("b", "out", "2020-01-02 17:00"),
        ("c", "in", "2020-01-02 09:00"),
    ))
    assert daily_in_care(visits, pd.Timestamp("2020-01-04")).tolist() == [1, 2, 1, 1]
