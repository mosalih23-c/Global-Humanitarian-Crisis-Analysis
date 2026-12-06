# DAX Measures

All measures live in the `_Measures` table of the semantic model (`05_PowerBI/...SemanticModel/definition/tables/_Measures.tmdl`).


## 0 Helpers

### Selected Year

Format: `0`

```dax
MAX ( Dim_Year[Year] )
```

### UNHCR Year Shown

Format: `0`

```dax
VAR sel = [Selected Year]
RETURN
    CALCULATE ( MAX ( Fact_UNHCR_Population[Year] ), REMOVEFILTERS ( Fact_UNHCR_Population ), REMOVEFILTERS ( Dim_Year ), Fact_UNHCR_Population[Year] <= sel )
```

### IDMC Year Shown

Format: `0`

```dax
VAR sel = [Selected Year]
RETURN
    CALCULATE ( MAX ( Fact_IDMC_Displacement[Year] ), REMOVEFILTERS ( Fact_IDMC_Displacement ), REMOVEFILTERS ( Dim_Year ), Fact_IDMC_Displacement[Year] <= sel )
```

### UNHCR Period Label

```dax
VAR y = [UNHCR Year Shown]
RETURN
    IF ( y = 2026, "Mid-2026 (latest, preliminary)", "End-" & y ) & "  |  Source: UNHCR"
```

### IDMC Period Label

```dax
"End-" & [IDMC Year Shown] & "  |  Source: IDMC GIDD"
```

### IPC Period Label

```dax
"Current & projected analyses " & FORMAT ( MIN ( Fact_IPC_FoodInsecurity[PeriodFrom] ), "mmm yyyy" ) & " - " & FORMAT ( MAX ( Fact_IPC_FoodInsecurity[PeriodTo] ), "mmm yyyy" ) & "  |  Source: IPC / CH"
```

### UNHCR Demographic Year

Format: `0`

```dax
VAR sel = [Selected Year]
RETURN
    CALCULATE ( MAX ( Fact_UNHCR_Population[Year] ), REMOVEFILTERS ( Fact_UNHCR_Population ), REMOVEFILTERS ( Dim_Year ), Fact_UNHCR_Population[Year] <= sel, Fact_UNHCR_Population[PopTypeCode] = "REF_UNHCR", Fact_UNHCR_Population[Sex] IN { "Female", "Male" } )
```

### Demographic Period Label

```dax
"End-" & [UNHCR Demographic Year] & " (latest period with sex & age data)  |  Source: UNHCR"
```


## 1 UNHCR

### UNHCR Population

Format: `#,0`

```dax
SUM ( Fact_UNHCR_Population[Population] )
```

### Refugees (UNHCR mandate)

Format: `#,0`

```dax
CALCULATE ( [UNHCR Population], Fact_UNHCR_Population[PopTypeCode] = "REF_UNHCR" )
```

### Asylum-seekers

Format: `#,0`

```dax
CALCULATE ( [UNHCR Population], Fact_UNHCR_Population[PopTypeCode] = "ASY" )
```

### Palestine Refugees (UNRWA)

Format: `#,0`

```dax
CALCULATE ( [UNHCR Population], Fact_UNHCR_Population[PopTypeCode] = "REF_UNRWA" )
```

### Other People in Need of Intl Protection

Format: `#,0`

```dax
CALCULATE ( [UNHCR Population], Fact_UNHCR_Population[PopTypeCode] = "OIP" )
```

### Refugee Returnees

Format: `#,0`

```dax
CALCULATE ( [UNHCR Population], Fact_UNHCR_Population[PopTypeCode] = "RET" )
```

### Stateless People

Format: `#,0`

```dax
CALCULATE ( [UNHCR Population], Fact_UNHCR_Population[PopTypeCode] IN { "STA", "STA_ND", "STA_D" } )
```


## 2 UNHCR Selected

### Refugees

Format: `#,0`

```dax
VAR y = [UNHCR Year Shown]
RETURN
    CALCULATE ( [Refugees (UNHCR mandate)], REMOVEFILTERS ( Dim_Year ), Dim_Year[Year] = y )
```

