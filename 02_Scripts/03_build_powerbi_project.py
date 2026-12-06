"""Generate the Power BI Project (PBIP: TMDL semantic model + PBIR report).
Usage: python 02_Scripts/03_build_powerbi_project.py
Output: 05_PowerBI/Global_Humanitarian_Analysis.pbip (+ .Report / .SemanticModel folders)
"""
from pathlib import Path
import json, uuid, shutil, hashlib

ROOT = Path(__file__).resolve().parents[1]
PB = ROOT / "05_PowerBI"
NAME = "Global_Humanitarian_Analysis"
DATA_FOLDER = r"D:\Global_Humanitarian_Analysis\03_Clean_Data" + "\\"
BASE_THEME = ROOT / "02_Scripts" / "pbi_template" / "Fluent2-CY26SU11.json"

NAVY, UNHCR, WFP, TEAL, ORANGE, RED, DARKRED, GREY = (
    "#0B2545", "#009EDB", "#007BC0", "#5BC0BE", "#E67800", "#C80000", "#640000", "#5B6770")
PHASE_COL = {"1 - Minimal": "#CDFACD", "2 - Stressed": "#FAE61E", "3 - Crisis": "#E67800",
             "4 - Emergency": "#C80000", "5 - Catastrophe/Famine": "#640000"}


def gid(seed):
    return str(uuid.UUID(hashlib.md5(seed.encode()).hexdigest()))


def hid(seed):
    return hashlib.md5(seed.encode()).hexdigest()[:20]


def write(path, text):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")


def wjson(path, obj):
    write(path, json.dumps(obj, indent=2, ensure_ascii=False))


# =====================================================================
# SEMANTIC MODEL (TMDL)
# =====================================================================
TABLES = {
    "Dim_Country": ("Dim_Country.csv", [
        ("ISO3", "string", "type text"), ("Country", "string", "type text"), ("Region", "string", "type text"),
        ("MapName", "string", "type text"), ("InIPC", "int64", "Int64.Type"), ("IsAggregate", "int64", "Int64.Type")]),
    "Dim_Year": ("Dim_Year.csv", [
        ("Year", "int64", "Int64.Type"), ("YearLabel", "string", "type text"), ("IsLatestFullYear", "int64", "Int64.Type")]),
    "Dim_PopulationType": ("Dim_PopulationType.csv", [
        ("PopTypeCode", "string", "type text"), ("PopulationType", "string", "type text"),
        ("DataSource", "string", "type text"), ("PopGroup", "string", "type text"),
        ("PopSubGroup", "string", "type text"), ("SortOrder", "int64", "Int64.Type")]),
    "Dim_AgeGroup": ("Dim_AgeGroup.csv", [
        ("AgeGroup", "string", "type text"), ("AgeSort", "int64", "Int64.Type"), ("AgeBand", "string", "type text")]),
    "Dim_IPCPhase": ("Dim_IPCPhase.csv", [
        ("PhaseCode", "string", "type text"), ("PhaseNumber", "int64", "Int64.Type"), ("PhaseName", "string", "type text"),
        ("IsPhase3Plus", "int64", "Int64.Type"), ("PhaseColor", "string", "type text")]),
    "Fact_UNHCR_Population": ("Fact_UNHCR_Population.csv", [
        ("PeriodLabel", "string", "type text"), ("Year", "int64", "Int64.Type"), ("PeriodType", "string", "type text"),
        ("PeriodDate", "dateTime", "type date"), ("AsylumISO3", "string", "type text"), ("OriginISO3", "string", "type text"),
        ("PopTypeCode", "string", "type text"), ("Sex", "string", "type text"), ("AgeGroup", "string", "type text"),
        ("Population", "int64", "Int64.Type")]),
    "Fact_IDMC_Displacement": ("Fact_IDMC_Displacement.csv", [
        ("ISO3", "string", "type text"), ("Year", "int64", "Int64.Type"), ("Cause", "string", "type text"),
        ("Metric", "string", "type text"), ("Value", "int64", "Int64.Type"), ("ValueRaw", "int64", "Int64.Type")]),
    "Fact_IPC_FoodInsecurity": ("Fact_IPC_FoodInsecurity.csv", [
        ("ISO3", "string", "type text"), ("Country", "string", "type text"), ("System", "string", "type text"),
        ("CoveragePct", "double", "type number"), ("PeriodFrom", "dateTime", "type date"), ("PeriodTo", "dateTime", "type date"),
        ("AnalysedPopulation", "int64", "Int64.Type"), ("Phase1", "int64", "Int64.Type"), ("Phase2", "int64", "Int64.Type"),
        ("Phase3", "int64", "Int64.Type"), ("Phase4", "int64", "Int64.Type"), ("Phase5", "int64", "Int64.Type"),
        ("Phase3Plus", "int64", "Int64.Type"), ("Phase3PlusShare", "double", "type number")]),
    "Fact_IPC_Phase": ("Fact_IPC_Phase.csv", [
        ("ISO3", "string", "type text"), ("PhaseCode", "string", "type text"), ("Population", "int64", "Int64.Type")]),
    "DQ_Coverage_vs_Official": ("DQ_Coverage_vs_Official.csv", [
        ("Source", "string", "type text"), ("Metric", "string", "type text"), ("Period", "string", "type text"),
        ("DatasetValue", "int64", "Int64.Type"), ("OfficialValue", "int64", "Int64.Type"),
        ("Coverage", "double", "type number"), ("OfficialSource", "string", "type text")]),
    "DQ_UNHCR_Period_Coverage": ("DQ_UNHCR_Period_Coverage.csv", [
        ("PeriodLabel", "string", "type text"), ("Refugees", "int64", "Int64.Type"),
        ("HostCountriesReporting", "int64", "Int64.Type")]),
}
COL_EXTRA = {
    ("Dim_Country", "MapName"): "\t\tdataCategory: Country\n",
    ("Dim_Year", "YearLabel"): "\t\tsortByColumn: Year\n",
    ("Dim_AgeGroup", "AgeGroup"): "\t\tsortByColumn: AgeSort\n",
    ("Dim_IPCPhase", "PhaseName"): "\t\tsortByColumn: PhaseNumber\n",
    ("Dim_Year", "Year"): "\t\tformatString: 0\n",
    ("Fact_IPC_FoodInsecurity", "CoveragePct"): "\t\tformatString: 0%\n",
    ("Fact_IPC_FoodInsecurity", "Phase3PlusShare"): "\t\tformatString: 0.0%\n",
    ("Fact_IPC_FoodInsecurity", "PeriodFrom"): "\t\tformatString: mmm yyyy\n",
    ("Fact_IPC_FoodInsecurity", "PeriodTo"): "\t\tformatString: mmm yyyy\n",
    ("DQ_Coverage_vs_Official", "Coverage"): "\t\tformatString: 0%\n",
}
HIDDEN = {("Fact_UNHCR_Population", c) for c in ["AsylumISO3", "OriginISO3", "PopTypeCode", "AgeGroup", "Year", "PeriodDate"]} | \
         {("Fact_IDMC_Displacement", c) for c in ["ISO3", "Year", "ValueRaw", "Value"]} | \
         {("Fact_IPC_Phase", c) for c in ["ISO3", "PhaseCode", "Population"]} | \
         {("Fact_IPC_FoodInsecurity", "ISO3"), ("Dim_Country", "IsAggregate"), ("Dim_IPCPhase", "PhaseColor")}


