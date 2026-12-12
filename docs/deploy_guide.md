# Local deployment and operations guide (Fedora Linux)

## Deployment status

The instructor approved a local deployment for this project. The submitted implementation runs on Fedora Linux. This guide documents the local implementation and does not represent a completed GCP deployment.

| Component | Submitted local implementation | Evidence/location |
|---|---|---|
| Runtime | Fedora Linux, Conda environment `vanier-sprint1`, Python 3.12.16 | Student terminal execution |
| Orchestration | Manual CLI invocation of `python -m src.run_pipeline` | `src/run_pipeline.py`, executed notebook |
| Bronze files | Local files in `data/bronze/` | Project data directory |
| Bronze operational records | JSONL fallback in `data/bronze/_mongo_fallback/` | `src/storage.py` |
| Silver | Parquet partitions in `data/silver/` | `src/silver.py` |
| Gold | SQLite database `data/gold.db` | `src/storage.py`, `src/gold.py` |
| Dashboard | Streamlit container via Docker Compose | `docker-compose.dashboard.yml` |
| Recurring schedule | Not configured; pipeline runs are manually triggered | Not claimed as completed |
| Cloud deployment | Not performed | Instructor-approved local scope |

## 1. Prepare the local environment

```bash
conda activate vanier-sprint1
cd "$HOME/Projects/Mobilite_Montreal/Sprint-2 - Data Engineering"
pip install -r requirements.txt
```

The project reads optional environment variables from the process environment and from a root `.env` file if present. Keep secrets out of source control. With `MONGODB_URI` unset, Bronze metadata uses JSONL. With `DATABASE_URL` unset, Gold uses SQLite. These are the backends used by the submitted local execution.

## 2. Run a season

```bash
python -m src.run_pipeline --season 2021 --skip-weather
python -m src.run_pipeline --season 2023 --skip-weather
python -m src.run_pipeline --season 2024 --skip-weather
```

`--skip-weather` avoids an API request and uses weather already present in the project. To fetch weather for a selected month, omit `--skip-weather` and supply a month:

```bash
python -m src.run_pipeline --season 2024 --month 6
```

This weather-enabled command requires internet access. The CLI returns exit code 0 for a successful run and exit code 1 for a stopped/failed run. The orchestration entry point is a CLI; no recurring scheduler was configured for the submitted project.

## 3. Recompute drift reports

```bash
python -m src.run_pipeline --drift 2021 2023
python -m src.run_pipeline --drift 2023 2024
```

## 4. Run automated checks

```bash
python -m pytest -q -rs
python -m py_compile src/*.py tests/*.py streamlit_app/app.py
```

Recorded student test result: **6 passed, 1 skipped**. The skipped test is `tests/test_pipeline.py:69`, with reason `ground truth not distributed`; it requires the instructor ground-truth file `tests/ground_truth/ground_truth_sprint2.json`. Do not remove the skip or claim seven passing tests.

## 5. Start the local dashboard (optional)

The included Compose file starts the Streamlit dashboard only. It mounts the project `data/` directory read-only:

```bash
docker compose -f docker-compose.dashboard.yml up --build
```

Open `http://localhost:8502`. Stop it with `Ctrl+C`, or run `docker compose -f docker-compose.dashboard.yml down` from another terminal.

The root `Dockerfile` builds a pipeline image, but the submitted orchestration evidence is the local Fedora CLI run. Do not describe the pipeline image as a deployed Cloud Run Job.

## 6. Operations and production work not completed

The following are recommendations, not completed deployment features:

- Configure a system scheduler only if recurring unattended runs are required; document schedule, timezone, logs, and failure notification.
- Back up `data/gold.db` and retain raw source files with checksums.
- Add centralized log retention and alerting for failed runs and quality gates.
- Move credentials to a secrets manager if remote services are introduced.
- If migrating to cloud infrastructure, test storage paths, credentials, retry semantics, and idempotency again in that target environment.

## 7. Idempotency evidence

The executed notebook reloads Gold twice from the existing Silver data and compares row counts for all four Gold marts. The recorded counts remain stable across the two consecutive loads. This is the evidence for the submitted local run; re-run the notebook after any changes to the transformation or load code.
