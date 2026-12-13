# University Analytics engine

A peer benchmarking engine on public IPEDS data (NCES), built by
Kyree Sullivan. It replaced Power BI and Tableau with an open lakehouse
and Superset serving layer, giving institutional research staff, VPs,
and directors business intelligence across enrollment, admissions,
completions, finance, financial aid, and graduation rates — every
institution benchmarked against its peers.

All data is public IPEDS complete data files. No internal institutional
data is used anywhere in this repo.

## Architecture

```mermaid
flowchart LR
    A[IPEDS complete data files] --> B[Bronze: raw + manifest]
    B --> C[Silver: conformed tables]
    C --> D[Gold: BI marts + peer medians]
    D --> E[DuckDB]
    E --> F[Superset dashboards]
```

Phase 1: the scripted IPEDS pull into bronze — all seven components
land untouched with a manifest (source URL, rows, SHA-256).

Phase 2: silver conformed tables in DuckDB, one per component at a
documented grain keyed by UNITID and year, with grain, key, and
referential data tests that fail the build.

Phase 3: gold BI marts — one institution profile row per institution
with enrollment, admissions funnel rates, awards, aid/net price, and
finance per student, each beside its peer-group median (sector + level
+ control), plus completions by program. Dashboards follow in Phase 4.

## Run it

```bash
uv sync
uv run python -m university_analytics.pull_ipeds --year 2023
uv run python -m university_analytics.build_silver --year 2023
uv run python -m university_analytics.build_gold
uv run pytest
```

Bronze downloads are reproducible and gitignored; the manifest is
regenerated on every pull.

## Serving layer

Superset + DuckDB via Docker:

```bash
cp .env.example .env   # set a long random SUPERSET_SECRET_KEY
docker compose up
```

## Security and compliance

Public IPEDS aggregates only — no PII, no student records (FERPA), no
health data (HIPAA), no internal institutional data, no secrets in git.
See `SECURITY.md` and `docs/data-inventory.md`.

## License

MIT. See `LICENSE`.
