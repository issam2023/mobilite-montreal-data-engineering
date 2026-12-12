# Mobilité Montréal — BIXI & Weather Data Engineering Pipeline

**Course:** 420-977-VA · AI Development Project · LEA.EU Data Science & AI · Vanier College  
**Instructor:** Steve Ataky, Ph.D.  
**Student:** Abdelhafid Masmi  
**Deployment:** Local Fedora Linux — instructor-approved

A batch data engineering pipeline integrating Montréal BIXI trip records with hourly weather data. The project demonstrates schema adaptation, data quality controls, analytical transformations, idempotent loading, and data drift analysis across three BIXI seasons.

---

## Project Overview

The pipeline processes BIXI open trip data from 2021, 2023, and 2024, combines it with Montréal weather data, and organizes the results into three layers:

- **Bronze:** Original source files and operational records.
- **Silver:** Cleaned and validated Parquet datasets.
- **Gold:** Analytical marts stored in SQLite for dashboard consumption.

The implementation was executed locally on Fedora Linux, as approved by the instructor. This repository does not claim a completed GCP deployment.

## Architecture

![Mobilité Montréal data pipeline architecture](docs/architecture.svg)

| Layer | Implementation | Purpose |
|---|---|---|
| Sources | BIXI CSV and Open-Meteo weather JSON | Mobility and weather data |
| Bronze | Local files and JSONL operational records | Source preservation and operational records |
| Silver | Partitioned Parquet | Cleaning, normalization and validation |
| Gold | SQLite (`data/gold.db`) | Analytical marts |
| Consumer | Streamlit dashboard | Mobility and weather exploration |

See [Architecture](docs/architecture.svg) and the [Local deployment guide](docs/deploy_guide.md).

## Processing Results

Three BIXI seasons were processed:

| Season | Input rides | Silver rides |
|---|---:|---:|
| 2021 | 5,566,351 | 5,481,219 |
| 2023 | 11,790,840 | 11,523,690 |
| 2024 | 13,275,326 | 13,028,484 |
| **Total** | **30,632,517** | **30,033,393** |

### Gold Analytical Marts

| Gold table | Rows |
|---|---:|
| `gold_daily_rides` | 851 |
| `gold_hourly_profile` | 72 |
| `gold_station_day` | 543,243 |
| `gold_weather_daily` | 732 |

Two consecutive Gold reloads were checked. Row counts remained unchanged across all four marts, providing evidence of idempotent loading.

### Data Drift Analysis

Two season comparisons are included:

- **2021 → 2023:** Comparison across historical schema eras.
- **2023 → 2024:** Comparison within the newer schema era.

The analysis examines schema changes, ride duration, hourly patterns, station mix, weekday distribution, and daily volume. Station comparisons require caution because station identifiers differ across historical formats.

## Repository Structure

```text
.
├── docs/
│   ├── architecture.svg
│   ├── deploy_guide.md
│   ├── LOCAL_VALIDATION.txt
│   ├── Sprint2_Brief_Mobilite_Montreal.pdf
│   └── Sprint2_Roadmap_interactive.html
├── notebooks/
│   ├── 00_student_template.ipynb
│   └── pipeline_walkthrough_executed.ipynb
├── sql/
├── src/
├── streamlit_app/
├── tests/
├── .env.example
├── .gitignore
├── Dockerfile
├── Dockerfile.dashboard
├── docker-compose.dashboard.yml
├── LIMITATIONS.md
├── README.md
├── requirements.txt
└── requirements-dashboard.txt
```

## Local Setup

The submitted pipeline was executed on Fedora Linux using Python 3.12.16 in the Conda environment `vanier-sprint1`.

Activate the environment and install dependencies:

```bash
conda activate vanier-sprint1
pip install -r requirements.txt
pip install -r requirements-dashboard.txt
```

The local implementation uses:

- JSONL for Bronze operational records when `MONGODB_URI` is not configured.
- SQLite for Gold when `DATABASE_URL` is not configured.
- Local files for Bronze and Silver storage.

The `.env.example` file documents optional configuration. Never commit real credentials or a populated `.env` file.

## Run the Pipeline

The pipeline entry point is:

```bash
python -m src.run_pipeline --help
```

Use the available command-line options to select seasons, process weather data, and generate drift reports. See the executed notebook and [deployment guide](docs/deploy_guide.md) for the documented workflow.

## Run the Dashboard

Start the local Streamlit dashboard using Docker Compose:

```bash
docker compose -f docker-compose.dashboard.yml up --build
```

Open:

**http://localhost:8502**

The dashboard container mounts the local `data/` directory as read-only and reads the Gold SQLite database.

Stop the dashboard:

```bash
docker compose -f docker-compose.dashboard.yml down
```

The dashboard is locally containerized. The pipeline itself was executed through the Fedora command-line interface. No recurring scheduler or cloud deployment is claimed as completed.

## Tests and Validation

Run automated tests:

```bash
python -m pytest -q -rs
```

Run Python syntax compilation:

```bash
python -m py_compile src/*.py tests/*.py streamlit_app/app.py
```

Recorded Fedora test result:

```text
6 passed, 1 skipped
```

The skipped test is located at `tests/test_pipeline.py:69`. It requires `tests/ground_truth/ground_truth_sprint2.json`, which was not distributed. The test was not bypassed.

The executed notebook contains 25 cells and was verified with zero recorded execution errors.

See [LOCAL_VALIDATION.txt](docs/LOCAL_VALIDATION.txt) for the validation record.

## Design Decisions

1. **Parquet for analytical ride data:** Large ride datasets are stored in columnar Parquet files.
2. **Season and month partitioning:** Silver ride data is organized by season and month.
3. **Explicit schema adaptation:** Unknown source schemas raise a `SchemaDriftError` instead of being silently interpreted.
4. **Idempotent Gold loading:** Gold partitions are replaced during reloads to prevent duplicate aggregates.
5. **Quality gates before trusted output:** Cleaning rules and validation checks are applied before data is published to Silver.

## Data Sources and Licensing

- **BIXI Montréal open data:** CC BY 4.0.
- **Open-Meteo archive API:** CC BY 4.0.

Attribute the original data providers when redistributing derived material.

The analytical pipeline uses trip and weather data. It does not require direct personal identifiers and does not attempt to infer rider identity or trip purpose.

## Limitations and Future Improvements

The current datasets cannot establish why a rider chose BIXI, whether a bike was available at a particular moment, or whether weather caused a change in ridership.

Useful additional data would include:

- Stable ride identifiers across releases.
- Station identifier crosswalks across years.
- Bike type and e-bike indicators.
- Dock capacity and historical station availability.
- Station opening, closure, relocation, and maintenance records.
- Versioned data dictionaries and schema-change notices.

See [LIMITATIONS.md](LIMITATIONS.md) for further details.

---

**Project status:** Local pipeline executed and validated on Fedora Linux. This repository contains source code, documentation, dashboard, tests, and the executed notebook. Large raw and processed datasets are retained locally and excluded from ordinary Git version control.
