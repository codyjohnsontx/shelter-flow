# Dashboard

The Austin shelter forecast, explored in the browser. Built with [Evidence](https://evidence.dev)
as a static site: every page is prerendered, and the interactive parts (the date slider, the
dropdowns, the scenario sliders) rerun their SQL in the visitor's browser with DuckDB.

The tables it reads are in `sources/austin/`. They are written by `uv run python -m shelter_flow.export`
from the repository root, hold counts only, and are committed, so nothing is downloaded or replayed
when the site builds.

```sh
npm install
npm run sources   # load the committed tables
npm run dev       # http://localhost:3000
npm run build     # the static site, in build/
node --test       # the page's SQL against the Python results
```

| Page | What it shows |
|---|---|
| `pages/index.md` | The question, the verdict, and what the forecast said against what happened |
| `pages/history.md` | Observed history: animals in care, the seasons, arrivals and departures, stay lengths |
| `pages/replay.md` | Stand on any day from 2015 to 2025: the forecast made that day, the simple guesses, and what happened |
| `pages/accuracy.md` | Every method's average miss, year by year, and how the method was chosen |
| `pages/scenarios.md` | Hypothetical: the forecast rerun with arrivals or leaving rates scaled |
| `pages/method.md` | Data, matching, method, the fair test, limits and ethics |

**Deploying.** On Vercel, set the project's root directory to `dashboard`. `vercel.json` holds the
install and build commands and the output folder. The site needs no server and no keys.

The page weight is mostly DuckDB's WebAssembly engine, which Evidence loads for in-browser SQL.
The first view of every page is prerendered, so it shows before that engine arrives.