### Asylum Seekers

Format: `#,0`

```dax
VAR y = [UNHCR Year Shown]
RETURN
    CALCULATE ( [Asylum-seekers], REMOVEFILTERS ( Dim_Year ), Dim_Year[Year] = y )
```

### Palestine Refugees

Format: `#,0`

```dax
VAR y = [UNHCR Year Shown]
RETURN
    CALCULATE ( [Palestine Refugees (UNRWA)], REMOVEFILTERS ( Dim_Year ), Dim_Year[Year] = y )
```

### Other in Need of Protection

Format: `#,0`

```dax
VAR y = [UNHCR Year Shown]
RETURN
    CALCULATE ( [Other People in Need of Intl Protection], REMOVEFILTERS ( Dim_Year ), Dim_Year[Year] = y )
```

### Refugees by Origin

Format: `#,0`

```dax
CALCULATE ( [Refugees], USERELATIONSHIP ( Fact_UNHCR_Population[OriginISO3], Dim_Country[ISO3] ), KEEPFILTERS ( Dim_Country[IsAggregate] = 0 ) )
```

### Host Countries

Format: `#,0`

```dax
VAR y = [UNHCR Year Shown]
RETURN
    CALCULATE ( DISTINCTCOUNT ( Fact_UNHCR_Population[AsylumISO3] ), Fact_UNHCR_Population[PopTypeCode] = "REF_UNHCR", REMOVEFILTERS ( Dim_Year ), Dim_Year[Year] = y )
```

### Refugees (Demographic Period)

Format: `#,0`

```dax
VAR y = [UNHCR Demographic Year]
RETURN
    CALCULATE ( [Refugees (UNHCR mandate)], REMOVEFILTERS ( Dim_Year ), Dim_Year[Year] = y )
```

### Refugees with Demographics

Format: `#,0`

```dax
CALCULATE ( [Refugees (Demographic Period)], KEEPFILTERS ( Fact_UNHCR_Population[Sex] IN { "Female", "Male" } ), KEEPFILTERS ( Dim_AgeGroup[AgeGroup] <> "Unspecified" ) )
```

### Women and Girls %

Format: `0.0%`

```dax
DIVIDE (
    CALCULATE ( [Refugees (Demographic Period)], KEEPFILTERS ( Fact_UNHCR_Population[Sex] = "Female" ) ),
    CALCULATE ( [Refugees (Demographic Period)], KEEPFILTERS ( Fact_UNHCR_Population[Sex] IN { "Female", "Male" } ) )
)
```

### Children %

Format: `0.0%`

```dax
DIVIDE (
    CALCULATE ( [Refugees (Demographic Period)], KEEPFILTERS ( Dim_AgeGroup[AgeBand] = "Children (0-17)" ) ),
    CALCULATE ( [Refugees (Demographic Period)], KEEPFILTERS ( Dim_AgeGroup[AgeGroup] <> "Unspecified" ) )
)
```

### Top 10 Host Countries

Format: `#,0`

```dax
VAR r = RANKX ( ALLSELECTED ( Dim_Country[Country] ), [Refugees], , DESC )
RETURN
    IF ( NOT ISBLANK ( [Refugees] ) && r <= 10, [Refugees] )
```

### Top 10 Origin Countries

Format: `#,0`

```dax
VAR r = RANKX ( ALLSELECTED ( Dim_Country[Country] ), [Refugees by Origin], , DESC )
RETURN
    IF ( NOT ISBLANK ( [Refugees by Origin] ) && r <= 10, [Refugees by Origin] )
```


## 3 IDMC

### Conflict IDPs

Format: `#,0`

```dax
CALCULATE ( SUM ( Fact_IDMC_Displacement[Value] ), Fact_IDMC_Displacement[Cause] = "Conflict", Fact_IDMC_Displacement[Metric] = "IDPs (stock)" )
```

### Disaster IDPs

Format: `#,0`

```dax
CALCULATE ( SUM ( Fact_IDMC_Displacement[Value] ), Fact_IDMC_Displacement[Cause] = "Disaster", Fact_IDMC_Displacement[Metric] = "IDPs (stock)" )
```

