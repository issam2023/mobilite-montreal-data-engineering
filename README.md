# Sprint 2 — Mobilité Montréal: BIXI + Weather Data Pipeline

**Course:** 420-977-VA · AI Development Project · LEA.EU Data Science & AI · Vanier College  
**Instructor:** Steve Ataky, Ph.D.  
**Student:** Abdelhafid Masmi  
**Deployment scope:** Local Fedora Linux deployment, approved by the instructor. Cloud deployment is not claimed.

## 1. Project objective

Build a repeatable batch pipeline that combines BIXI open trip data from three historical schema eras with hourly Montréal weather from the Open-Meteo archive. The pipeline implements Bronze, Silver, and Gold layers, schema adaptation, quality checks, idempotent Gold loads, and season-to-season drift analysis.

## 2. Implemented architecture and storage

The submitted run uses local storage:

- **Sources:** BIXI seasonal CSV files and Open-Meteo hourly weather JSON.
- **Bronze:** original BIXI/weather files under `data/bronze/`; manifest, raw-weather, DQ, and run records use the local JSONL fallback under `data/bronze/_mongo_fallback/`.
- **Silver:** cleaned, validated Parquet under `data/silver/rides/season=YYYY/month=MM/` and `data/silver/weather/`.
- **Gold:** SQLite database at `data/gold.db`. SQLite table names use underscores (for example, `gold_daily_rides`) because SQLite does not support PostgreSQL schemas.
- **Consumers:** the Streamlit dashboard reads the local Gold SQLite database.

The code also contains optional MongoDB and PostgreSQL backends selected through environment variables. Those remote services were not used for the submitted local run. The pipeline Dockerfile is provided as a container build option; the included Compose file runs the Streamlit dashboard locally. No Cloud Run, Cloud Scheduler, Compute Engine, or GCP deployment is claimed.

See [`docs/architecture.svg`](docs/architecture.svg) and [`docs/deploy_guide.md`](docs/deploy_guide.md).

## 3. Repository layout

```text
.
├── data/
│   ├── bronze/                 # raw BIXI/weather and local JSONL operational records
│   ├── silver/                 # cleaned Parquet partitions
│   └── gold.db                 # local SQLite marts and operational tables
├── docs/                       # assignment brief, roadmap, architecture, deployment guide
├── notebooks/
│   ├── 00_student_template.ipynb
│   ├── pipeline_walkthrough.ipynb
│   └── pipeline_walkthrough_executed.ipynb
├── sql/schema.sql              # PostgreSQL reference DDL (optional backend)
├── src/                        # bronze, schema registry, silver, gold, drift, orchestration
├── streamlit_app/app.py        # dashboard
├── tests/test_pipeline.py
├── Dockerfile                  # optional pipeline container image
├── Dockerfile.dashboard       # Streamlit dashboard image
└── docker-compose.dashboard.yml
```

## 4. Environment and local setup

The submitted execution was performed on Fedora Linux in the `vanier-sprint1` Conda environment with Python 3.12.16.

```bash
conda activate vanier-sprint1
cd "$HOME/Projects/Mobilite_Montreal/Sprint-2 - Data Engineering"
pip install -r requirements.txt
```

No cloud credentials are required for the local fallback. If `MONGODB_URI` is empty, the Bronze operational store uses JSONL. If `DATABASE_URL` is empty, Gold uses SQLite at `data/gold.db`. Do not commit credentials or a populated `.env` file.

## 5. Run the pipeline

From the project root, with the environment activated:

```bash
# Process local BIXI files and already-downloaded weather JSON without fetching weather
python -m src.run_pipeline --season 2021 --skip-weather
python -m src.run_pipeline --season 2023 --skip-weather
python -m src.run_pipeline --season 2024 --skip-weather

# Drift reports from the processed Silver seasons
python -m src.run_pipeline --drift 2021 2023
python -m src.run_pipeline --drift 2023 2024

# Run tests and syntax compilation
python -m pytest -q -rs
python -m py_compile src/*.py tests/*.py streamlit_app/app.py
```

For a new season, obtain the BIXI source files and process them using the documented downloader and pipeline. A weather-enabled run requires internet access to the Open-Meteo archive API. The `--sample` option processes files already present in the Bronze directories; it does not generate instructor sample data.

## 6. Submitted execution evidence

The executed notebook and local Gold database record the following results for seasons 2021, 2023, and 2024:

| Season | BIXI input rows | Silver output rows |
|---:|---:|---:|
| 2021 | 5,566,351 | 5,481,219 |
| 2023 | 11,790,840 | 11,523,690 |
| 2024 | 13,275,326 | 13,028,484 |
| **Total** | **30,632,517** | **30,033,393** |

The review ZIP is intentionally compact: it includes the Gold database and one representative Silver ride partition for each season, not the complete multi-gigabyte Bronze/Silver datasets. The complete datasets remain in the original Fedora project folder. Copy the full `data/` directory from that project into the final submission repository if the instructor expects all raw and cleaned partitions to be submitted.

Gold SQLite table row counts recorded in the executed run:

| Gold mart | Rows |
|---|---:|
| `gold_daily_rides` | 851 |
| `gold_hourly_profile` | 72 |
| `gold_station_day` | 543,243 |
| `gold_weather_daily` | 732 |

Two consecutive Gold reloads were checked; all four Gold mart row counts remained unchanged. Two drift comparisons are included: 2021→2023 and 2023→2024. Interpret station-mix changes cautiously because station keys differ between historical code-based and newer name-based formats. Observed association between weather and rides does not establish causation.

### Automated test result

The student's Fedora environment returned:

```text
6 passed, 1 skipped
SKIPPED [1] tests/test_pipeline.py:69: ground truth not distributed
```

The skipped test is conditional on `tests/ground_truth/ground_truth_sprint2.json`, which was not distributed. The skip is disclosed rather than bypassed. Python syntax compilation completed without errors.

## 7. Local dashboard

The dashboard is a separate Streamlit service and reads `data/gold.db`. Start it with Docker Compose from the project root:

```bash
docker compose -f docker-compose.dashboard.yml up --build
```

Then open `http://localhost:8502`. The Compose file mounts `./data` read-only into the dashboard container. This is a local dashboard deployment; it is not a cloud deployment.

## 8. Design decisions

1. **Keep large ride facts out of MongoDB.** Parquet is used for analytical ride data; the Bronze operational fallback stores manifests and raw API/operational records.
2. **Partition Silver by season and month.** This keeps the normalized ride dataset organized for incremental reads and reprocessing.
3. **Stop on unknown schemas.** An unrecognized header raises `SchemaDriftError` instead of silently assigning incorrect columns.
4. **Use delete-and-reload logic for Gold partitions.** Re-running the same source partitions should replace, not duplicate, their aggregates; the notebook records the repeated-load count check.
5. **Apply quality gates before publishing trusted Silver output.** Invalid data should stop processing or be recorded through explicit cleaning rules rather than silently pass.

## 9. Data sources, licences, and privacy

- BIXI Montréal open data: CC BY 4.0; attribute the Ville de Montréal source when redistributing derived material.
- Open-Meteo archive API: CC BY 4.0.
- The pipeline uses trip and weather datasets; no direct personal identifiers are required for the analytical marts. Do not attempt to infer rider identity or trip purpose.

## 10. Known limitations

See [`LIMITATIONS.md`](LIMITATIONS.md). Important limitations include the loss of member/non-member information in newer source eras, station-key comparability across eras, and the inability to infer causal weather effects from observational data.
