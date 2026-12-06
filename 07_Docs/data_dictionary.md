# Data Dictionary and Data Model

## Star schema

```
                     Dim_Year (Year)
                         |
Dim_PopulationType -- Fact_UNHCR_Population -- Dim_AgeGroup
                      |  (AsylumISO3: active)
                      |  (OriginISO3: inactive, used with USERELATIONSHIP)
                      v
                  Dim_Country (ISO3)  <-- Fact_IDMC_Displacement --> Dim_Year
                      ^        ^
                      |        +-- Fact_IPC_FoodInsecurity
                      +-- Fact_IPC_Phase --> Dim_IPCPhase
```

All relationships are many-to-one with single-direction filtering from dimension to fact.
`DQ_*` tables are disconnected and are used only on the Data Quality page.

## Fact tables

### Fact_UNHCR_Population (186,217 rows)
| Column | Type | Description |
|---|---|---|
| PeriodLabel | text | `End-2015` ... `End-2025`, `Mid-2026` |
| Year | int | Reporting year (2026 = mid-year snapshot) |
| PeriodType | text | `End-year` or `Mid-year` |
| PeriodDate | date | Last day of the reporting period |
| AsylumISO3 | text | Country of asylum (host), ISO3 |
| OriginISO3 | text | Country of origin, ISO3 (`STA` = stateless, `UKN` = unknown) |
| PopTypeCode | text | UNHCR population type code (see Dim_PopulationType) |
| Sex | text | Female, Male, Unspecified |
| AgeGroup | text | 0-4, 5-11, 12-17, 18-59, 60+ years, Unspecified |
| Population | int | Number of people |

### Fact_IDMC_Displacement (3,359 rows)
| Column | Type | Description |
|---|---|---|
| ISO3 | text | Country / territory (`AB9` = Abyei Area) |
| Year | int | 2015-2025 |
| Cause | text | Conflict or Disaster |
| Metric | text | `IDPs (stock)` = people displaced at 31 Dec; `New displacements (flow)` = movements during the year |
| Value | int | Rounded figure (as published in GRID) |
| ValueRaw | int | Unrounded figure |

Stock and flow must never be added together. Missing figures are not stored as zero.

### Fact_IPC_FoodInsecurity (39 rows)
One row per country analysis: `System` (IPC or CH), `CoveragePct` (share of the national
population analysed), `PeriodFrom` / `PeriodTo` (analysis validity), population in Phase 1-5,
`Phase3Plus` (= Phase 3 + 4 + 5) and `Phase3PlusShare` (Phase 3+ / analysed population).

### Fact_IPC_Phase (195 rows)
Long version of the phase columns: `ISO3`, `PhaseCode` (Phase1-Phase5), `Population`.

## Dimension tables
| Table | Key | Main attributes |
|---|---|---|
| Dim_Country (231) | ISO3 | Country, Region (UNHCR regions), MapName (for map geocoding), InIPC, IsAggregate |
| Dim_Year (12) | Year | YearLabel (`2026 (mid-year)` for the mid-year snapshot) |
| Dim_PopulationType (14) | PopTypeCode | PopulationType, PopGroup, PopSubGroup, DataSource, SortOrder |
| Dim_AgeGroup (6) | AgeGroup | AgeSort, AgeBand (Children / Adults / Older / Unspecified) |
| Dim_IPCPhase (5) | PhaseCode | PhaseNumber, PhaseName, IsPhase3Plus, PhaseColor (official IPC colours) |

## UNHCR population type codes
| Code | Meaning |
|---|---|
| REF_UNHCR | Refugees under UNHCR's mandate (incl. refugee-like situations) |
| REF_UNRWA | Palestine refugees under UNRWA's mandate |
| OIP | Other people in need of international protection |
| ASY | Asylum-seekers |
| IDP_UNHCR | IDPs protected / assisted by UNHCR |
| RDP | IDP returnees |
| RET | Refugee returnees |
| STA / STA_D / STA_ND | Stateless people (total / displaced / non-displaced) |
| NAT | Naturalized refugees |
| RASP | Resettlement arrivals and complementary pathways |
| OOC | Others of concern to UNHCR |
| HST | Host community |
| IDP_IDMC | IDMC figures re-published by UNHCR - **removed** (IDMC is used directly) |