### Total IDPs

Format: `#,0`

```dax
[Conflict IDPs] + [Disaster IDPs]
```

### Conflict Displacements

Format: `#,0`

```dax
CALCULATE ( SUM ( Fact_IDMC_Displacement[Value] ), Fact_IDMC_Displacement[Cause] = "Conflict", Fact_IDMC_Displacement[Metric] = "New displacements (flow)" )
```

### Disaster Displacements

Format: `#,0`

```dax
CALCULATE ( SUM ( Fact_IDMC_Displacement[Value] ), Fact_IDMC_Displacement[Cause] = "Disaster", Fact_IDMC_Displacement[Metric] = "New displacements (flow)" )
```


## 4 IDMC Selected

### Conflict IDPs (Latest)

Format: `#,0`

```dax
VAR y = [IDMC Year Shown]
RETURN
    CALCULATE ( [Conflict IDPs], REMOVEFILTERS ( Dim_Year ), Dim_Year[Year] = y )
```

### Disaster IDPs (Latest)

Format: `#,0`

```dax
VAR y = [IDMC Year Shown]
RETURN
    CALCULATE ( [Disaster IDPs], REMOVEFILTERS ( Dim_Year ), Dim_Year[Year] = y )
```

### Total IDPs (Latest)

Format: `#,0`

```dax
[Conflict IDPs (Latest)] + [Disaster IDPs (Latest)]
```

### Conflict Displacements (Latest)

Format: `#,0`

```dax
VAR y = [IDMC Year Shown]
RETURN
    CALCULATE ( [Conflict Displacements], REMOVEFILTERS ( Dim_Year ), Dim_Year[Year] = y )
```

### Disaster Displacements (Latest)

Format: `#,0`

```dax
VAR y = [IDMC Year Shown]
RETURN
    CALCULATE ( [Disaster Displacements], REMOVEFILTERS ( Dim_Year ), Dim_Year[Year] = y )
```

### Conflict IDPs YoY %

Format: `+0.0%;-0.0%;0.0%`

```dax
VAR y = [IDMC Year Shown]
VAR cur = CALCULATE ( [Conflict IDPs], REMOVEFILTERS ( Dim_Year ), Dim_Year[Year] = y )
VAR prev = CALCULATE ( [Conflict IDPs], REMOVEFILTERS ( Dim_Year ), Dim_Year[Year] = y - 1 )
RETURN
    DIVIDE ( cur - prev, prev )
```

### Top 10 Conflict IDP Countries

Format: `#,0`

```dax
VAR r = RANKX ( ALLSELECTED ( Dim_Country[Country] ), [Conflict IDPs (Latest)], , DESC )
RETURN
    IF ( NOT ISBLANK ( [Conflict IDPs (Latest)] ) && r <= 10, [Conflict IDPs (Latest)] )
```

### Top 10 Disaster Displacement Countries

Format: `#,0`

```dax
VAR r = RANKX ( ALLSELECTED ( Dim_Country[Country] ), [Disaster Displacements (Latest)], , DESC )
RETURN
    IF ( NOT ISBLANK ( [Disaster Displacements (Latest)] ) && r <= 10, [Disaster Displacements (Latest)] )
```


## 5 IPC

### People in Phase 3+

Format: `#,0`

```dax
SUM ( Fact_IPC_FoodInsecurity[Phase3Plus] )
```

### People in Phase 4+

Format: `#,0`

```dax
SUM ( Fact_IPC_FoodInsecurity[Phase4] ) + SUM ( Fact_IPC_FoodInsecurity[Phase5] )
```

### People in Phase 5

Format: `#,0`

```dax
SUM ( Fact_IPC_FoodInsecurity[Phase5] )
```

### Analysed Population

Format: `#,0`

```dax
SUM ( Fact_IPC_FoodInsecurity[AnalysedPopulation] )
```

### Phase 3+ Share

Format: `0.0%`

```dax
DIVIDE ( [People in Phase 3+], [Analysed Population] )
```

### Countries Analysed

Format: `#,0`

