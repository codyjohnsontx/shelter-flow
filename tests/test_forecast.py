"""Small cases worked out by hand, and proof that a forecast cannot see the future."""

import numpy as np
import pandas as pd
import pytest

from shelter_flow import forecast as f


def make_stays(*stays):
    """Each stay: the day it arrived and the day it left (None = still in care)."""
    return pd.DataFrame([{"species": "Dog", "very_young": False, "arrived": arrived,
                          "left": f.NOT_YET if left is None else left} for arrived, left in stays])


def test_an_animal_still_in_care_counts_as_could_have_left_but_did_not():
    # All arrive on day 0. One leaves on day 1, one on day 2, two are still here on day 2.
    could, did = f.leaving_counts(make_stays((0, 1), (0, 2), (0, None), (0, None)), 0, 2)
    assert could[:4].tolist() == [4, 4, 3, 0]
    assert did[:4].tolist() == [0, 1, 1, 0]


def test_only_days_inside_the_window_count():
    # Here since day 0, watched on days 5 to 6 only, left on day 6. The second left before day 5.
    could, did = f.leaving_counts(make_stays((0, 6), (0, 4)), 5, 6)
    assert np.flatnonzero(could).tolist() == [5, 6]
    assert np.flatnonzero(did).tolist() == [6]


def test_leaving_after_the_window_is_not_a_departure():
    could, did = f.leaving_counts(make_stays((0, 10)), 0, 2)
    assert could[:4].tolist() == [1, 1, 1, 0]
    assert did.sum() == 0


def test_very_long_stays_share_one_rate():
    # Watched for 10 days each, all past 180 days. One of the two leaves: 1 in 20 animal-days.
    stays = make_stays((-300, 10), (-400, None))
    assert f.leaving_rate(stays, 10, window=10)[f.OLDEST] == 1 / 20


def test_walk_forward():
    # 10 animals arrived today. Nobody leaves on arrival day, then half leave each day. 4 arrive daily.
    # Day 1: 5 + 4 = 9. Day 2: 2.5 + 2 + 4 = 8.5.
    leave = np.array([0, 0.5, 0.5])
    assert f.walk_forward(np.array([10, 0, 0]), leave, [4, 4]).tolist() == [9, 8.5]


def test_walk_forward_keeps_fractions_of_an_animal_on_the_first_day():
    # The count of animals here is whole numbers, but expected arrivals are not. Half an animal a day: 0.5, then 1.
    assert f.walk_forward(np.array([0, 0, 0]), np.zeros(3), [0.5, 0.5]).tolist() == [0.5, 1.0]


def test_walk_forward_keeps_the_longest_stayers():
    # 10 animals already in the last group, 1 in 10 leaves each day: 9, then 8.1.
    assert f.walk_forward(np.array([0, 0, 10]), np.array([0, 0, 0.1]), [0, 0]) == pytest.approx([9, 8.1])


def test_arrivals_double_if_they_doubled_last_year():
    # One a day last year up to this date, then two a day, then one a day for the last 8 weeks.
    today = 2 * f.YEAR
    last_year = today - f.YEAR
    per_day = [1] * (last_year + 1) + [2] * (f.YEAR - 56) + [1] * 56
    stays = make_stays(*[(day, day) for day, count in enumerate(per_day) for _ in range(count)])
    arrivals = f.expected_arrivals(stays, today, 0, recent=56, years=1)
    assert arrivals[20:] == pytest.approx(2)
    assert f.expected_arrivals(stays, today, 0, recent=56, years=0) == pytest.approx(1)


def test_a_steady_shelter_is_forecast_to_stay_steady():
    # One dog arrives every day and stays 10 days, so there are always 10, and the past misses are zero.
    today = 900
    stays = f.hide_after(make_stays(*[(day, day + 10) for day in range(today + 1)]), today)
    assert f.in_care(stays, today) == 10
    assert f.forecast(stays, today, 0) == pytest.approx(np.full((3, 3), 10))


def test_usual_miss_is_the_distance_8_in_10_stayed_within(monkeypatch):
    # Always 10 in care but always forecast 8: the truth was 25% above the forecast every time.
    monkeypatch.setattr(f, "expected_in_care", lambda *_: np.full(3, 8))
    stays = make_stays(*[(day, day + 10) for day in range(901)])
    assert f.usual_miss(f.hide_after(stays, 900), 900, 0) == pytest.approx([0.25] * 3)


def make_events(seed=1):
    """Two and a half years of made-up dogs and cats: raw arrivals and departures."""
    random = np.random.default_rng(seed)
    events = []
    for number in range(1800):
        arrived = pd.Timestamp("2014-01-01 12:00") + pd.Timedelta(days=number // 2)
        left = arrived + pd.Timedelta(days=int(random.exponential(30)))
        for kind, time in [("intake", arrived), ("outcome", left + pd.Timedelta(hours=1))]:
            events.append({"kind": kind, "animal_id": f"A{number}", "species": ["Dog", "Cat"][number % 2],
                           "time": time, "type": "Any", "age": ["4 weeks", "2 years"][number % 3 % 2]})
    events = pd.DataFrame(events)
    events["row"] = events.groupby("kind").cumcount() + 1
    events["raw"] = events["animal_id"] + events["time"].astype(str)
    return events


def test_changing_the_future_does_not_change_the_forecast():
    events = make_events()
    day = f.day_number("2016-03-01")
    first_day = f.day_number(events["time"].min())
    future = events["time"] >= "2016-03-02"
    run = lambda records: f.forecast(f.known_stays(records, day), day, first_day)
    original = run(events)

    # Future departures never happen.
    assert (run(events[~future]) == original).all()

    # Everything in the future moves, and every fact on those records changes.
    changed = events.copy()
    changed.loc[future, "time"] += pd.Timedelta(days=100)
    changed.loc[future, ["species", "type", "age", "raw"]] = ["Bird", "Changed", "1 day", "changed"]
    assert (run(changed) == original).all()

    # Animals in care today get a second arrival later, which would make the matching drop their first one.
    waiting = events[future & (events["kind"] == "outcome")].assign(
        kind="intake", time=pd.Timestamp("2016-03-02 08:00"), raw="again")
    waiting["row"] = range(10_000, 10_000 + len(waiting))
    assert (run(pd.concat([events, waiting])) == original).all()

    # The check can fail: changing the past does change the forecast.
    assert (run(events[events["time"] < "2016-02-20"]) != original).any()