def table_tmdl(tname, fname, cols):
    out = [f"table {tname}", f"\tlineageTag: {gid(tname)}", ""]
    for c, dt, _ in cols:
        out.append(f"\tcolumn {c}")
        out.append(f"\t\tdataType: {dt}")
        if dt == "int64" and ("Year" not in c):
            out.append("\t\tformatString: #,0")
        out.append(COL_EXTRA.get((tname, c), "").rstrip("\n")) if (tname, c) in COL_EXTRA else None
        if (tname, c) in HIDDEN:
            out.append("\t\tisHidden")
        out.append(f"\t\tlineageTag: {gid(tname + c)}")
        out.append("\t\tsummarizeBy: none")
        out.append(f"\t\tsourceColumn: {c}")
        out.append("")
        out.append("\t\tannotation SummarizationSetBy = Automatic")
        out.append("")
    out = [o for o in out if o is not None]
    types = ", ".join(f'{{"{c}", {mt}}}' for c, _, mt in cols)
    out += [f"\tpartition {tname} = m", "\t\tmode: import", "\t\tsource =", "\t\t\t\tlet",
            f'\t\t\t\t    Source = Csv.Document(File.Contents(DataFolder & "{fname}"), [Delimiter = ",", Encoding = 65001, QuoteStyle = QuoteStyle.Csv]),',
            "\t\t\t\t    Promoted = Table.PromoteHeaders(Source, [PromoteAllScalars = true]),",
            f'\t\t\t\t    Typed = Table.TransformColumnTypes(Promoted, {{{types}}}, "en-US")',
            "\t\t\t\tin", "\t\t\t\t    Typed", "", "\tannotation PBI_ResultType = Table", ""]
    return "\n".join(out) + "\n"


F_U, F_I, F_P = "Fact_UNHCR_Population", "Fact_IDMC_Displacement", "Fact_IPC_FoodInsecurity"
MEASURES = [
    # ---------- helper / period ----------
    ("Selected Year", "MAX ( Dim_Year[Year] )", "0", "0 Helpers"),
    ("UNHCR Year Shown", f"""VAR sel = [Selected Year]
RETURN
    CALCULATE ( MAX ( {F_U}[Year] ), REMOVEFILTERS ( {F_U} ), REMOVEFILTERS ( Dim_Year ), {F_U}[Year] <= sel )""", "0", "0 Helpers"),
    ("IDMC Year Shown", f"""VAR sel = [Selected Year]
RETURN
    CALCULATE ( MAX ( {F_I}[Year] ), REMOVEFILTERS ( {F_I} ), REMOVEFILTERS ( Dim_Year ), {F_I}[Year] <= sel )""", "0", "0 Helpers"),
    ("UNHCR Period Label", """VAR y = [UNHCR Year Shown]
RETURN
    IF ( y = 2026, "Mid-2026 (latest, preliminary)", "End-" & y ) & "  |  Source: UNHCR\"""", None, "0 Helpers"),
    ("IDMC Period Label", """\"End-\" & [IDMC Year Shown] & "  |  Source: IDMC GIDD\"""", None, "0 Helpers"),
    ("IPC Period Label", f"""\"Current & projected analyses " & FORMAT ( MIN ( {F_P}[PeriodFrom] ), "mmm yyyy" ) & " - " & FORMAT ( MAX ( {F_P}[PeriodTo] ), "mmm yyyy" ) & "  |  Source: IPC / CH\"""", None, "0 Helpers"),
    # ---------- UNHCR base ----------
    ("UNHCR Population", f"SUM ( {F_U}[Population] )", "#,0", "1 UNHCR"),
    ("Refugees (UNHCR mandate)", f'CALCULATE ( [UNHCR Population], {F_U}[PopTypeCode] = "REF_UNHCR" )', "#,0", "1 UNHCR"),
    ("Asylum-seekers", f'CALCULATE ( [UNHCR Population], {F_U}[PopTypeCode] = "ASY" )', "#,0", "1 UNHCR"),
    ("Palestine Refugees (UNRWA)", f'CALCULATE ( [UNHCR Population], {F_U}[PopTypeCode] = "REF_UNRWA" )', "#,0", "1 UNHCR"),
    ("Other People in Need of Intl Protection", f'CALCULATE ( [UNHCR Population], {F_U}[PopTypeCode] = "OIP" )', "#,0", "1 UNHCR"),
    ("Refugee Returnees", f'CALCULATE ( [UNHCR Population], {F_U}[PopTypeCode] = "RET" )', "#,0", "1 UNHCR"),
    ("Stateless People", f'CALCULATE ( [UNHCR Population], {F_U}[PopTypeCode] IN {{ "STA", "STA_ND", "STA_D" }} )', "#,0", "1 UNHCR"),
    # ---------- UNHCR selected period ----------
    ("Refugees", f"""VAR y = [UNHCR Year Shown]
RETURN
    CALCULATE ( [Refugees (UNHCR mandate)], REMOVEFILTERS ( Dim_Year ), Dim_Year[Year] = y )""", "#,0", "2 UNHCR Selected"),
    ("Asylum Seekers", f"""VAR y = [UNHCR Year Shown]
RETURN
    CALCULATE ( [Asylum-seekers], REMOVEFILTERS ( Dim_Year ), Dim_Year[Year] = y )""", "#,0", "2 UNHCR Selected"),
    ("Palestine Refugees", f"""VAR y = [UNHCR Year Shown]
RETURN
    CALCULATE ( [Palestine Refugees (UNRWA)], REMOVEFILTERS ( Dim_Year ), Dim_Year[Year] = y )""", "#,0", "2 UNHCR Selected"),
    ("Other in Need of Protection", f"""VAR y = [UNHCR Year Shown]
RETURN
    CALCULATE ( [Other People in Need of Intl Protection], REMOVEFILTERS ( Dim_Year ), Dim_Year[Year] = y )""", "#,0", "2 UNHCR Selected"),
    ("Refugees by Origin", f"""CALCULATE ( [Refugees], USERELATIONSHIP ( {F_U}[OriginISO3], Dim_Country[ISO3] ), KEEPFILTERS ( Dim_Country[IsAggregate] = 0 ) )""", "#,0", "2 UNHCR Selected"),
    ("Host Countries", f"""VAR y = [UNHCR Year Shown]
RETURN
    CALCULATE ( DISTINCTCOUNT ( {F_U}[AsylumISO3] ), {F_U}[PopTypeCode] = "REF_UNHCR", REMOVEFILTERS ( Dim_Year ), Dim_Year[Year] = y )""", "#,0", "2 UNHCR Selected"),
    ("UNHCR Demographic Year", f"""VAR sel = [Selected Year]
RETURN
    CALCULATE ( MAX ( {F_U}[Year] ), REMOVEFILTERS ( {F_U} ), REMOVEFILTERS ( Dim_Year ), {F_U}[Year] <= sel, {F_U}[PopTypeCode] = "REF_UNHCR", {F_U}[Sex] IN {{ "Female", "Male" }} )""", "0", "0 Helpers"),
    ("Demographic Period Label", """\"End-\" & [UNHCR Demographic Year] & " (latest period with sex & age data)  |  Source: UNHCR\"""", None, "0 Helpers"),
    ("Refugees (Demographic Period)", """VAR y = [UNHCR Demographic Year]
RETURN
    CALCULATE ( [Refugees (UNHCR mandate)], REMOVEFILTERS ( Dim_Year ), Dim_Year[Year] = y )""", "#,0", "2 UNHCR Selected"),
    ("Refugees with Demographics", f"""CALCULATE ( [Refugees (Demographic Period)], KEEPFILTERS ( {F_U}[Sex] IN {{ "Female", "Male" }} ), KEEPFILTERS ( Dim_AgeGroup[AgeGroup] <> "Unspecified" ) )""", "#,0", "2 UNHCR Selected"),
    ("Women and Girls %", f"""DIVIDE (
    CALCULATE ( [Refugees (Demographic Period)], KEEPFILTERS ( {F_U}[Sex] = "Female" ) ),
    CALCULATE ( [Refugees (Demographic Period)], KEEPFILTERS ( {F_U}[Sex] IN {{ "Female", "Male" }} ) )
)""", "0.0%", "2 UNHCR Selected"),
    ("Children %", f"""DIVIDE (
    CALCULATE ( [Refugees (Demographic Period)], KEEPFILTERS ( Dim_AgeGroup[AgeBand] = "Children (0-17)" ) ),
    CALCULATE ( [Refugees (Demographic Period)], KEEPFILTERS ( Dim_AgeGroup[AgeGroup] <> "Unspecified" ) )
)""", "0.0%", "2 UNHCR Selected"),
    ("Top 10 Host Countries", """VAR r = RANKX ( ALLSELECTED ( Dim_Country[Country] ), [Refugees], , DESC )
RETURN
    IF ( NOT ISBLANK ( [Refugees] ) && r <= 10, [Refugees] )""", "#,0", "2 UNHCR Selected"),
    ("Top 10 Origin Countries", """VAR r = RANKX ( ALLSELECTED ( Dim_Country[Country] ), [Refugees by Origin], , DESC )
RETURN
    IF ( NOT ISBLANK ( [Refugees by Origin] ) && r <= 10, [Refugees by Origin] )""", "#,0", "2 UNHCR Selected"),
    # ---------- IDMC ----------
    ("Conflict IDPs", f'CALCULATE ( SUM ( {F_I}[Value] ), {F_I}[Cause] = "Conflict", {F_I}[Metric] = "IDPs (stock)" )', "#,0", "3 IDMC"),
    ("Disaster IDPs", f'CALCULATE ( SUM ( {F_I}[Value] ), {F_I}[Cause] = "Disaster", {F_I}[Metric] = "IDPs (stock)" )', "#,0", "3 IDMC"),
    ("Total IDPs", "[Conflict IDPs] + [Disaster IDPs]", "#,0", "3 IDMC"),
    ("Conflict Displacements", f'CALCULATE ( SUM ( {F_I}[Value] ), {F_I}[Cause] = "Conflict", {F_I}[Metric] = "New displacements (flow)" )', "#,0", "3 IDMC"),
    ("Disaster Displacements", f'CALCULATE ( SUM ( {F_I}[Value] ), {F_I}[Cause] = "Disaster", {F_I}[Metric] = "New displacements (flow)" )', "#,0", "3 IDMC"),
    ("Conflict IDPs (Latest)", """VAR y = [IDMC Year Shown]
RETURN
    CALCULATE ( [Conflict IDPs], REMOVEFILTERS ( Dim_Year ), Dim_Year[Year] = y )""", "#,0", "4 IDMC Selected"),
    ("Disaster IDPs (Latest)", """VAR y = [IDMC Year Shown]
RETURN
    CALCULATE ( [Disaster IDPs], REMOVEFILTERS ( Dim_Year ), Dim_Year[Year] = y )""", "#,0", "4 IDMC Selected"),
    ("Total IDPs (Latest)", "[Conflict IDPs (Latest)] + [Disaster IDPs (Latest)]", "#,0", "4 IDMC Selected"),
    ("Conflict Displacements (Latest)", """VAR y = [IDMC Year Shown]
RETURN
    CALCULATE ( [Conflict Displacements], REMOVEFILTERS ( Dim_Year ), Dim_Year[Year] = y )""", "#,0", "4 IDMC Selected"),
    ("Disaster Displacements (Latest)", """VAR y = [IDMC Year Shown]
RETURN
    CALCULATE ( [Disaster Displacements], REMOVEFILTERS ( Dim_Year ), Dim_Year[Year] = y )""", "#,0", "4 IDMC Selected"),
    ("Conflict IDPs YoY %", """VAR y = [IDMC Year Shown]
VAR cur = CALCULATE ( [Conflict IDPs], REMOVEFILTERS ( Dim_Year ), Dim_Year[Year] = y )
VAR prev = CALCULATE ( [Conflict IDPs], REMOVEFILTERS ( Dim_Year ), Dim_Year[Year] = y - 1 )
RETURN
    DIVIDE ( cur - prev, prev )""", "+0.0%;-0.0%;0.0%", "4 IDMC Selected"),
    ("Top 10 Conflict IDP Countries", """VAR r = RANKX ( ALLSELECTED ( Dim_Country[Country] ), [Conflict IDPs (Latest)], , DESC )
RETURN
    IF ( NOT ISBLANK ( [Conflict IDPs (Latest)] ) && r <= 10, [Conflict IDPs (Latest)] )""", "#,0", "4 IDMC Selected"),
    ("Top 10 Disaster Displacement Countries", """VAR r = RANKX ( ALLSELECTED ( Dim_Country[Country] ), [Disaster Displacements (Latest)], , DESC )
RETURN
    IF ( NOT ISBLANK ( [Disaster Displacements (Latest)] ) && r <= 10, [Disaster Displacements (Latest)] )""", "#,0", "4 IDMC Selected"),
    # ---------- IPC ----------
    ("People in Phase 3+", f"SUM ( {F_P}[Phase3Plus] )", "#,0", "5 IPC"),
    ("People in Phase 4+", f"SUM ( {F_P}[Phase4] ) + SUM ( {F_P}[Phase5] )", "#,0", "5 IPC"),
    ("People in Phase 5", f"SUM ( {F_P}[Phase5] )", "#,0", "5 IPC"),
    ("Analysed Population", f"SUM ( {F_P}[AnalysedPopulation] )", "#,0", "5 IPC"),
    ("Phase 3+ Share", "DIVIDE ( [People in Phase 3+], [Analysed Population] )", "0.0%", "5 IPC"),
    ("Countries Analysed", f"DISTINCTCOUNT ( {F_P}[ISO3] )", "#,0", "5 IPC"),
    ("Phase Population", "SUM ( Fact_IPC_Phase[Population] )", "#,0", "5 IPC"),
    ("Top 10 Phase 3+ Countries", """VAR r = RANKX ( ALLSELECTED ( Dim_Country[Country] ), [People in Phase 3+], , DESC )
RETURN
    IF ( NOT ISBLANK ( [People in Phase 3+] ) && r <= 10, [People in Phase 3+] )""", "#,0", "5 IPC"),
    # ---------- Nexus ----------
    ("Total Displaced (IDPs + Refugees Abroad)", "[Total IDPs (Latest)] + [Refugees by Origin]", "#,0", "6 Nexus"),
    ("Top 10 Displacement Crises", """VAR r = RANKX ( ALLSELECTED ( Dim_Country[Country] ), [Total Displaced (IDPs + Refugees Abroad)], , DESC )
RETURN
    IF ( NOT ISBLANK ( [Total Displaced (IDPs + Refugees Abroad)] ) && r <= 10, [Total Displaced (IDPs + Refugees Abroad)] )""", "#,0", "6 Nexus"),
    ("DQ Refugees in Extract", "SUM ( DQ_UNHCR_Period_Coverage[Refugees] )", "#,0", "8 Data Quality"),
    ("DQ Host Countries Reporting", "SUM ( DQ_UNHCR_Period_Coverage[HostCountriesReporting] )", "#,0", "8 Data Quality"),
    ("Displaced per Person in Phase 3+", "DIVIDE ( [Total IDPs (Latest)], [People in Phase 3+] )", "0.00", "6 Nexus"),
]


