# Verify log

## 2026-12-12 — fresh clone, end to end

Commands run in a fresh clone with no pre-existing data:

```bash
uv sync
uv run python -m university_analytics.run_pipeline --year 2023
uv run pytest
uv run ruff check src tests
```

Result: bronze pulled all seven IPEDS components (directory 6,163;
enrollment 115,156; completions 303,292; admissions 1,972; financial
aid 5,653; finance 1,916; graduation rates 51,368 rows); silver built
seven conformed tables with grain/key/referential data tests passing;
gold built institution profile (6,163 rows) and completions by program
(282,322 rows). pytest 5 passed. Ruff clean.
