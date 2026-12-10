<script>
	import '@evidence-dev/tailwind/fonts.css';
	import '../app.css';
	import { EvidenceDefaultLayout } from '@evidence-dev/core-components';
	export let data;
</script>

<svelte:head>
	<meta name="description" content="How many animals will Austin Animal Center be caring for in two, four and eight weeks? A forecast tested against simple guesses on 2020 to 2025, built from public records." />
</svelte:head>

<EvidenceDefaultLayout {data} title="Austin shelter capacity" logo="/logo.svg" homePageName="Overview" maxWidth="1120" neverShowQueries={true} hideTOC={true}>
	<slot slot="content" />
</EvidenceDefaultLayout>

<style>
	:global(article.markdown h1.markdown) {
		font-size: 2.1rem;
		line-height: 1.15;
		letter-spacing: -0.02em;
		font-weight: 650;
		margin-top: 0.5rem;
		margin-bottom: 1rem;
	}
	:global(article.markdown h2.markdown) {
		font-size: 1.35rem;
		letter-spacing: -0.01em;
		font-weight: 620;
		margin-top: 3rem;
		padding-top: 1.25rem;
		border-top: 1px solid var(--base-300);
	}
	:global(article.markdown h3.markdown) {
		font-size: 1.05rem;
		font-weight: 620;
		margin-top: 2rem;
	}
	:global(article.markdown p.markdown),
	:global(article.markdown li.markdown) {
		line-height: 1.7;
		max-width: 46rem;
	}
	:global(.lede) {
		font-size: 1.15rem;
		line-height: 1.65;
		max-width: 46rem;
		color: var(--base-content-muted);
		margin-bottom: 1.75rem;
	}
	:global(.kicker) {
		font-size: 0.75rem;
		font-weight: 650;
		letter-spacing: 0.08em;
		text-transform: uppercase;
		color: var(--primary);
		margin-bottom: 0.25rem;
	}
	:global(.label-row) {
		display: flex;
		flex-wrap: wrap;
		gap: 0.5rem;
		margin: 0.5rem 0 1.25rem;
	}
	:global(.label) {
		display: inline-flex;
		align-items: center;
		gap: 0.4rem;
		font-size: 0.78rem;
		font-weight: 600;
		padding: 0.2rem 0.65rem;
		border-radius: 999px;
		border: 1px solid var(--base-300);
		background: var(--base-100);
	}
	:global(.label::before) {
		content: '';
		width: 0.55rem;
		height: 0.55rem;
		border-radius: 999px;
		background: currentColor;
	}
	:global(.label.symbol::before) { display: none; }
	:global(.label.observed) { color: #3f4b57; }
	:global(.label.forecast) { color: #2b5c8a; }
	:global(.label.guess) { color: #8c826d; }
	:global(.label.scenario) { color: #b8691f; }
	:global([data-theme='dark'] .label.observed) { color: #cdd5dd; }
	:global([data-theme='dark'] .label.forecast) { color: #7fb0dc; }
	:global([data-theme='dark'] .label.guess) { color: #cbc4b2; }
	:global([data-theme='dark'] .label.scenario) { color: #e3a15f; }
	:global(.note) {
		font-size: 0.85rem;
		line-height: 1.6;
		color: var(--base-content-muted);
		max-width: 46rem;
		margin-top: 0.5rem;
	}
	:global(.card-grid) {
		display: grid;
		grid-template-columns: repeat(auto-fit, minmax(15rem, 1fr));
		gap: 1rem;
		margin: 1.25rem 0 0.5rem;
	}
	:global(.card-grid.two) {
		grid-template-columns: repeat(auto-fit, minmax(18rem, 1fr));
	}
	:global(.card) {
		border: 1px solid var(--base-300);
		border-radius: 0.75rem;
		padding: 1rem 1.1rem;
		background: var(--base-100);
	}
	:global(.card h4) {
		font-weight: 620;
		margin-bottom: 0.35rem;
	}
	:global(.card p) {
		font-size: 0.9rem;
		line-height: 1.55;
		color: var(--base-content-muted);
	}
	:global(.card a) {
		color: var(--primary);
		font-weight: 600;
	}
</style>