KPI_SOURCES = ["Refugees", "Asylum Seekers", "Palestine Refugees", "Other in Need of Protection",
               "Conflict IDPs (Latest)", "Disaster IDPs (Latest)", "Total IDPs (Latest)",
               "Conflict Displacements (Latest)", "Disaster Displacements (Latest)",
               "People in Phase 3+", "People in Phase 4+", "People in Phase 5", "Analysed Population"]
for _m in KPI_SOURCES:
    MEASURES.append((f"KPI {_m}", f"""VAR v = [{_m}]
RETURN
    SWITCH (
        TRUE (),
        ISBLANK ( v ), "--",
        v >= 1e9, FORMAT ( v / 1e9, "0.00" ) & "bn",
        v >= 1e6, FORMAT ( v / 1e6, "0.0" ) & "M",
        v >= 1e3, FORMAT ( v / 1e3, "0.0" ) & "K",
        FORMAT ( v, "#,0" )
    )""", None, "7 KPI Cards"))


def measures_tmdl():
    out = ["table _Measures", f"\tlineageTag: {gid('_Measures')}", ""]
    for name, expr, fmt, folder in MEASURES:
        q = f"'{name}'"
        lines = expr.split("\n")
        if len(lines) == 1:
            out.append(f"\tmeasure {q} = {expr}")
        else:
            out.append(f"\tmeasure {q} = ```")
            out += ["\t\t\t" + l for l in lines]
            out.append("\t\t\t```")
        if fmt:
            out.append(f"\t\tformatString: {fmt}")
        out.append(f"\t\tdisplayFolder: {folder}")
        out.append(f"\t\tlineageTag: {gid('m' + name)}")
        out.append("")
    out += ["\tcolumn Placeholder", "\t\tdataType: string", "\t\tisHidden", f"\t\tlineageTag: {gid('ph')}",
            "\t\tsummarizeBy: none", "\t\tsourceColumn: Placeholder", "",
            "\t\tannotation SummarizationSetBy = Automatic", "",
            "\tpartition _Measures = m", "\t\tmode: import", "\t\tsource =", "\t\t\t\tlet",
            '\t\t\t\t    Source = #table(type table [Placeholder = text], {})', "\t\t\t\tin", "\t\t\t\t    Source", "",
            "\tannotation PBI_ResultType = Table", ""]
    return "\n".join(out) + "\n"


