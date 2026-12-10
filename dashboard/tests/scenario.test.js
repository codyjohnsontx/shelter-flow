// The scenario page reruns the forecast in the browser with SQL. These tests run the page's own
// SQL in DuckDB and check it against the Python forecast, and against a plain day-by-day walk
// forward written here the same way as walk_forward in shelter_flow/forecast.py.
//
// Run from dashboard/: node --test

import { test } from 'node:test';
import assert from 'node:assert/strict';
import { readFileSync, readdirSync } from 'node:fs';
import { fileURLToPath } from 'node:url';
import { DuckDBInstance } from '@duckdb/node-api';

const here = (path) => fileURLToPath(new URL(path, import.meta.url));
const page = readFileSync(here('../pages/scenarios.md'), 'utf8');
const TABLES = ['model_parts', 'model_arrivals', 'model_baseline'];
const GROUPS = { Dogs: ['Dog'], Cats: ['Cat'], 'All animals': null };

/** The SQL of one named query on the page, with its inputs filled in. */
function pageQuery(name, inputs) {
	const match = page.match(new RegExp('```sql ' + name + '\\n([\\s\\S]*?)```'));
	assert.ok(match, `query ${name} is on the page`);
	return match[1]
		.replaceAll('${inputs.arrivals}', String(inputs.arrivals))
		.replaceAll('${inputs.leaving}', String(inputs.leaving))
		.replaceAll('${inputs.group.value}', inputs.group);
}

async function connect() {
	const connection = await (await DuckDBInstance.create(':memory:')).connect();
	await connection.run('create schema austin');
	for (const table of TABLES) {
		const path = here(`../sources/austin/${table}.csv`);
		await connection.run(`create table austin.${table} as select * from read_csv('${path}')`);
	}
	return connection;
}

async function rows(connection, sql) {
	return (await connection.runAndReadAll(sql)).getRowObjects();
}

/** Day-by-day walk forward, as in shelter_flow/forecast.py, with arrivals and leaving rates scaled. */
function walkForward(parts, arrivals, group, arriveScale, leaveScale) {
	const totals = new Array(56).fill(0);
	const names = [...new Set(parts.map((row) => row.part))];
	for (const name of names) {
		const rowsOfPart = parts.filter((row) => row.part === name);
		if (GROUPS[group] && !GROUPS[group].includes(rowsOfPart[0].species)) continue;
		rowsOfPart.sort((a, b) => Number(a.days_here) - Number(b.days_here));
		let present = rowsOfPart.map((row) => Number(row.here));
		const leave = rowsOfPart.map((row) => Math.min(Number(row.leave_rate) * leaveScale, 1));
		const coming = arrivals
			.filter((row) => row.part === name)
			.sort((a, b) => Number(a.day_ahead) - Number(b.day_ahead))
			.map((row) => Number(row.arrivals) * arriveScale);
		for (let day = 0; day < 56; day++) {
			const older = [coming[day], ...present.slice(0, -1)];
			older[older.length - 1] += present[present.length - 1];
			present = older.map((count, age) => count * (1 - leave[age]));
			totals[day] += present.reduce((sum, count) => sum + count, 0);
		}
	}
	return totals;
}

test('at 100% and 100% the page reproduces the Python forecast for every group and day', async () => {
	const connection = await connect();
	const baseline = await rows(connection, 'select * from austin.model_baseline');
	for (const group of Object.keys(GROUPS)) {
		const result = await rows(connection, pageQuery('scenario_path', { arrivals: 100, leaving: 100, group }));
		assert.equal(result.length, 56);
		for (const row of result) {
			const expected = baseline.find((b) => b.group === group && Number(b.day_ahead) === Number(row.day_ahead));
			assert.ok(Math.abs(Number(row.scenario) - Number(expected.forecast)) < 1e-6,
				`${group} day ${row.day_ahead}: ${row.scenario} against ${expected.forecast}`);
		}
	}
});

test('any scenario equals the day-by-day walk forward with the same scaling', async () => {
	const connection = await connect();
	const parts = await rows(connection, 'select * from austin.model_parts');
	const arrivals = await rows(connection, 'select * from austin.model_arrivals');
	for (const [arrive, leave] of [[50, 100], [150, 100], [100, 50], [100, 150], [120, 80], [0, 100]]) {
		for (const group of Object.keys(GROUPS)) {
			const sql = pageQuery('scenario_path', { arrivals: arrive, leaving: leave, group });
			const result = await rows(connection, sql);
			const walked = walkForward(parts, arrivals, group, arrive / 100, leave / 100);
			result.forEach((row, i) =>
				assert.ok(Math.abs(Number(row.scenario) - walked[i]) < 1e-6,
					`${group} at ${arrive}%/${leave}%, day ${i + 1}: ${row.scenario} against ${walked[i]}`));
		}
	}
});

test('more arrivals mean more animals, faster leaving means fewer', async () => {
	const connection = await connect();
	const at = async (arrivals, leaving) =>
		(await rows(connection, pageQuery('scenario_path', { arrivals, leaving, group: 'All animals' })))
			.map((row) => Number(row.scenario));
	const base = await at(100, 100);
	const more = await at(110, 100);
	const faster = await at(100, 110);
	base.forEach((value, i) => {
		assert.ok(more[i] > value);
		assert.ok(faster[i] < value);
	});
});

test('the dashboard tables hold counts only: no animal IDs, names or per-animal rows', () => {
	const folder = here('../sources/austin/');
	for (const file of readdirSync(folder).filter((name) => name.endsWith('.csv'))) {
		const text = readFileSync(folder + file, 'utf8');
		const header = text.split('\n')[0].toLowerCase().split(',');
		for (const banned of ['animal_id', 'name', 'breed', 'intake_row', 'outcome_row']) {
			assert.ok(!header.includes(banned), `${file} has no ${banned} column`);
		}
		assert.ok(!/\bA\d{6}\b/.test(text), `${file} holds no Austin animal ID`);
	}
});
