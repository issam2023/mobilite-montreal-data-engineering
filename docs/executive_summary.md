# Executive Summary — Mobilité Montréal

**Sprint 2 — Data Engineering | 420-977-VA | Vanier College**

**Prepared by:** Abdelhafid Masmi  
**Professor:** Steve Ataky, Ph.D.

**Project links:**
- **GitHub:** https://github.com/issam2023/mobilite-montreal-data-engineering
- **Live dashboard:** https://mobilite-montreal-data-engineering.onrender.com

## 1. Project Overview

Mobilité Montréal is a data engineering project that processes BIXI bike-sharing data and historical weather information. Its goal is to provide clean, reliable data to help the City of Montréal understand bicycle usage and mobility patterns.

The pipeline follows a Bronze–Silver–Gold architecture, from raw data collection to cleaned datasets and analytical tables.

## 2. Results and Monthly Deliverables

Three real BIXI seasons were processed: **2021, 2023 and 2024**, covering the source-format changes around 2022.

| Metric | Result |
|---|---:|
| Input records | 30,632,517 |
| Cleaned Silver records | 30,033,393 |
| Gold daily records | 851 |
| Gold hourly profile records | 72 |
| Gold station-day records | 543,243 |
| Automated tests passed | 6 |
| Tests skipped | 1 |

The Gold layer provides daily rides with weather information, hourly usage profiles, station-day activity and daily weather summaries. These datasets support recurring monthly mobility reporting. Pipeline execution has been demonstrated locally; fully automated recurring cloud scheduling has not yet been completed.

## 3. What the Platform Monitors

The pipeline checks for source schema changes, missing values, duplicate records, invalid trip durations and coordinates, incomplete weather observations, and changes in ridership patterns. These checks help identify problems before unreliable data is used for analysis.

## 4. What the Platform Cannot Yet Answer

The available data cannot reliably explain why someone chooses BIXI, whether a bicycle or docking space was available at a specific moment, or whether weather directly caused a change in ridership. Station identifiers and membership information also vary across historical formats, so some year-to-year comparisons require caution.

## 5. Additional Data Requested from BIXI

To improve future analysis, the City should request:
- Stable native ride identifiers across data releases.
- Consistent station identifiers, including after 2022.
- Bicycle type information, including electric-bike indicators.
- Historical station capacity and bicycle availability.
- Station opening, closure, relocation and maintenance records.

## 6. Conclusion

The project demonstrates a reproducible data engineering workflow using more than 30 million BIXI records, data-quality validation, analytical data marts and an interactive dashboard. It provides a useful foundation for Montréal mobility analysis while documenting current limitations and future improvements.
