// The accuracy page scores the forecast with SQL in the browser. This runs that SQL and checks it
// agrees with results/results.json, which the README, the model card and docs/forecast.md quote.
//
// Run from dashboard/: node --test

import { test } from 'node:test';
import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import { fileURLToPath } from 'node:url';
import { DuckDBInstance } from '@duckdb/node-api';

const here = (path) => fileURLToPath(new URL(path, import.meta.url));
const page = readFileSync(here('../pages/accuracy.md'), 'utf8');
const results = JSON.parse(readFileSync(here('../../results/results.json'), 'utf8'));
const COLUMNS = {
	forecast: 'Forecast',
	same_as_today: 'Same as today',
	same_as_last_year: 'Same as this time last year',
	today_plus_change: "Today plus last year's change"
};

function scoresQuery(period) {
	const match = page.match(/```sql scores\n([\s\S]*?)```/);
	assert.ok(match, 'the scores query is on the page');
	return match[1].replaceAll('${inputs.period.value}', period);
}

test('every score on the accuracy page equals results.json', async () => {
	const connection = await (await DuckDBInstance.create(':memory:')).connect();
	await connection.run('create schema austin');
	await connection.run(
		`create table austin.forecasts as select * from read_csv('${here('../sources/austin/forecasts.csv')}')`
	);
	for (const period of Object.keys(results.periods)) {
		const rows = (await connection.runAndReadAll(scoresQuery(period))).getRowObjects();
		assert.equal(rows.length, 9, `${period}: three groups at three horizons`);
		for (const row of rows) {
			const expected = results.scores[period][row.group][String(Number(row.weeks))];
			for (const [column, method] of Object.entries(COLUMNS)) {
				assert.equal(Number(row[column]).toFixed(1), expected[method].toFixed(1),
					`${period} ${row.group} ${row.weeks} weeks ${method}`);
			}
			assert.equal(Number(row.in_range).toFixed(3), expected.in_range.toFixed(3));
		}
	}
});
