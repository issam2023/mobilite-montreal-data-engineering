# Sprint 2 · Data Engineer — Mobilité Montréal: the BIXI + weather pipeline

**420-977-VA · AI Development Project · LEA.EU Data Science & AI · Vanier College** · Instructor: Steve Ataky, Ph.D.

Studio Mobilité is building the City of Montréal's mobility data platform. First sources: **BIXI open trip data**
(one file per season since 2014, in **three incompatible formats**) and **hourly weather** from the Open-Meteo
archive API. You build the monthly pipeline — bronze (files + MongoDB) → silver (uniform parquet, validated) →
gold (PostgreSQL marts) — idempotent, gated, drift-aware, scheduled on GCP with and without Docker.

Read `docs/Sprint2_Brief_Mobilite_Montreal.pdf` first: problem, requirements per layer, deliverables, and rubric.

## Package contents

```
sprint2/
├── README.md · requirements.txt · .env.example (create from the supplied student template) · Dockerfile
├── src/
│   ├── config.py            paths, env, constants (timezone, silver schema)
│   ├── storage.py           MongoDB (Atlas) or JSONL fallback · Neon PostgreSQL or SQLite fallback
│   ├── schema_registry.py   era detection (era_a / era_b / era_c), adapters → uniform schema, SchemaDriftError
│   ├── bronze.py            file manifest (sha256), Open-Meteo fetch, weather_raw, run log
│   ├── silver.py            cleaning rules with counts, pandera gates, parquet partitions, weather tidy-up
│   ├── gold.py              marts (daily_rides, hourly_profile, station_day, weather_daily, ops.*) — delete-insert loads
│   ├── drift.py             schema drift · KPI continuity · PSI/KS distribution drift → ops.drift_report
│   ├── run_pipeline.py      the CLI the scheduler calls (exit 0 ok / 1 stopped)
│   ├── download_bixi.py     real data: discovers the season zips on bixi.com and downloads them
│   └── make_sample_data.py  INSTRUCTOR ONLY — not included in the student package
├── sql/schema.sql           gold + ops DDL for Neon
├── tests/                   pytest (registry, cleaning rules, PSI; instructor ground-truth test is skipped when absent)
├── notebooks/
│   ├── 00_student_template.ipynb
│   └── 01_solution_pipeline_walkthrough.ipynb   INSTRUCTOR ONLY — executed end to end on the sample
├── docs/
│   ├── Sprint2_Brief_Mobilite_Montreal.pdf · architecture.svg · deploy_guide.md
└── tools/                   build scripts for notebooks and brief (instructor)
```

## Quick start (students)

```bash
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env            # fill MONGODB_URI (Atlas) and DATABASE_URL (Neon); leave empty to run fully local
cp .env.example .env            # optional; leave values blank for local JSONL + SQLite fallback
# Student package does not include the instructor sample-data archive or generator.
# Run tests first; the instructor-only ground-truth test is automatically skipped when absent.
pytest -q
# For a real-data run (requires internet), download BIXI seasons first; see below.
jupyter lab notebooks/00_student_template.ipynb
```

Without credentials the pipeline uses `data/bronze/_mongo_fallback/*.jsonl` and `data/gold.db` (SQLite) — same
code, same tables. With Atlas + Neon it writes there. The student ZIP does not contain `sprint2_sample_data.zip`,
`src/make_sample_data.py`, or instructor ground-truth files; do not expect `--sample` to work until sample files
are provided by the instructor or you have populated the bronze folders. Create the Postgres schemas once: `psql "$DATABASE_URL" -f sql/schema.sql`
(or let pandas create the tables on first load; the DDL is the reference).

Real data (needs internet): `python -m src.download_bixi --seasons 2021 2023 2024` then
`python -m src.run_pipeline --season 2023` (fetches weather Apr–Nov, processes the 2023 files).

## Instructor notes

- The sample replicates the real formats exactly (column names, `Code` quirk in 2019, `emplacement_pk_*` in 2021,
  epoch-ms UTC in 2022+), so pipelines written against it run unchanged on the real downloads.
- Planted defects and drift, with counts: `tests/ground_truth/ground_truth_sprint2.json`. Do not distribute it,
  `src/make_sample_data.py`, or the solution notebook.
- Solution verified from a fresh copy: make_sample_data → run_pipeline → pytest (7 passed) → executed notebook, zero errors.
- Free tiers: Atlas M0 (512 MB) holds manifests, JSON and logs comfortably; rides never go to Mongo. Neon free tier holds the
  marts (~0.5 M rows for four sample seasons; real seasons add ~0.3 M `station_day` rows each).

## Data licences

BIXI Montréal open data — CC BY 4.0 (Ville de Montréal open-data portal). Open-Meteo — CC BY 4.0. Neither contains personal data.