```dax
DISTINCTCOUNT ( Fact_IPC_FoodInsecurity[ISO3] )
```

### Phase Population

Format: `#,0`

```dax
SUM ( Fact_IPC_Phase[Population] )
```

### Top 10 Phase 3+ Countries

Format: `#,0`

```dax
VAR r = RANKX ( ALLSELECTED ( Dim_Country[Country] ), [People in Phase 3+], , DESC )
RETURN
    IF ( NOT ISBLANK ( [People in Phase 3+] ) && r <= 10, [People in Phase 3+] )
```


## 6 Nexus

### Total Displaced (IDPs + Refugees Abroad)

Format: `#,0`

```dax
[Total IDPs (Latest)] + [Refugees by Origin]
```

### Top 10 Displacement Crises

Format: `#,0`

```dax
VAR r = RANKX ( ALLSELECTED ( Dim_Country[Country] ), [Total Displaced (IDPs + Refugees Abroad)], , DESC )
RETURN
    IF ( NOT ISBLANK ( [Total Displaced (IDPs + Refugees Abroad)] ) && r <= 10, [Total Displaced (IDPs + Refugees Abroad)] )
```

### Displaced per Person in Phase 3+

Format: `0.00`

```dax
DIVIDE ( [Total IDPs (Latest)], [People in Phase 3+] )
```


## 7 KPI Cards

### KPI Refugees

```dax
VAR v = [Refugees]
RETURN
    SWITCH (
        TRUE (),
        ISBLANK ( v ), "--",
        v >= 1e9, FORMAT ( v / 1e9, "0.00" ) & "bn",
        v >= 1e6, FORMAT ( v / 1e6, "0.0" ) & "M",
        v >= 1e3, FORMAT ( v / 1e3, "0.0" ) & "K",
        FORMAT ( v, "#,0" )
    )
```

### KPI Asylum Seekers

```dax
VAR v = [Asylum Seekers]
RETURN
    SWITCH (
        TRUE (),
        ISBLANK ( v ), "--",
        v >= 1e9, FORMAT ( v / 1e9, "0.00" ) & "bn",
        v >= 1e6, FORMAT ( v / 1e6, "0.0" ) & "M",
        v >= 1e3, FORMAT ( v / 1e3, "0.0" ) & "K",
        FORMAT ( v, "#,0" )
    )
```

### KPI Palestine Refugees

```dax
VAR v = [Palestine Refugees]
RETURN
    SWITCH (
        TRUE (),
        ISBLANK ( v ), "--",
        v >= 1e9, FORMAT ( v / 1e9, "0.00" ) & "bn",
        v >= 1e6, FORMAT ( v / 1e6, "0.0" ) & "M",
        v >= 1e3, FORMAT ( v / 1e3, "0.0" ) & "K",
        FORMAT ( v, "#,0" )
    )
```

### KPI Other in Need of Protection

```dax
VAR v = [Other in Need of Protection]
RETURN
    SWITCH (
        TRUE (),
        ISBLANK ( v ), "--",
        v >= 1e9, FORMAT ( v / 1e9, "0.00" ) & "bn",
        v >= 1e6, FORMAT ( v / 1e6, "0.0" ) & "M",
        v >= 1e3, FORMAT ( v / 1e3, "0.0" ) & "K",
        FORMAT ( v, "#,0" )
    )
```

### KPI Conflict IDPs (Latest)

```dax
VAR v = [Conflict IDPs (Latest)]
RETURN
    SWITCH (
        TRUE (),
        ISBLANK ( v ), "--",
        v >= 1e9, FORMAT ( v / 1e9, "0.00" ) & "bn",
        v >= 1e6, FORMAT ( v / 1e6, "0.0" ) & "M",
        v >= 1e3, FORMAT ( v / 1e3, "0.0" ) & "K",
        FORMAT ( v, "#,0" )
    )
```

### KPI Disaster IDPs (Latest)

```dax
VAR v = [Disaster IDPs (Latest)]
RETURN
    SWITCH (
        TRUE (),
        ISBLANK ( v ), "--",
        v >= 1e9, FORMAT ( v / 1e9, "0.00" ) & "bn",
        v >= 1e6, FORMAT ( v / 1e6, "0.0" ) & "M",
        v >= 1e3, FORMAT ( v / 1e3, "0.0" ) & "K",
        FORMAT ( v, "#,0" )
    )
```