RELS = [
    ("Fact_UNHCR_Population.AsylumISO3", "Dim_Country.ISO3", True),
    ("Fact_UNHCR_Population.OriginISO3", "Dim_Country.ISO3", False),
    ("Fact_UNHCR_Population.Year", "Dim_Year.Year", True),
    ("Fact_UNHCR_Population.PopTypeCode", "Dim_PopulationType.PopTypeCode", True),
    ("Fact_UNHCR_Population.AgeGroup", "Dim_AgeGroup.AgeGroup", True),
    ("Fact_IDMC_Displacement.ISO3", "Dim_Country.ISO3", True),
    ("Fact_IDMC_Displacement.Year", "Dim_Year.Year", True),
    ("Fact_IPC_FoodInsecurity.ISO3", "Dim_Country.ISO3", True),
    ("Fact_IPC_Phase.ISO3", "Dim_Country.ISO3", True),
    ("Fact_IPC_Phase.PhaseCode", "Dim_IPCPhase.PhaseCode", True),
]


def build_model():
    sm = PB / f"{NAME}.SemanticModel"
    if sm.exists():
        shutil.rmtree(sm)
    d = sm / "definition"
    wjson(sm / ".platform", {
        "$schema": "https://developer.microsoft.com/json-schemas/fabric/gitIntegration/platformProperties/2.0.0/schema.json",
        "metadata": {"type": "SemanticModel", "displayName": NAME},
        "config": {"version": "2.0", "logicalId": gid("sm-logical")}})
    wjson(sm / "definition.pbism", {"version": "4.2", "settings": {}})
    write(d / "database.tmdl", "database\n\tcompatibilityLevel: 1606\n\n")
    order = list(TABLES) + ["_Measures"]
    model = ["model Model", "\tculture: en-US", "\tdefaultPowerBIDataSourceVersion: powerBI_V3",
             "\tsourceQueryCulture: en-US", "\tdiscourageImplicitMeasures", "\tvalueFilterBehavior: independent",
             "\tdataAccessOptions", "\t\tlegacyRedirects", "\t\treturnErrorValuesAsNull", "",
             f"annotation PBI_QueryOrder = {json.dumps(['DataFolder'] + order)}", "",
             "annotation __PBI_TimeIntelligenceEnabled = 0", "",
             'annotation PBI_ProTooling = ["DevMode"]', "", "ref cultureInfo en-US", ""]
    model += [f"ref table {t}" for t in order]
    write(d / "model.tmdl", "\n".join(model) + "\n")
    write(d / "cultures" / "en-US.tmdl", "cultureInfo en-US\n\n")
    write(d / "expressions.tmdl",
          f'expression DataFolder = "{DATA_FOLDER}" meta [IsParameterQuery=true, Type="Text", IsParameterQueryRequired=true]\n'
          f"\tlineageTag: {gid('DataFolder')}\n\n\tannotation PBI_ResultType = Text\n\n\tannotation PBI_NavigationStepName = Navigation\n\n")
    for t, (f, cols) in TABLES.items():
        write(d / "tables" / f"{t}.tmdl", table_tmdl(t, f, cols))
    write(d / "tables" / "_Measures.tmdl", measures_tmdl())
    rel = []
    for fr, to, active in RELS:
        rel.append(f"relationship {gid(fr + to)}")
        if not active:
            rel.append("\tisActive: false")
        rel.append(f"\tfromColumn: {fr}")
        rel.append(f"\ttoColumn: {to}")
        rel.append("")
    write(d / "relationships.tmdl", "\n".join(rel) + "\n")
    # diagram layout
    pos = {"Fact_UNHCR_Population": (420, 40), "Fact_IDMC_Displacement": (420, 420), "Fact_IPC_FoodInsecurity": (820, 420),
           "Fact_IPC_Phase": (820, 760), "Dim_Country": (40, 300), "Dim_Year": (820, 40), "Dim_PopulationType": (1120, 40),
           "Dim_AgeGroup": (1120, 300), "Dim_IPCPhase": (1120, 700), "_Measures": (40, 40),
           "DQ_Coverage_vs_Official": (1420, 40), "DQ_UNHCR_Period_Coverage": (1420, 360)}
    nodes = [{"location": {"x": x, "y": y}, "nodeIndex": t, "nodeLineageTag": gid(t), "size": {"height": 300, "width": 234}, "zIndex": i}
             for i, (t, (x, y)) in enumerate(pos.items())]
    wjson(sm / "diagramLayout.json", {"version": "1.1.0", "diagrams": [{"ordinal": 0, "scrollPosition": {"x": 0, "y": 0},
          "nodes": nodes, "name": "All tables", "zoomValue": 80, "pinKeyFieldsToTop": False, "showExtraHeaderInfo": False,
          "hideKeyFieldsWhenCollapsed": False, "tablesLocked": False}], "selectedDiagram": "All tables", "defaultDiagram": "All tables"})


# =====================================================================
# REPORT (PBIR)
# =====================================================================
VIS_SCHEMA = "https://developer.microsoft.com/json-schemas/fabric/item/report/definition/visualContainer/2.4.0/schema.json"
PAGE_SCHEMA = "https://developer.microsoft.com/json-schemas/fabric/item/report/definition/page/2.1.0/schema.json"


def L(v):
    if isinstance(v, bool):
        s = "true" if v else "false"
    elif isinstance(v, int):
        s = f"{v}L"
    elif isinstance(v, float):
        s = f"{v}D"
    else:
        s = "'" + str(v).replace("'", "''") + "'"
    return {"expr": {"Literal": {"Value": s}}}


def color(hexc):
    return {"solid": {"color": L(hexc)}}


def C(entity, prop):
    return {"Column": {"Expression": {"SourceRef": {"Entity": entity}}, "Property": prop}}


def M(prop, entity="_Measures"):
    return {"Measure": {"Expression": {"SourceRef": {"Entity": entity}}, "Property": prop}}


def P(field, display=None):
    if "Measure" in field:
        e, p = field["Measure"]["Expression"]["SourceRef"]["Entity"], field["Measure"]["Property"]
    else:
        e, p = field["Column"]["Expression"]["SourceRef"]["Entity"], field["Column"]["Property"]
    d = {"field": field, "queryRef": f"{e}.{p}", "nativeQueryRef": p}
    if display:
        d["displayName"] = display
    if "Column" in field:
        d["active"] = True
    return d


def qref(field):
    k = "Measure" if "Measure" in field else "Column"
    return f'{field[k]["Expression"]["SourceRef"]["Entity"]}.{field[k]["Property"]}'


class Page:
    def __init__(self, key, display):
        self.key, self.display = key, display
        self.name = hid("page" + key)
        self.visuals, self.interactions, self.filters = [], [], []
        self.z = 0

    def add(self, vname, x, y, w, h, visual, filters=None, container=None):
        self.z += 1000
        name = hid(self.key + vname)
        v = {"$schema": VIS_SCHEMA, "name": name,
             "position": {"x": x, "y": y, "z": self.z, "height": h, "width": w, "tabOrder": self.z},
             "visual": visual}
        if container:
            v["visual"]["visualContainerObjects"] = container
        if filters:
            v["filterConfig"] = {"filters": filters}
        self.visuals.append(v)
        return name


