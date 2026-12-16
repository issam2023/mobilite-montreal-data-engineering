# Executive Summary — Mobilité Montréal Data Engineering

**Project:** Sprint 2 — Data Engineering  
**Platform:** Mobilité Montréal  
**Data source:** BIXI Montréal Open Data

## 1. Project Overview

This project develops a data engineering pipeline to process Montréal BIXI bike-sharing data and transform raw mobility records into structured datasets for analysis. The solution follows a Bronze, Silver, and Gold architecture, incorporating data ingestion, schema handling, data cleaning, quality checks, and analytical data marts.

## 2. Data Processing and Results

Three BIXI seasons were processed: **2021, 2023, and 2024**, covering data across the format changes around 2022.

| Metric | Result |
|---|---:|
| Total input records | 30,632,517 |
| Cleaned Silver records | 30,033,393 |
| Gold daily records | 851 |
| Gold hourly profile records | 72 |
| Gold station-day records | 543,243 |
| Automated tests passed | 6 |
| Tests skipped | 1 |

The pipeline successfully processed all three seasons. Data cleaning reduced the input from approximately 30.63 million to 30.03 million records.

## 3. Architecture and Implementation

The solution uses a Bronze–Silver–Gold architecture:

- **Bronze:** Ingests and stores source data and pipeline metadata.
- **Silver:** Applies schema adaptation, standardization, cleaning, and data quality checks.
- **Gold:** Produces analytical tables, including daily rides, hourly profiles, and station-day aggregates.

The project includes Python pipeline modules, SQL schemas, automated tests, Docker configuration, an executed Jupyter walkthrough, and architecture documentation.

## 4. Deployment and Validation

The pipeline was executed and validated locally in the Fedora environment. Gold analytical data is available in Neon, pipeline metadata is stored in MongoDB Atlas, and a Streamlit dashboard is deployed on Render.

The automated test suite completed with **6 passed and 1 skipped**. The executed notebook documents the workflow and its main implementation decisions.

## 5. Limitations and Next Steps

Full pipeline execution and scheduling have not yet been demonstrated as fully automated cloud workflows. Raw source data and local processing remain part of the current implementation. Further work includes completing and validating the proposed cloud orchestration paths, improving monitoring, and documenting operational deployment procedures.

## 6. Conclusion

The project demonstrates an end-to-end data engineering workflow using multiple BIXI seasons and more than 30 million input records. It provides a structured foundation for mobility data analysis through reproducible processing, quality validation, analytical data marts, and a deployed dashboard.
