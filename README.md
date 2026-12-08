# shelter-flow

Forecasts how many animals a shelter will have in care.

It is built and tested on Austin Animal Center's public data. So far:

- **The forecast** beats simple guesses for cats 2 and 4 weeks ahead, and for all animals 2 weeks ahead. All animals at 4 weeks is not proven. It does not beat them for dogs, or 8 weeks ahead. Read [docs/forecast.md](docs/forecast.md).
- **The records** almost all add up. Read [docs/findings.md](docs/findings.md).

The count is animals in care, including fosters. It is not a kennel count.

## Run it

You need [uv](https://docs.astral.sh/uv/) and `curl`. Run these from this folder, in order:

```sh
uv run python -m shelter_flow.download   # save the raw files, about 55 MB
uv run python -m shelter_flow.match      # pair intakes with outcomes, print the counts
uv run python -m shelter_flow.report     # write docs/findings.md and the chart
uv run pytest                            # run the tests
```

Then the forecast:

```sh
uv run python -m shelter_flow.forecast             # forecast from the last full day of data
uv run python -m shelter_flow.forecast 2024-06-30  # or as if standing on an earlier day
```

And its test. Run these in order:

```sh
uv run python -m shelter_flow.choose           # compare methods on 2015 to 2019, about 3 minutes
uv run python -m shelter_flow.replay           # score the chosen one on 2020 to 2025, about 15 minutes
uv run python -m shelter_flow.forecast_report  # write docs/forecast.md and its charts
```

The method was fixed before 2020 to 2025 was scored. Changing it to improve that score would make the score meaningless.

## What is where

| File | What it does |
|---|---|
| `shelter_flow/download.py` | Saves the raw files, with row counts, download time and checksums in `data/raw/manifest.json` |
| `shelter_flow/load.py` | Turns the raw files into one plain list of arrivals and departures. Another shelter's export would be mapped here |
| `shelter_flow/match.py` | Pairs them into visits. All the judgment calls are here |
| `shelter_flow/report.py` | Counts animals in care each day and writes the findings |
| `shelter_flow/findings_template.md` | The wording of the findings |
| `shelter_flow/forecast.py` | The forecast: who is here, how fast they leave, who will arrive |
| `shelter_flow/choose.py` | The simple guesses, and every method that was tried |
| `shelter_flow/replay.py` | The test on the held-back years |
| `shelter_flow/forecast_report.py`, `forecast_template.md` | Writes the forecast results |

`data/` is not committed. `match` writes `data/processed/visits.csv`, one line per visit:

- `animal_id`, `species`, `intake_time`, `intake_type`, `outcome_time`, `outcome_type`
- `category`: how the visit was matched, or why it was not
- `intake_row`, `outcome_row`: the row in each raw file, where 1 is the first row under the header

A record with no partner still gets a line, with the other half blank. `match` stops with an error if any raw row is missing or used twice.