def title_objs(title, subtitle_measure=None, subtitle_text=None):
    o = {"title": [{"properties": {"show": L(True), "text": L(title), "fontColor": color(NAVY),
                                   "fontSize": L(14.0), "bold": L(True)}}]}
    if subtitle_measure:
        o["subTitle"] = [{"properties": {"show": L(True), "text": {"expr": M(subtitle_measure)},
                                         "fontColor": color(GREY), "fontSize": L(10.0)}}]
    elif subtitle_text:
        o["subTitle"] = [{"properties": {"show": L(True), "text": L(subtitle_text), "fontColor": color(GREY),
                                         "fontSize": L(10.0)}}]
    else:
        o["subTitle"] = [{"properties": {"show": L(False)}}]
    return o


def chart(vtype, roles, sort=None, objects=None):
    q = {"queryState": {r: {"projections": [P(f) if not isinstance(f, tuple) else P(*f) for f in fs]} for r, fs in roles.items()}}
    if vtype == "tableEx":  # 'active' on table columns hides the measure columns
        for r in q["queryState"].values():
            for pr in r["projections"]:
                pr.pop("active", None)
    if sort:
        q["sortDefinition"] = {"sort": [{"field": sort[0], "direction": sort[1]}]}
    v = {"visualType": vtype, "query": q, "drillFilterOtherVisuals": True}
    if objects:
        v["objects"] = objects
    return v


def series_color(field, hexc):
    return {"properties": {"fill": color(hexc)}, "selector": {"metadata": qref(field)}}


def value_color(colfield, value, hexc):
    return {"properties": {"fill": color(hexc)},
            "selector": {"data": [{"scopeId": {"Comparison": {"ComparisonKind": 0, "Left": colfield,
                                                             "Right": {"Literal": {"Value": "'" + value + "'"}}}}}]}}


def card(page, vname, x, y, w, h, measure, label, accent):
    if measure in KPI_SOURCES:
        measure = f"KPI {measure}"
    vis = chart("cardVisual", {"Data": [(M(measure), label)]}, objects={
        "value": [{"properties": {"fontColor": color(accent), "fontSize": L(30.0), "bold": L(True)},
                   "selector": {"id": "default"}}],
        "label": [{"properties": {"fontColor": color(GREY), "fontSize": L(12.0)}, "selector": {"id": "default"}}],
        "accentBar": [{"properties": {"show": L(True), "color": color(accent), "position": L("Left"), "width": L(6.0)},
                       "selector": {"id": "default"}}],
        "fillCustom": [{"properties": {"show": L(True), "fillColor": color("#FFFFFF")}, "selector": {"id": "default"}}],
    })
    return page.add(vname, x, y, w, h, vis, container={"title": [{"properties": {"show": L(False)}}]})


def textbox(page, vname, x, y, w, h, paragraphs, bg=None):
    vis = {"visualType": "textbox", "objects": {"general": [{"properties": {"paragraphs": paragraphs}}]}}
    cont = None
    if bg:
        cont = {"background": [{"properties": {"show": L(True), "color": color(bg), "transparency": L(0.0)}}],
                "border": [{"properties": {"show": L(False)}}]}
    return page.add(vname, x, y, w, h, vis, container=cont)


def para(text, size=11, bold=False, col="#252423", italic=False):
    st = {"fontSize": f"{size}pt", "color": col, "fontFamily": "Segoe UI"}
    if bold:
        st["fontWeight"] = "bold"
    if italic:
        st["fontStyle"] = "italic"
    return {"textRuns": [{"value": text, "textStyle": st}]}


def image(page, vname, x, y, w, h, item):
    vis = {"visualType": "image", "objects": {"general": [{"properties": {"imageUrl": {"expr": {"ResourcePackageItem": {
        "PackageName": "RegisteredResources", "PackageType": 1, "ItemName": item}}}}}],
        "imageScaling": [{"properties": {"imageScalingType": L("Fit")}}]}}
    return page.add(vname, x, y, w, h, vis)


def slicer(page, vname, x, y, w, h, field, title):
    vis = chart("slicer", {"Values": [field]}, objects={
        "data": [{"properties": {"mode": L("Dropdown")}}],
        "header": [{"properties": {"show": L(True), "text": L(title), "fontColor": color("#FFFFFF"), "textSize": L(10.0)}}],
        "items": [{"properties": {"fontColor": color(NAVY), "background": color("#FFFFFF")}}],
    })
    return page.add(vname, x, y, w, h, vis, container={"background": [{"properties": {"show": L(False)}}],
                                                         "border": [{"properties": {"show": L(False)}}]})


def header(page, subtitle):
    textbox(page, "hdr_band", 0, 0, 1920, 168, [para(" ")], bg=NAVY)
    textbox(page, "hdr_title", 32, 14, 1100, 56,
            [para("Global Humanitarian Crisis Analysis", 26, True, "#FFFFFF")])
    textbox(page, "hdr_sub", 32, 66, 1300, 34,
            [para(subtitle, 12, False, "#BFD7EA")])
    image(page, "logo_unhcr", 1480, 18, 210, 70, "unhcr_logo_white.png")
    image(page, "logo_wfp", 1716, 14, 172, 76, "wfp_logo_white.png")
    nav = {"visualType": "pageNavigator", "objects": {}}
    page.add("nav", 32, 108, 1200, 48, nav, container={"background": [{"properties": {"show": L(False)}}],
                                                        "border": [{"properties": {"show": L(False)}}],
                                                        "title": [{"properties": {"show": L(False)}}]})


def bar_top(page, vname, x, y, w, h, measure, title, sub_measure, col):
    vis = chart("clusteredBarChart", {"Category": [C("Dim_Country", "Country")], "Y": [(M(measure), "People")]},
                sort=(M(measure), "Descending"), objects={
            "dataPoint": [{"properties": {"fill": color(col)}}],
            "labels": [{"properties": {"show": L(True), "labelDisplayUnits": L(1000000.0), "labelPrecision": L(1),
                                       "fontSize": L(9.0)}}],
            "valueAxis": [{"properties": {"show": L(False)}}],
            "categoryAxis": [{"properties": {"fontSize": L(10.0)}}]})
    return page.add(vname, x, y, w, h, vis, container=title_objs(title, sub_measure))


pages = []

# ---------------- Page 1: Overview ----------------
p = Page("overview", "Overview")
header(p, "Refugees, internal displacement and acute food insecurity worldwide  |  UNHCR - IDMC - IPC/CH")
cw, gap = 296, 16
cards = [("Refugees", "Refugees (UNHCR mandate)", UNHCR), ("Asylum Seekers", "Asylum-seekers", WFP),
         ("Conflict IDPs (Latest)", "IDPs - conflict & violence", NAVY), ("Disaster IDPs (Latest)", "IDPs - disasters", TEAL),
         ("People in Phase 3+", "People in IPC/CH Phase 3+", ORANGE), ("People in Phase 5", "People in Phase 5 (Catastrophe)", DARKRED)]
for i, (m, lab, col) in enumerate(cards):
    card(p, f"card{i}", 32 + i * (cw + gap), 184, cw, 140, m, lab, col)
v = chart("lineChart", {"Category": [C("Dim_Year", "Year")], "Y": [(M("Conflict IDPs"), "Conflict & violence"), (M("Disaster IDPs"), "Disasters")]},
          objects={"dataPoint": [series_color(M("Conflict IDPs"), NAVY), series_color(M("Disaster IDPs"), TEAL)],
                   "categoryAxis": [{"properties": {"axisType": L("Categorical")}}],
                   "lineStyles": [{"properties": {"showMarker": L(True), "strokeWidth": L(3.0)}}]})
p.add("ln_idp", 32, 340, 916, 380, v, container=title_objs("Internally displaced people (stock at year end)", subtitle_text="IDMC GIDD, 2015-2025 - conflict IDPs grew from 40.8M to a peak of 73.6M in 2024"))
v = chart("columnChart", {"Category": [C("Dim_Year", "Year")], "Y": [(M("Conflict Displacements"), "Conflict & violence"), (M("Disaster Displacements"), "Disasters")]},
          objects={"dataPoint": [series_color(M("Conflict Displacements"), NAVY), series_color(M("Disaster Displacements"), TEAL)],
                   "categoryAxis": [{"properties": {"axisType": L("Categorical")}}]})
