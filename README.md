# shelter-flow

Forecasts how many animals a shelter will be holding, and which ones are likely to stay longest.

There is no forecast yet. The first step is done: match every intake to its outcome in Austin Animal Center's public data, and show every place the records do not add up. Read the results in [docs/findings.md](docs/findings.md).

## Run it

You need [uv](https://docs.astral.sh/uv/) and `curl`. Run these from this folder, in order:

```sh
uv run python -m shelter_flow.download   # save the raw files, about 55 MB
uv run python -m shelter_flow.match      # pair intakes with outcomes, print the counts
uv run python -m shelter_flow.report     # write docs/findings.md and the chart
uv run pytest                            # run the tests
```

## What is where

| File | What it does |
|---|---|
| `shelter_flow/download.py` | Saves the raw files, with row counts, download time and checksums in `data/raw/manifest.json` |
| `shelter_flow/load.py` | Turns the raw files into one plain list of arrivals and departures. Another shelter's export would be mapped here |
| `shelter_flow/match.py` | Pairs them into visits. All the judgment calls are here |
| `shelter_flow/report.py` | Counts animals in care each day and writes the findings |
| `shelter_flow/findings_template.md` | The wording of the findings |

`data/` is not committed. `match` writes `data/processed/visits.csv`, one line per visit:

- `animal_id`, `species`, `intake_time`, `intake_type`, `outcome_time`, `outcome_type`
- `category`: how the visit was matched, or why it was not
- `intake_row`, `outcome_row`: the row in each raw file, where 1 is the first row under the header

A record with no partner still gets a line, with the other half blank. `match` stops with an error if any raw row is missing or used twice.
