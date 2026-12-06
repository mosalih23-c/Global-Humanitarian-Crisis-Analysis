"""Build the Excel analysis workbook from 03_Clean_Data.
Usage: python 02_Scripts/02_build_excel.py  ->  04_Excel/Global_Humanitarian_Analysis.xlsx
"""
from pathlib import Path
import pandas as pd
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.worksheet.table import Table, TableStyleInfo
from openpyxl.chart import LineChart, BarChart, Reference
from openpyxl.utils import get_column_letter
from openpyxl.drawing.image import Image as XLImage
from openpyxl.formatting.rule import DataBarRule

ROOT = Path(__file__).resolve().parents[1]
C = ROOT / "03_Clean_Data"
OUT = ROOT / "04_Excel"
OUT.mkdir(exist_ok=True)

NAVY, UNHCR, WFP, GREY = "0B2545", "009EDB", "007BC0", "F3F6F9"
F = "Arial"
h_font = Font(name=F, bold=True, color="FFFFFF", size=10)
h_fill = PatternFill("solid", fgColor=NAVY)
body = Font(name=F, size=10)
thin = Side(style="thin", color="D9DEE5")

dc = pd.read_csv(C / "Dim_Country.csv")
dp = pd.read_csv(C / "Dim_PopulationType.csv")
fu = pd.read_csv(C / "Fact_UNHCR_Population.csv")
fi = pd.read_csv(C / "Fact_IDMC_Displacement.csv")
fp = pd.read_csv(C / "Fact_IPC_FoodInsecurity.csv")
cov = pd.read_csv(C / "DQ_UNHCR_Period_Coverage.csv")
name = dc.set_index("ISO3").Country
region = dc.set_index("ISO3").Region

wb = Workbook()


def write_table(ws, df, tname, start_row=1, num_fmt=None, widths=None):
    for j, col in enumerate(df.columns, 1):
        c = ws.cell(row=start_row, column=j, value=col)
        c.font, c.fill = h_font, h_fill
        c.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)
    for i, row in enumerate(df.itertuples(index=False), start_row + 1):
        for j, v in enumerate(row, 1):
            if isinstance(v, float) and pd.isna(v):
                v = None
            c = ws.cell(row=i, column=j, value=v)
            c.font = body
            if num_fmt and df.columns[j - 1] in num_fmt:
                c.number_format = num_fmt[df.columns[j - 1]]
    ref = f"A{start_row}:{get_column_letter(df.shape[1])}{start_row + len(df)}"
    t = Table(displayName=tname, ref=ref)
    t.tableStyleInfo = TableStyleInfo(name="TableStyleLight9", showRowStripes=True)
    ws.add_table(t)
    ws.freeze_panes = ws.cell(row=start_row + 1, column=1)
    for j, col in enumerate(df.columns, 1):
        ws.column_dimensions[get_column_letter(j)].width = (widths or {}).get(col, max(12, min(40, len(col) + 4)))
    return ref


def title(ws, text, sub=None):
    ws["A1"] = text
    ws["A1"].font = Font(name=F, bold=True, size=16, color=NAVY)
    if sub:
        ws["A2"] = sub
        ws["A2"].font = Font(name=F, italic=True, size=9, color="5B6770")


NUM = "#,##0;-#,##0;-"
PCT = "0.0%"

# ---------------- Data sheets ----------------
# UNHCR by host country
host = (fu.groupby(["PeriodLabel", "Year", "PeriodType", "AsylumISO3", "PopTypeCode"], as_index=False)
        .Population.sum())
host["HostCountry"] = host.AsylumISO3.map(name)
host["HostRegion"] = host.AsylumISO3.map(region)
host = host.merge(dp[["PopTypeCode", "PopulationType", "PopGroup"]], on="PopTypeCode")
host = host[["PeriodLabel", "Year", "PeriodType", "AsylumISO3", "HostCountry", "HostRegion",
             "PopTypeCode", "PopulationType", "PopGroup", "Population"]].sort_values(["Year", "PeriodType", "HostCountry"])