p.add("col_flows", 964, 340, 924, 380, v, container=title_objs("New internal displacements per year (flows)", subtitle_text="Movements, not people - one person can be displaced more than once"))
bar_top(p, "top_idp", 32, 736, 600, 320, "Top 10 Conflict IDP Countries", "Top 10 countries - conflict IDPs", "IDMC Period Label", NAVY)
bar_top(p, "top_host", 648, 736, 600, 320, "Top 10 Host Countries", "Top 10 refugee-hosting countries", "UNHCR Period Label", UNHCR)
bar_top(p, "top_ipc", 1264, 736, 624, 320, "Top 10 Phase 3+ Countries", "Top 10 - people in IPC/CH Phase 3+", "IPC Period Label", ORANGE)
pages.append(p)

# ---------------- Page 2: Refugees ----------------
p = Page("refugees", "Refugees & Asylum")
header(p, "Refugees and asylum-seekers by host country, origin, sex and age  |  Source: UNHCR Refugee Data Finder")
s_year = slicer(p, "sl_year", 1380, 104, 240, 58, C("Dim_Year", "YearLabel"), "Year")
slicer(p, "sl_region", 1640, 104, 248, 58, C("Dim_Country", "Region"), "Region")
cards = [("Refugees", "Refugees (UNHCR mandate)", UNHCR), ("Asylum Seekers", "Asylum-seekers", WFP),
         ("Palestine Refugees", "Palestine refugees (UNRWA)", NAVY), ("Other in Need of Protection", "Other in need of int'l protection", TEAL),
         ("Women and Girls %", "Women & girls (End-2025)", "#7B4FA0"), ("Children %", "Children under 18 (End-2025)", ORANGE)]
for i, (m, lab, col) in enumerate(cards):
    card(p, f"card{i}", 32 + i * (cw + gap), 184, cw, 140, m, lab, col)
v = chart("azureMap", {"Category": [C("Dim_Country", "MapName")], "Size": [(M("Refugees"), "Refugees hosted")]},
          objects={"bubbleLayer": [{"properties": {"bubbleColor": color(UNHCR)}}]})
p.add("map_host", 32, 340, 1100, 400, v, container=title_objs("Where refugees are hosted", "UNHCR Period Label"))
bar_top(p, "top_origin", 1148, 340, 740, 400, "Top 10 Origin Countries", "Top 10 countries of origin", "UNHCR Period Label", NAVY)
v = chart("lineClusteredColumnComboChart",
          {"Category": [C("Dim_Year", "YearLabel")], "Y": [(M("Refugees (UNHCR mandate)"), "Refugees")], "Y2": [(M("Asylum-seekers"), "Asylum-seekers")]},
          sort=(C("Dim_Year", "YearLabel"), "Ascending"),
          objects={"dataPoint": [series_color(M("Refugees (UNHCR mandate)"), UNHCR), series_color(M("Asylum-seekers"), NAVY)],
                   "categoryAxis": [{"properties": {"axisType": L("Categorical")}}]})
trend = p.add("trend", 32, 756, 760, 300, v, container=title_objs("Refugees & asylum-seekers over time",
                                                                subtitle_text="Caution: 2018-2025 extract misses several large hosts (see Data Quality)"))
bar_top(p, "top_host", 808, 756, 520, 300, "Top 10 Host Countries", "Top 10 host countries", "UNHCR Period Label", UNHCR)
v = chart("barChart", {"Category": [C("Dim_AgeGroup", "AgeGroup")], "Series": [C(F_U, "Sex")], "Y": [(M("Refugees with Demographics"), "Refugees")]},
          sort=(C("Dim_AgeGroup", "AgeGroup"), "Ascending"),
          objects={"dataPoint": [value_color(C(F_U, "Sex"), "Female", UNHCR), value_color(C(F_U, "Sex"), "Male", NAVY)]})
p.add("agesex", 1344, 756, 544, 300, v, container=title_objs("Refugees by age group and sex", "Demographic Period Label"))
p.interactions.append({"source": s_year, "target": trend, "type": "NoFilter"})
pages.append(p)

# ---------------- Page 3: Internal displacement ----------------
p = Page("idps", "Internal Displacement")
header(p, "People displaced inside their own country by conflict, violence and disasters  |  Source: IDMC GIDD")
s_year = slicer(p, "sl_year", 1380, 104, 240, 58, C("Dim_Year", "YearLabel"), "Year")
slicer(p, "sl_region", 1640, 104, 248, 58, C("Dim_Country", "Region"), "Region")
cards = [("Total IDPs (Latest)", "Total IDPs (stock)", NAVY), ("Conflict IDPs (Latest)", "IDPs - conflict & violence", NAVY),
         ("Disaster IDPs (Latest)", "IDPs - disasters", TEAL), ("Conflict Displacements (Latest)", "New displacements - conflict", "#3E5C76"),
         ("Disaster Displacements (Latest)", "New displacements - disasters", "#2A9D8F"), ("Conflict IDPs YoY %", "Conflict IDPs - change vs prior year", ORANGE)]
for i, (m, lab, col) in enumerate(cards):
    card(p, f"card{i}", 32 + i * (cw + gap), 184, cw, 140, m, lab, col)
v = chart("stackedAreaChart", {"Category": [C("Dim_Year", "Year")], "Y": [(M("Conflict IDPs"), "Conflict & violence"), (M("Disaster IDPs"), "Disasters")]},
          objects={"dataPoint": [series_color(M("Conflict IDPs"), NAVY), series_color(M("Disaster IDPs"), TEAL)],
                   "categoryAxis": [{"properties": {"axisType": L("Categorical")}}]})
t1 = p.add("area_stock", 32, 340, 916, 380, v, container=title_objs("IDPs at year end by cause", subtitle_text="Stock = people still displaced on 31 December"))
v = chart("columnChart", {"Category": [C("Dim_Year", "Year")], "Y": [(M("Conflict Displacements"), "Conflict & violence"), (M("Disaster Displacements"), "Disasters")]},
          objects={"dataPoint": [series_color(M("Conflict Displacements"), NAVY), series_color(M("Disaster Displacements"), TEAL)],
                   "categoryAxis": [{"properties": {"axisType": L("Categorical")}}]})
t2 = p.add("col_flows", 964, 340, 924, 380, v, container=title_objs("New displacements during the year by cause", subtitle_text="Flows = movements recorded 1 Jan - 31 Dec"))
bar_top(p, "top_conf", 32, 736, 600, 320, "Top 10 Conflict IDP Countries", "Top 10 - conflict IDPs", "IDMC Period Label", NAVY)
bar_top(p, "top_dis", 648, 736, 600, 320, "Top 10 Disaster Displacement Countries", "Top 10 - disaster displacements", "IDMC Period Label", TEAL)
v = chart("barChart", {"Category": [C("Dim_Country", "Region")], "Y": [(M("Conflict IDPs (Latest)"), "Conflict"), (M("Disaster IDPs (Latest)"), "Disasters")]},
          sort=(M("Conflict IDPs (Latest)"), "Descending"),
          objects={"dataPoint": [series_color(M("Conflict IDPs (Latest)"), NAVY), series_color(M("Disaster IDPs (Latest)"), TEAL)]})
p.add("region", 1264, 736, 624, 320, v, container=title_objs("IDPs by region", "IDMC Period Label"))
p.interactions += [{"source": s_year, "target": t1, "type": "NoFilter"}, {"source": s_year, "target": t2, "type": "NoFilter"}]
pages.append(p)

