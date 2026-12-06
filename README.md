# Global Humanitarian Crisis Analysis
### Internal displacement, refugees and acute food insecurity worldwide (2015 - 2026)

An end-to-end data analysis project that combines three humanitarian data sources —
**UNHCR** (refugees and asylum-seekers), **IDMC** (internally displaced people) and
**IPC / Cadre Harmonisé** (acute food insecurity) — into one Excel workbook and a
6-page interactive Power BI dashboard.

![Overview](06_Assets/screenshots/01_overview.jpg)

---

## Key findings

| Indicator | Value | Period / source |
|---|---:|---|
| Refugees under UNHCR's mandate | **28.5M** | Mid-2026 (preliminary), UNHCR |
| Asylum-seekers | **8.6M** | Mid-2026, UNHCR |
| IDPs - conflict & violence | **68.9M** | End-2025, IDMC |
| IDPs - disasters | **13.6M** | End-2025, IDMC |
| People in IPC/CH Phase 3+ (crisis or worse) | **181.1M** | Current analyses (Apr 2026 - Apr 2027) |
| People in Phase 5 (catastrophe) | **90.0K** | Nigeria and Sudan |

- Conflict IDPs rose 80% from 40.8M (2015) to a peak of 73.6M (2024), then fell 6.4% in 2025.
- Sudan has the most conflict IDPs (9.1M) **and** 59% of its analysed population is in Phase 3+ — the clearest overlap of displacement and hunger.
- Nigeria (36.9M) and DR Congo (28.8M) have the largest number of people in Phase 3+; the State of Palestine (Gaza Strip) has the highest share (67%).
- Disasters cause about as many new displacements per year as conflict (29.9M vs 32.4M in 2025), led by the Philippines, China and Pakistan.
- Among refugees with sex/age data (end-2025): 49.6% are women and girls and 34.4% are children.

## Dashboard pages
| Page | What it answers |
|---|---|
| **Overview** | Headline KPIs, IDP trend 2015-2025, top-10 countries for each crisis |
| **Refugees & Asylum** | Where refugees are hosted (map), countries of origin, age and sex, trend |
| **Internal Displacement** | Stock vs new displacements by cause, top countries, regions, YoY change |
| **Food Insecurity** | Population by IPC phase for all 39 countries (official IPC colours), severity ranking |
| **Crisis Nexus** | Hunger severity vs displacement scatter and a country crisis profile |
| **Data Quality & Method** | Coverage check vs official totals, methodology and limitations |

Year and Region slicers update KPIs and rankings; trend charts always show the full period.
Measures pick the latest available period automatically (Mid-2026 for UNHCR, 2025 for IDMC).

| | |
|---|---|
| ![Refugees](06_Assets/screenshots/02_refugees.jpg) | ![IDPs](06_Assets/screenshots/03_internal_displacement.jpg) |
| ![Food](06_Assets/screenshots/04_food_insecurity.jpg) | ![Nexus](06_Assets/screenshots/05_crisis_nexus.jpg) |

## Project workflow
1. **Project setup** - folder structure below; raw files kept untouched.
2. **Data understanding** - profiled columns, types, years, countries, nulls and duplicates.
3. **UNHCR cleaning** - removed 48 exact duplicates and constant columns, excluded `IDP_IDMC` rows (avoids double counting with IDMC), standardised labels, split period into year + end-year / mid-year.
4. **IDMC cleaning** - reshaped to long format, keeping **stock** (IDPs at 31 Dec) and **flows** (new displacements) as separate metrics; blanks kept as "not reported".
5. **IPC/CH cleaning** - removed footer notes, parsed numbers, mapped countries to ISO3, validated Phase 3+ = Phase 3 + 4 + 5.
6. **Data quality** - duplicates, missing values, orphan keys and totals compared with official figures (see `07_Docs/data_quality_report.md`).
7. **Data modelling** - star schema with 4 fact tables and 5 dimensions linked through `Dim_Country` (ISO3).
8. **DAX** - 66 measures (selected-period logic, USERELATIONSHIP for country of origin, RANKX top-10s, YoY %, KPI formatting).
9. **Dashboard** - 6 pages, custom theme in UNHCR / WFP brand blues and official IPC phase colours.
10. **Testing** - every KPI re-calculated independently in Python and matched to the dashboard.
11. **Documentation** - this README, data dictionary, DAX reference and data-quality report.

## Data quality - read before using the numbers
| Check (end-2024) | In dataset | Official | Coverage |
|---|---:|---:|---:|
| Conflict IDPs (IDMC) | 73,570,200 | 73.5M | 100% |
| Palestine refugees (UNRWA) | 5,914,401 | 5.9M | 100% |
| Asylum-seekers | 5,975,258 | 8.4M | 71% |
| Refugees under UNHCR mandate | 15,966,303 | 31.0M | 52% |

The UNHCR extract used here contains only the *National disaggregate* reporting type, so several
large host countries (e.g. Uganda, Pakistan, Lebanon, Sudan, Bangladesh, Ethiopia) are missing for
2018-2025. The Mid-2026 snapshot is the most complete period and drives the refugee KPIs; the trend
chart carries a caution note. Downloading the full Refugee Data Finder extract and re-running the
scripts fixes this. Official totals: UNHCR *Global Trends 2024*.

## Repository structure
```
Global_Humanitarian_Analysis/
├── 01_Raw_Data/          original downloads (UNHCR, IDMC, IPC/CH); the 54 MB UNHCR file is gzipped
├── 02_Scripts/
│   ├── 01_clean_and_model.py        cleaning, validation, star schema, DQ report
│   ├── 02_build_excel.py            Excel workbook with live formulas and charts
│   └── 03_build_powerbi_project.py  Power BI project (TMDL model + PBIR report)
├── 03_Clean_Data/        fact, dimension and data-quality tables (CSV)
├── 04_Excel/             Global_Humanitarian_Analysis.xlsx
├── 05_PowerBI/           .pbix and .pbip (source-controlled) versions of the dashboard
├── 06_Assets/            logos and dashboard screenshots
└── 07_Docs/              data dictionary, DAX measures, data-quality report
```

## How to reproduce
```bash
pip install pandas openpyxl pillow
python 02_Scripts/01_clean_and_model.py      # clean data + data-quality report
python 02_Scripts/02_build_excel.py          # Excel workbook
python 02_Scripts/03_build_powerbi_project.py  # Power BI project files
```
Open `05_PowerBI/Global_Humanitarian_Analysis.pbix` (or the `.pbip`) in Power BI Desktop.
If the project folder is not `D:\Global_Humanitarian_Analysis`, change the `DataFolder`
parameter (Transform data > Manage parameters) and refresh. The map on the Refugees page uses
Azure Maps and appears after signing in to Power BI Desktop.

## Tools
Python (pandas, openpyxl) · Excel · Power BI Desktop (Power Query, DAX, TMDL/PBIR project format)

## Sources and licences
- UNHCR Refugee Data Finder - https://www.unhcr.org/refugee-statistics/
- IDMC Global Internal Displacement Database (CC BY-NC 4.0) - https://www.internal-displacement.org/database/displacement-data/
- IPC / Cadre Harmonisé - https://www.ipcinfo.org/
- UNHCR Global Trends 2024 (official totals used for validation)

Logos belong to their organisations and are used only to attribute the data sources.

---
**Mohamed Salih** - Data Analyst, Riyadh · salihmohamed169@gmail.com