ws = wb.active
ws.title = "Cover"
wsH = wb.create_sheet("UNHCR_ByHost")
write_table(wsH, host, "tblUNHCRHost", num_fmt={"Population": NUM}, widths={"HostCountry": 28, "PopulationType": 34})

orig = (fu.groupby(["PeriodLabel", "Year", "PeriodType", "OriginISO3", "PopTypeCode"], as_index=False)
        .Population.sum())
orig["OriginCountry"] = orig.OriginISO3.map(name)
orig["OriginRegion"] = orig.OriginISO3.map(region)
orig = orig.merge(dp[["PopTypeCode", "PopulationType", "PopGroup"]], on="PopTypeCode")
orig = orig[["PeriodLabel", "Year", "PeriodType", "OriginISO3", "OriginCountry", "OriginRegion",
             "PopTypeCode", "PopulationType", "PopGroup", "Population"]].sort_values(["Year", "PeriodType", "OriginCountry"])
wsO = wb.create_sheet("UNHCR_ByOrigin")
write_table(wsO, orig, "tblUNHCROrigin", num_fmt={"Population": NUM}, widths={"OriginCountry": 28, "PopulationType": 34})

demo = fu.groupby(["PeriodLabel", "PopTypeCode", "Sex", "AgeGroup"], as_index=False).Population.sum()
wsD = wb.create_sheet("UNHCR_Demographics")
write_table(wsD, demo, "tblUNHCRDemo", num_fmt={"Population": NUM})

idw = fi.pivot_table(index=["ISO3", "Year"], columns=["Cause", "Metric"], values="Value", aggfunc="sum")
idw.columns = [f"{a} {('Stock' if 'stock' in b else 'Flows')}" for a, b in idw.columns]
idw = idw.reset_index()
idw.insert(1, "Country", idw.ISO3.map(name))
idw.insert(2, "Region", idw.ISO3.map(region))
idw = idw[["ISO3", "Country", "Region", "Year", "Conflict Stock", "Conflict Flows", "Disaster Stock", "Disaster Flows"]]
idw = idw.sort_values(["Year", "Country"])
wsI = wb.create_sheet("IDMC_Displacement")
write_table(wsI, idw, "tblIDMC", num_fmt={c: NUM for c in idw.columns[4:]}, widths={"Country": 28, "Region": 26})

ipc = fp.copy()
ipc["Region"] = ipc.ISO3.map(region)
ipc["PeriodFrom"] = pd.to_datetime(ipc.PeriodFrom)
ipc["PeriodTo"] = pd.to_datetime(ipc.PeriodTo)
ipc = ipc[["ISO3", "Country", "Region", "System", "CoveragePct", "PeriodFrom", "PeriodTo", "AnalysedPopulation",
           "Phase1", "Phase2", "Phase3", "Phase4", "Phase5", "Phase3Plus"]].sort_values("Phase3Plus", ascending=False)
wsP = wb.create_sheet("IPC_FoodInsecurity")
n = len(ipc)
write_table(wsP, ipc, "tblIPC",
            num_fmt={**{c: NUM for c in ["AnalysedPopulation", "Phase1", "Phase2", "Phase3", "Phase4", "Phase5", "Phase3Plus"]},
                     "CoveragePct": "0%", "PeriodFrom": "mmm yyyy", "PeriodTo": "mmm yyyy"},
            widths={"Country": 30, "Region": 26})
# Formula column: share of analysed population in Phase 3+
wsP.cell(row=1, column=15, value="Phase3PlusShare").font = h_font
wsP.cell(row=1, column=15).fill = h_fill
for r in range(2, n + 2):
    c = wsP.cell(row=r, column=15, value=f"=IFERROR(N{r}/H{r},0)")
    c.number_format, c.font = PCT, body
wsP.tables["tblIPC"].ref = f"A1:O{n + 1}"
wsP.column_dimensions["O"].width = 16
wsP.conditional_formatting.add(f"N2:N{n+1}", DataBarRule(start_type="min", end_type="max", color="E67800"))