# ---------------- Page 4: Food insecurity ----------------
p = Page("food", "Food Insecurity")
header(p, "Acute food insecurity by IPC / Cadre Harmonise phase - current and projected analyses  |  Source: IPC / CH")
slicer(p, "sl_sys", 1380, 104, 240, 58, C(F_P, "System"), "Analysis system")
slicer(p, "sl_region", 1640, 104, 248, 58, C("Dim_Country", "Region"), "Region")
cards = [("People in Phase 3+", "Phase 3+ (Crisis or worse)", ORANGE), ("People in Phase 4+", "Phase 4+ (Emergency or worse)", RED),
         ("People in Phase 5", "Phase 5 (Catastrophe)", DARKRED), ("Phase 3+ Share", "Share of analysed people in 3+", ORANGE),
         ("Analysed Population", "Population analysed", WFP), ("Countries Analysed", "Countries / territories", NAVY)]
for i, (m, lab, col) in enumerate(cards):
    card(p, f"card{i}", 32 + i * (cw + gap), 184, cw, 140, m, lab, col)
v = chart("hundredPercentStackedBarChart",
          {"Category": [C("Dim_Country", "Country")], "Series": [C("Dim_IPCPhase", "PhaseName")], "Y": [(M("Phase Population"), "People")],
           "Tooltips": [(M("Phase 3+ Share"), "Share in Phase 3+")]},
          sort=(M("Phase 3+ Share"), "Descending"),
          objects={"dataPoint": [value_color(C("Dim_IPCPhase", "PhaseName"), k, c) for k, c in PHASE_COL.items()],
                   "categoryAxis": [{"properties": {"fontSize": L(9.0)}}],
                   "legend": [{"properties": {"show": L(True), "position": L("Top")}}]})
p.add("phase100", 32, 340, 1100, 716, v, container=title_objs("Population by IPC/CH phase - sorted by severity (share in Phase 3+)", "IPC Period Label"))
bar_top(p, "top_ipc", 1148, 340, 740, 380, "Top 10 Phase 3+ Countries", "Top 10 - people in Phase 3+", "IPC Period Label", ORANGE)
v = chart("tableEx", {"Values": [(C("Dim_Country", "Country"), "Country"), (C(F_P, "System"), "System"),
                                 (C(F_P, "PeriodTo"), "Valid to"), (M("Analysed Population"), "Analysed"),
                                 (M("People in Phase 3+"), "Phase 3+"), (M("Phase 3+ Share"), "Share 3+")]},
          sort=(M("Phase 3+ Share"), "Descending"),
          objects={"columnFormatting": [{"properties": {"dataBars": {"positiveColor": color(ORANGE), "negativeColor": color(RED),
                                                                      "axisColor": color("#FFFFFF"), "reverseDirection": L(False), "hideText": L(False)}},
                                         "selector": {"metadata": "_Measures.Phase 3+ Share"}}]})
p.add("tbl", 1148, 736, 740, 320, v, container=title_objs("Severity ranking - share of analysed people in Phase 3+"))
pages.append(p)

# ---------------- Page 5: Crisis nexus ----------------
p = Page("nexus", "Crisis Nexus")
header(p, "Where displacement and hunger overlap - IDMC + UNHCR + IPC/CH combined for the 39 countries with food-security analyses")
filt_ipc = [{"name": hid("fipc" + str(i)), "field": C("Dim_Country", "InIPC"), "type": "Categorical",
             "filter": {"Version": 2, "From": [{"Name": "d", "Entity": "Dim_Country", "Type": 0}],
                        "Where": [{"Condition": {"In": {"Expressions": [{"Column": {"Expression": {"SourceRef": {"Source": "d"}}, "Property": "InIPC"}}],
                                                         "Values": [[{"Literal": {"Value": "1L"}}]]}}}]}} for i in range(3)]
v = chart("scatterChart", {"Category": [C("Dim_Country", "Country")], "X": [(M("Phase 3+ Share"), "Share in Phase 3+")],
                           "Y": [(M("Total IDPs (Latest)"), "IDPs (latest)")], "Size": [(M("People in Phase 3+"), "People in Phase 3+")]},
          objects={"dataPoint": [{"properties": {"fill": color(ORANGE)}}],
                   "categoryLabels": [{"properties": {"show": L(True), "fontSize": L(9.0)}}]})
p.add("scatter", 32, 184, 1100, 540, v, filters=[filt_ipc[0]],
      container=title_objs("Hunger severity vs internal displacement", subtitle_text="X: share of analysed population in Phase 3+   |   Y: IDPs at end-2025   |   Bubble: people in Phase 3+"))
bar_top(p, "top_disp", 32, 740, 1100, 316, "Top 10 Displacement Crises", "Top 10 displacement crises - IDPs + refugees abroad", "UNHCR Period Label", NAVY)
v = chart("tableEx", {"Values": [(C("Dim_Country", "Country"), "Country"), (M("Total IDPs (Latest)"), "IDPs"),
                                 (M("Refugees by Origin"), "Refugees abroad"), (M("Refugees"), "Refugees hosted"),
                                 (M("People in Phase 3+"), "Phase 3+"), (M("Phase 3+ Share"), "Share 3+")]},
          sort=(M("People in Phase 3+"), "Descending"),
          objects={"columnFormatting": [{"properties": {"dataBars": {"positiveColor": color(ORANGE), "negativeColor": color(RED),
                                                                      "axisColor": color("#FFFFFF"), "reverseDirection": L(False), "hideText": L(False)}},
                                         "selector": {"metadata": "_Measures.Phase 3+ Share"}},
                                        {"properties": {"dataBars": {"positiveColor": color("#BFD7EA"), "negativeColor": color(RED),
                                                                      "axisColor": color("#FFFFFF"), "reverseDirection": L(False), "hideText": L(False)}},
                                         "selector": {"metadata": "_Measures.Total IDPs (Latest)"}}]})
p.add("tbl", 1148, 184, 740, 872, v, filters=[filt_ipc[1]], container=title_objs("Country crisis profile", subtitle_text="IDPs end-2025 (IDMC) | refugees Mid-2026 (UNHCR) | current IPC/CH"))
pages.append(p)

# ---------------- Page 6: Data quality & methodology ----------------
p = Page("dq", "Data Quality & Method")
header(p, "How the data was cleaned, checked and modelled - and what its limits are")
v = chart("tableEx", {"Values": [(C("DQ_Coverage_vs_Official", "Source"), "Source"), (C("DQ_Coverage_vs_Official", "Metric"), "Metric"),
                                 (C("DQ_Coverage_vs_Official", "Period"), "Period"),
                                 (C("DQ_Coverage_vs_Official", "DatasetValue"), "In dataset"),
                                 (C("DQ_Coverage_vs_Official", "OfficialValue"), "Official"),
                                 (C("DQ_Coverage_vs_Official", "Coverage"), "Coverage")]},
          objects={"columnFormatting": [{"properties": {"dataBars": {"positiveColor": color(UNHCR), "negativeColor": color(RED),
                                                                      "axisColor": color("#FFFFFF"), "reverseDirection": L(False), "hideText": L(False)}},
                                         "selector": {"metadata": "DQ_Coverage_vs_Official.Coverage"}}]})
p.add("tbl_cov", 32, 184, 900, 300, v, container=title_objs("Coverage check vs official end-2024 totals", subtitle_text="Official: UNHCR Global Trends 2024"))
v = chart("lineClusteredColumnComboChart",
          {"Category": [C("DQ_UNHCR_Period_Coverage", "PeriodLabel")], "Y": [(M("DQ Refugees in Extract"), "Refugees in extract")],
           "Y2": [(M("DQ Host Countries Reporting"), "Host countries reporting")]},
          sort=(C("DQ_UNHCR_Period_Coverage", "PeriodLabel"), "Ascending"),
          objects={"dataPoint": [series_color(M("DQ Refugees in Extract"), UNHCR),
                                 series_color(M("DQ Host Countries Reporting"), ORANGE)],
                   "categoryAxis": [{"properties": {"axisType": L("Categorical")}}]})
p.add("combo_cov", 948, 184, 940, 420, v, container=title_objs("UNHCR extract - refugees and reporting host countries per period",
                                                                subtitle_text="Drop in 2018-2025 = hosts reported under another reporting type"))