### KPI Total IDPs (Latest)

```dax
VAR v = [Total IDPs (Latest)]
RETURN
    SWITCH (
        TRUE (),
        ISBLANK ( v ), "--",
        v >= 1e9, FORMAT ( v / 1e9, "0.00" ) & "bn",
        v >= 1e6, FORMAT ( v / 1e6, "0.0" ) & "M",
        v >= 1e3, FORMAT ( v / 1e3, "0.0" ) & "K",
        FORMAT ( v, "#,0" )
    )
```

### KPI Conflict Displacements (Latest)

```dax
VAR v = [Conflict Displacements (Latest)]
RETURN
    SWITCH (
        TRUE (),
        ISBLANK ( v ), "--",
        v >= 1e9, FORMAT ( v / 1e9, "0.00" ) & "bn",
        v >= 1e6, FORMAT ( v / 1e6, "0.0" ) & "M",
        v >= 1e3, FORMAT ( v / 1e3, "0.0" ) & "K",
        FORMAT ( v, "#,0" )
    )
```

### KPI Disaster Displacements (Latest)

```dax
VAR v = [Disaster Displacements (Latest)]
RETURN
    SWITCH (
        TRUE (),
        ISBLANK ( v ), "--",
        v >= 1e9, FORMAT ( v / 1e9, "0.00" ) & "bn",
        v >= 1e6, FORMAT ( v / 1e6, "0.0" ) & "M",
        v >= 1e3, FORMAT ( v / 1e3, "0.0" ) & "K",
        FORMAT ( v, "#,0" )
    )
```

### KPI People in Phase 3+

```dax
VAR v = [People in Phase 3+]
RETURN
    SWITCH (
        TRUE (),
        ISBLANK ( v ), "--",
        v >= 1e9, FORMAT ( v / 1e9, "0.00" ) & "bn",
        v >= 1e6, FORMAT ( v / 1e6, "0.0" ) & "M",
        v >= 1e3, FORMAT ( v / 1e3, "0.0" ) & "K",
        FORMAT ( v, "#,0" )
    )
```

### KPI People in Phase 4+

```dax
VAR v = [People in Phase 4+]
RETURN
    SWITCH (
        TRUE (),
        ISBLANK ( v ), "--",
        v >= 1e9, FORMAT ( v / 1e9, "0.00" ) & "bn",
        v >= 1e6, FORMAT ( v / 1e6, "0.0" ) & "M",
        v >= 1e3, FORMAT ( v / 1e3, "0.0" ) & "K",
        FORMAT ( v, "#,0" )
    )
```

### KPI People in Phase 5

```dax
VAR v = [People in Phase 5]
RETURN
    SWITCH (
        TRUE (),
        ISBLANK ( v ), "--",
        v >= 1e9, FORMAT ( v / 1e9, "0.00" ) & "bn",
        v >= 1e6, FORMAT ( v / 1e6, "0.0" ) & "M",
        v >= 1e3, FORMAT ( v / 1e3, "0.0" ) & "K",
        FORMAT ( v, "#,0" )
    )
```

### KPI Analysed Population

```dax
VAR v = [Analysed Population]
RETURN
    SWITCH (
        TRUE (),
        ISBLANK ( v ), "--",
        v >= 1e9, FORMAT ( v / 1e9, "0.00" ) & "bn",
        v >= 1e6, FORMAT ( v / 1e6, "0.0" ) & "M",
        v >= 1e3, FORMAT ( v / 1e3, "0.0" ) & "K",
        FORMAT ( v, "#,0" )
    )
```


## 8 Data Quality

### DQ Refugees in Extract

Format: `#,0`

```dax
SUM ( DQ_UNHCR_Period_Coverage[Refugees] )
```

### DQ Host Countries Reporting

Format: `#,0`

```dax
SUM ( DQ_UNHCR_Period_Coverage[HostCountriesReporting] )
```