# ---------------- Analysis sheets (formulas) ----------------
wsT = wb.create_sheet("Trends", 1)
title(wsT, "Global trends 2015-2026", "All values are live SUMIFS formulas over the data sheets. UNHCR end-year 2018-2025 are incomplete (see Data_Quality).")
hdr = ["Period", "Year", "Refugees (UNHCR mandate)", "Palestine refugees (UNRWA)", "Asylum-seekers",
       "IDPs - conflict (stock)", "IDPs - disaster (stock)", "New displacements - conflict", "New displacements - disaster"]
for j, h in enumerate(hdr, 1):
    c = wsT.cell(row=4, column=j, value=h)
    c.font, c.fill = h_font, h_fill
    c.alignment = Alignment(wrap_text=True, horizontal="center", vertical="center")
wsT.row_dimensions[4].height = 42
periods = cov.PeriodLabel.tolist()
for i, p in enumerate(periods, 5):
    wsT.cell(row=i, column=1, value=p)
    wsT.cell(row=i, column=2, value=f'=VALUE(RIGHT(A{i},4))')
    for j, code in zip([3, 4, 5], ["REF_UNHCR", "REF_UNRWA", "ASY"]):
        wsT.cell(row=i, column=j, value=f'=SUMIFS(tblUNHCRHost[Population],tblUNHCRHost[PeriodLabel],$A{i},tblUNHCRHost[PopTypeCode],"{code}")')
    for j, col in zip([6, 7, 8, 9], ["Conflict Stock", "Disaster Stock", "Conflict Flows", "Disaster Flows"]):
        wsT.cell(row=i, column=j, value=f'=IF(LEFT($A{i},3)="Mid","",SUMIFS(tblIDMC[{col}],tblIDMC[Year],$B{i}))')
    for j in range(1, 10):
        cc = wsT.cell(row=i, column=j)
        cc.font = body
        cc.number_format = NUM if j > 2 else "0"
        cc.border = Border(bottom=thin)
last = 4 + len(periods)
for j, w in enumerate([12, 8, 18, 18, 16, 18, 18, 20, 20], 1):
    wsT.column_dimensions[get_column_letter(j)].width = w

ch = LineChart()
ch.title = "Internally displaced people (stock, end of year)"
ch.y_axis.title, ch.x_axis.title = "People", "Year"
data = Reference(wsT, min_col=6, max_col=7, min_row=4, max_row=last - 1)
ch.add_data(data, titles_from_data=True)
ch.set_categories(Reference(wsT, min_col=1, min_row=5, max_row=last - 1))
ch.series[0].graphicalProperties.line.solidFill = NAVY
ch.series[1].graphicalProperties.line.solidFill = "5BC0BE"
ch.y_axis.number_format = '#,##0,,"M"'
ch.height, ch.width = 8, 17
for c_ in (ch,):
    c_.roundedCorners = False
    c_.legend.position = "b"
    c_.legend.overlay = False
    c_.title.overlay = False
    c_.x_axis.delete = False
    c_.y_axis.delete = False
wsT.add_chart(ch, f"A{last + 3}")

ch2 = BarChart()
ch2.type = "col"
ch2.title = "New internal displacements by cause"
ch2.grouping = "stacked"
ch2.overlap = 100
ch2.add_data(Reference(wsT, min_col=8, max_col=9, min_row=4, max_row=last - 1), titles_from_data=True)
ch2.set_categories(Reference(wsT, min_col=1, min_row=5, max_row=last - 1))
ch2.series[0].graphicalProperties.solidFill = NAVY
ch2.series[1].graphicalProperties.solidFill = "5BC0BE"
ch2.y_axis.number_format = '#,##0,,"M"'
ch2.height, ch2.width = 8, 17
ch2.roundedCorners = False
ch2.legend.position = "b"
ch2.legend.overlay = False
ch2.title.overlay = False
ch2.x_axis.delete = False
ch2.y_axis.delete = False
wsT.add_chart(ch2, f"F{last + 3}")