textbox(p, "method", 32, 500, 900, 556, [
    para("Methodology", 15, True, NAVY),
    para("1. Sources: UNHCR Refugee Data Finder (2015 - mid-2026), IDMC Global Internal Displacement Database (2015-2025), IPC/CH country numbers (downloaded 5 Dec 2026).", 10.5),
    para("2. Cleaning (Python/pandas): removed 48 exact duplicate UNHCR rows; dropped constant columns; excluded 5,967 'IDP_IDMC' rows from UNHCR to avoid double counting with IDMC; trimmed labels; split period into Year + End-year/Mid-year.", 10.5),
    para("3. IDMC reshaped to long format with stock (IDPs at 31 Dec) and flows (new displacements during the year) kept separate - they must never be added together. Blank = not reported, not zero.", 10.5),
    para("4. IPC/CH: footer notes removed, numbers parsed, Phase 3+ validated as Phase 3 + 4 + 5 for all 39 countries; Gaza Strip mapped to PSE.", 10.5),
    para("5. Model: star schema - 4 fact tables, 5 dimensions; Dim_Country links all sources by ISO3 (inactive origin relationship used via USERELATIONSHIP).", 10.5),
    para("6. Measures pick the latest available period automatically (Mid-2026 for UNHCR, 2025 for IDMC) unless a year is selected.", 10.5),
    para(" ", 6),
    para("Prepared by Mohamed Salih  |  salihmohamed169@gmail.com", 10, False, GREY, True),
])
textbox(p, "limits", 948, 620, 940, 436, [
    para("Known limitations", 15, True, NAVY),
    para("- The UNHCR extract contains only the 'National disaggregate' reporting type: end-2024 refugees are 52% of the official 31M. Mid-2026 is the most complete snapshot and drives the refugee KPIs.", 10.5),
    para("- Mid-2026 UNHCR figures are preliminary mid-year statistics.", 10.5),
    para("- New displacements count movements, not unique people.", 10.5),
    para("- IPC/CH figures cover different analysis periods and partial national coverage (see Coverage %); they are not a single global point-in-time total.", 10.5),
    para("- Disaster IDP stock estimates before 2019 are sparse.", 10.5),
])
pages.append(p)


def build_report():
    rp = PB / f"{NAME}.Report"
    if rp.exists():
        shutil.rmtree(rp)
    d = rp / "definition"
    wjson(rp / ".platform", {
        "$schema": "https://developer.microsoft.com/json-schemas/fabric/gitIntegration/platformProperties/2.0.0/schema.json",
        "metadata": {"type": "Report", "displayName": NAME}, "config": {"version": "2.0", "logicalId": gid("rp-logical")}})
    wjson(rp / "definition.pbir", {"version": "4.0", "datasetReference": {"byPath": {"path": f"../{NAME}.SemanticModel"}}})
    wjson(d / "version.json", {"$schema": "https://developer.microsoft.com/json-schemas/fabric/item/report/definition/versionMetadata/1.0.0/schema.json", "version": "2.0.0"})
    # resources
    shared = rp / "StaticResources" / "SharedResources" / "BaseThemes"
    shared.mkdir(parents=True, exist_ok=True)
    shutil.copy(BASE_THEME, shared / "Fluent2-CY26SU11.json")
    reg = rp / "StaticResources" / "RegisteredResources"
    reg.mkdir(parents=True, exist_ok=True)
    for f in ["unhcr_logo_white.png", "wfp_logo_white.png", "unhcr_logo.png", "wfp_logo.png"]:
        shutil.copy(ROOT / "06_Assets" / f, reg / f)
    theme = {
        "name": "GHA_Humanitarian",
        "dataColors": [UNHCR, NAVY, ORANGE, TEAL, WFP, RED, "#7B4FA0", "#8A9BB0", "#FAE61E", DARKRED, "#3E5C76", "#2A9D8F"],
        "foreground": "#252423", "background": "#FFFFFF", "tableAccent": UNHCR,
        "textClasses": {"callout": {"fontSize": 28, "fontFace": "Segoe UI Semibold", "color": NAVY},
                        "title": {"fontSize": 14, "fontFace": "Segoe UI Semibold", "color": NAVY},
                        "header": {"fontSize": 12, "fontFace": "Segoe UI Semibold", "color": NAVY},
                        "label": {"fontSize": 10.5, "fontFace": "Segoe UI", "color": "#3B3A39"}},
        "visualStyles": {
            "*": {"*": {"border": [{"show": True, "radius": 12, "color": {"solid": {"color": "#E3E8EE"}}}],
                        "dropShadow": [{"show": True, "preset": "Custom", "angle": 90, "shadowDistance": 2,
                                        "shadowBlur": 10, "shadowSpread": 0, "transparency": 88}],
                        "visualHeader": [{"foreground": {"solid": {"color": GREY}}}]}},
            "page": {"*": {"background": [{"color": {"solid": {"color": "#F2F5F9"}}, "transparency": 0}],
                           "outspace": [{"color": {"solid": {"color": "#E6EBF1"}}}]}},
            "textbox": {"*": {"dropShadow": [{"show": False}], "border": [{"show": False}]}},
            "image": {"*": {"dropShadow": [{"show": False}], "border": [{"show": False}]}},
            "slicer": {"*": {"dropShadow": [{"show": False}]}},
            "pageNavigator": {"*": {"dropShadow": [{"show": False}], "border": [{"show": False}]}},
            "cardVisual": {"*": {"dropShadow": [{"show": False}]}},
        }}
    wjson(reg / "GHA_Theme.json", theme)
    wjson(d / "report.json", {
        "$schema": "https://developer.microsoft.com/json-schemas/fabric/item/report/definition/report/3.4.0/schema.json",
        "themeCollection": {
            "baseTheme": {"name": "Fluent2-CY26SU11", "reportVersionAtImport": {"visual": "2.15.0", "report": "3.4.0", "page": "2.3.1"}, "type": "SharedResources"},
            "customTheme": {"name": "GHA_Theme.json", "reportVersionAtImport": {"visual": "2.15.0", "report": "3.4.0", "page": "2.3.1"}, "type": "RegisteredResources"}},
        "objects": {"section": [{"properties": {"verticalAlignment": L("Top")}}]},
        "resourcePackages": [
            {"name": "SharedResources", "type": "SharedResources",
             "items": [{"name": "Fluent2-CY26SU11", "path": "BaseThemes/Fluent2-CY26SU11.json", "type": "BaseTheme"}]},
            {"name": "RegisteredResources", "type": "RegisteredResources",
             "items": [{"name": "GHA_Theme.json", "path": "GHA_Theme.json", "type": "CustomTheme"}] +
                      [{"name": f, "path": f, "type": "Image"} for f in ["unhcr_logo_white.png", "wfp_logo_white.png", "unhcr_logo.png", "wfp_logo.png"]]}],
        "settings": {"useStylableVisualContainerHeader": True, "exportDataMode": "AllowSummarized",
                     "defaultDrillFilterOtherVisuals": True, "allowChangeFilterTypes": True,
                     "useEnhancedTooltips": True, "useDefaultAggregateDisplayName": True}})
    wjson(d / "pages" / "pages.json", {
        "$schema": "https://developer.microsoft.com/json-schemas/fabric/item/report/definition/pagesMetadata/1.1.0/schema.json",
        "pageOrder": [pg.name for pg in pages], "activePageName": pages[0].name})
    for pg in pages:
        pj = {"$schema": PAGE_SCHEMA, "name": pg.name, "displayName": pg.display, "displayOption": "FitToPage",
              "height": 1080, "width": 1920}
        if pg.interactions:
            pj["visualInteractions"] = pg.interactions
        wjson(d / "pages" / pg.name / "page.json", pj)
        for v in pg.visuals:
            wjson(d / "pages" / pg.name / "visuals" / v["name"] / "visual.json", v)
    write(PB / f"{NAME}.pbip", json.dumps({"version": "1.0", "artifacts": [{"report": {"path": f"{NAME}.Report"}}],
                                           "settings": {"enableAutoRecovery": True}}, indent=2))
    write(PB / ".gitignore", "**/.pbi/localSettings.json\n**/.pbi/cache.abf\n")


if __name__ == "__main__":
    build_model()
    build_report()
    print("PBIP written to", PB)