# Top 10 sheet
wsK = wb.create_sheet("Top10", 2)
title(wsK, "Top 10 countries - latest period", "Ranking chosen in Python; values are live formulas.")
mid = host[(host.PeriodLabel == "Mid-2026") & (host.PopTypeCode == "REF_UNHCR")].nlargest(10, "Population")
om = orig[(orig.PeriodLabel == "Mid-2026") & (orig.PopTypeCode == "REF_UNHCR")]
om = om[~om.OriginISO3.isin(["UKN", "STA"])].nlargest(10, "Population")
idp = idw[idw.Year == 2025].nlargest(10, "Conflict Stock")
blocks = [
    ("Top refugee-hosting countries (Mid-2026)", mid.HostCountry.tolist(),
     lambda r: f'=SUMIFS(tblUNHCRHost[Population],tblUNHCRHost[PeriodLabel],"Mid-2026",tblUNHCRHost[PopTypeCode],"REF_UNHCR",tblUNHCRHost[HostCountry],A{r})', UNHCR),
    ("Top countries of origin (Mid-2026)", om.OriginCountry.tolist(),
     lambda r: f'=SUMIFS(tblUNHCROrigin[Population],tblUNHCROrigin[PeriodLabel],"Mid-2026",tblUNHCROrigin[PopTypeCode],"REF_UNHCR",tblUNHCROrigin[OriginCountry],A{r})', UNHCR),
    ("Top conflict IDP countries (end-2025)", idp.Country.tolist(),
     lambda r: f'=SUMIFS(tblIDMC[Conflict Stock],tblIDMC[Year],2025,tblIDMC[Country],A{r})', NAVY),
    ("Top Phase 3+ countries (current IPC/CH)", ipc.head(10).Country.tolist(),
     lambda r: f'=SUMIFS(tblIPC[Phase3Plus],tblIPC[Country],A{r})', "E67800"),
]
row = 4
for ttl, names_, f_, color in blocks:
    wsK.cell(row=row, column=1, value=ttl).font = Font(name=F, bold=True, size=11, color=NAVY)
    wsK.cell(row=row + 1, column=1, value="Country").font = h_font
    wsK.cell(row=row + 1, column=1).fill = h_fill
    wsK.cell(row=row + 1, column=2, value="People").font = h_font
    wsK.cell(row=row + 1, column=2).fill = h_fill
    for k, nm in enumerate(names_):
        r = row + 2 + k
        wsK.cell(row=r, column=1, value=nm).font = body
        c = wsK.cell(row=r, column=2, value=f_(r))
        c.font, c.number_format = body, NUM
    bc = BarChart()
    bc.type = "bar"
    bc.title = ttl
    bc.add_data(Reference(wsK, min_col=2, min_row=row + 1, max_row=row + 11), titles_from_data=True)
    bc.set_categories(Reference(wsK, min_col=1, min_row=row + 2, max_row=row + 11))
    bc.series[0].graphicalProperties.solidFill = color
    bc.y_axis.number_format = '#,##0,,"M"'
    bc.x_axis.scaling.orientation = "maxMin"
    bc.legend = None
    bc.height, bc.width = 7, 14
    bc.roundedCorners = False
    bc.title.overlay = False
    bc.x_axis.delete = False
    bc.y_axis.delete = False
    wsK.add_chart(bc, f"D{row}")
    row += 15
wsK.column_dimensions["A"].width = 34
wsK.column_dimensions["B"].width = 16

# Data quality sheet
wsQ = wb.create_sheet("Data_Quality", 3)
title(wsQ, "Data quality & coverage checks", "Official benchmarks are hardcoded inputs (blue) with source notes; dataset values are formulas.")
hdr = ["Check", "Period", "Dataset value", "Official value", "Coverage", "Official source"]
for j, h in enumerate(hdr, 1):
    c = wsQ.cell(row=4, column=j, value=h)
    c.font, c.fill = h_font, h_fill
checks = [
    ("Refugees under UNHCR mandate", "End-2024", '=SUMIFS(tblUNHCRHost[Population],tblUNHCRHost[PeriodLabel],"End-2024",tblUNHCRHost[PopTypeCode],"REF_UNHCR")', 31_000_000),
    ("Asylum-seekers", "End-2024", '=SUMIFS(tblUNHCRHost[Population],tblUNHCRHost[PeriodLabel],"End-2024",tblUNHCRHost[PopTypeCode],"ASY")', 8_400_000),
    ("Other people in need of int'l protection", "End-2024", '=SUMIFS(tblUNHCRHost[Population],tblUNHCRHost[PeriodLabel],"End-2024",tblUNHCRHost[PopTypeCode],"OIP")', 5_900_000),
    ("Palestine refugees (UNRWA)", "End-2024", '=SUMIFS(tblUNHCRHost[Population],tblUNHCRHost[PeriodLabel],"End-2024",tblUNHCRHost[PopTypeCode],"REF_UNRWA")', 5_900_000),
    ("IDPs - conflict & violence (IDMC)", "End-2024", '=SUMIFS(tblIDMC[Conflict Stock],tblIDMC[Year],2024)', 73_500_000),
]
for i, (a, b, fml, off) in enumerate(checks, 5):
    wsQ.cell(row=i, column=1, value=a)
    wsQ.cell(row=i, column=2, value=b)
    wsQ.cell(row=i, column=3, value=fml).number_format = NUM
    c = wsQ.cell(row=i, column=4, value=off)
    c.number_format = NUM
    wsQ.cell(row=i, column=5, value=f"=IFERROR(C{i}/D{i},0)").number_format = PCT
    wsQ.cell(row=i, column=6, value="UNHCR Global Trends 2024 (published 12 June 2025), unhcr.org/global-trends")
    for j in range(1, 7):
        wsQ.cell(row=i, column=j).font = body
    c.font = Font(name=F, size=10, color="0000FF")
wsQ.conditional_formatting.add("E5:E9", DataBarRule(start_type="num", start_value=0, end_type="num", end_value=1, color=UNHCR))

r0 = 12
wsQ.cell(row=r0, column=1, value="UNHCR refugees by period - reporting coverage").font = Font(name=F, bold=True, size=11, color=NAVY)
for j, h in enumerate(["Period", "Refugees in dataset", "Host countries reporting"], 1):
    c = wsQ.cell(row=r0 + 1, column=j, value=h)
    c.font, c.fill = h_font, h_fill
for i, p in enumerate(periods, r0 + 2):
    wsQ.cell(row=i, column=1, value=p).font = body
    c = wsQ.cell(row=i, column=2, value=f'=SUMIFS(tblUNHCRHost[Population],tblUNHCRHost[PeriodLabel],A{i},tblUNHCRHost[PopTypeCode],"REF_UNHCR")')
    c.number_format, c.font = NUM, body
    c = wsQ.cell(row=i, column=3, value=int(cov.loc[cov.PeriodLabel == p, "HostCountriesReporting"].iloc[0]))
    c.font = Font(name=F, size=10, color="0000FF")
wsQ.cell(row=r0 + 2 + len(periods), column=1,
         value="Host-country counts are computed in 02_Scripts/01_clean_and_model.py (distinct asylum countries with REF_UNHCR > 0).").font = Font(name=F, italic=True, size=9, color="5B6770")
notes_r = r0 + 4 + len(periods)
notes = [
    "Key findings",
    "1. The UNHCR extract holds only the 'National disaggregate' reporting type, so several large hosts (Uganda, Pakistan, Lebanon, Sudan, Bangladesh, Ethiopia) are missing in 2018-2025.",
    "2. Mid-2026 is the most complete UNHCR period (169 host countries) and is used for headline refugee KPIs.",
    "3. 48 exact duplicate UNHCR rows (419 people) were removed; 5,967 IDP_IDMC rows were excluded to avoid double counting with IDMC.",
    "4. IDMC conflict IDPs match the official end-2024 figure (100%). Blank IDMC cells mean 'not reported', not zero.",
    "5. IPC/CH: Phase 3+ = Phase 3 + 4 + 5 holds for all 39 countries. Coverage % = share of the national population analysed.",
]
for k, t in enumerate(notes):
    c = wsQ.cell(row=notes_r + k, column=1, value=t)
    c.font = Font(name=F, bold=(k == 0), size=10 if k else 11, color=NAVY if k == 0 else "000000")
for j, w in enumerate([40, 20, 18, 18, 12, 70], 1):
    wsQ.column_dimensions[get_column_letter(j)].width = w

# Cover
ws = wb["Cover"]
ws.sheet_view.showGridLines = False
ws["B2"] = "Global Humanitarian Crisis Analysis"
ws["B2"].font = Font(name=F, bold=True, size=22, color=NAVY)
ws["B3"] = "Internal displacement, refugees and acute food insecurity, 2015-2026"
ws["B3"].font = Font(name=F, size=12, color="5B6770")
ws["B5"] = "Headline figures"
ws["B5"].font = Font(name=F, bold=True, size=12, color=NAVY)
kpis = [
    ("Refugees under UNHCR mandate (Mid-2026)", "=INDEX(Trends!C:C,MATCH(\"Mid-2026\",Trends!A:A,0))", UNHCR),
    ("Conflict IDPs, end-2025 (IDMC)", "=INDEX(Trends!F:F,MATCH(\"End-2025\",Trends!A:A,0))", NAVY),
    ("Disaster IDPs, end-2025 (IDMC)", "=INDEX(Trends!G:G,MATCH(\"End-2025\",Trends!A:A,0))", "5BC0BE"),
    ("People in IPC/CH Phase 3+ (current analyses)", "=SUM(tblIPC[Phase3Plus])", "E67800"),
    ("People in Phase 5 - Catastrophe", "=SUM(tblIPC[Phase5])", "640000"),
]
for k, (lab, fml, col) in enumerate(kpis):
    r = 6 + k
    ws.cell(row=r, column=2, value=lab).font = Font(name=F, size=11)
    c = ws.cell(row=r, column=3, value=fml)
    c.font = Font(name=F, bold=True, size=13, color=col)
    c.number_format = "#,##0"
    c.alignment = Alignment(horizontal="right")
ws["B12"] = "Sheets"
ws["B12"].font = Font(name=F, bold=True, size=12, color=NAVY)
guide = [
    ("Trends", "Yearly totals for each population group + charts"),
    ("Top10", "Top 10 hosts, origins, IDP countries and Phase 3+ countries"),
    ("Data_Quality", "Coverage vs official figures and cleaning log"),
    ("UNHCR_ByHost / UNHCR_ByOrigin", "UNHCR populations by period, country and population type"),
    ("UNHCR_Demographics", "UNHCR populations by sex and age group"),
    ("IDMC_Displacement", "IDPs (stock) and new displacements (flows) by cause"),
    ("IPC_FoodInsecurity", "Current IPC/CH phase populations by country"),
]
for k, (a, b) in enumerate(guide):
    ws.cell(row=13 + k, column=2, value=a).font = Font(name=F, bold=True, size=10)
    ws.cell(row=13 + k, column=3, value=b).font = body
ws["B21"] = "Sources"
ws["B21"].font = Font(name=F, bold=True, size=12, color=NAVY)
srcs = ["UNHCR Refugee Data Finder - national disaggregate extract, 2015 to mid-2026",
        "IDMC Global Internal Displacement Database (GIDD), last update 31 Aug 2026, CC BY-NC 4.0",
        "IPC / Cadre Harmonise - numbers by country, downloaded 5 Dec 2026",
        "Prepared by Mohamed Salih - salihmohamed169@gmail.com"]
for k, s in enumerate(srcs):
    ws.cell(row=22 + k, column=2, value=s).font = body
ws.column_dimensions["A"].width = 3
ws.column_dimensions["B"].width = 50
ws.column_dimensions["C"].width = 60
for k, logo in enumerate(["unhcr_logo.png", "wfp_logo.png"]):
    p = ROOT / "06_Assets" / logo
    if p.exists():
        img = XLImage(str(p))
        ratio = img.width / img.height
        img.height = 40
        img.width = int(40 * ratio)
        ws.add_image(img, f"{'E' if k == 0 else 'E'}{2 + k * 3}")

for s in wb.worksheets:
    s.sheet_properties.tabColor = {"Cover": NAVY, "Trends": UNHCR, "Top10": UNHCR, "Data_Quality": "E67800"}.get(s.title, "B8C4D0")

wb.save(OUT / "Global_Humanitarian_Analysis.xlsx")
print("saved")
