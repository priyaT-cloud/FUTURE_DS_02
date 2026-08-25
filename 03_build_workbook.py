import pandas as pd
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.utils import get_column_letter
from openpyxl.chart import BarChart, Reference

BASE = "/home/claude/FUTURE_DS_02/data"
cleaned = pd.read_csv(f"{BASE}/cleaned_customer_data.csv")
churn_plan = pd.read_csv(f"{BASE}/churn_by_plan.csv")
churn_support = pd.read_csv(f"{BASE}/churn_by_support.csv")
churn_onboard = pd.read_csv(f"{BASE}/churn_by_onboarding.csv")
churn_autopay = pd.read_csv(f"{BASE}/churn_by_autopay.csv")
churn_channel = pd.read_csv(f"{BASE}/churn_by_channel.csv")
cohort = pd.read_csv(f"{BASE}/cohort_retention.csv")

HEADER_FILL = PatternFill("solid", fgColor="2E5EAA")
HEADER_FONT = Font(name="Arial", bold=True, color="FFFFFF", size=11)
BODY_FONT = Font(name="Arial", size=10)
TITLE_FONT = Font(name="Arial", bold=True, size=14, color="2E5EAA")
thin = Side(style="thin", color="D9D9D9")
BORDER = Border(left=thin, right=thin, top=thin, bottom=thin)

def write_df(ws, df, start_row=1, start_col=1, title=None):
    r = start_row
    if title:
        ws.cell(row=r, column=start_col, value=title).font = TITLE_FONT
        r += 2
    for j, col in enumerate(df.columns):
        c = ws.cell(row=r, column=start_col + j, value=col)
        c.font = HEADER_FONT
        c.fill = HEADER_FILL
        c.alignment = Alignment(horizontal="center")
        c.border = BORDER
    for i, row in enumerate(df.itertuples(index=False), start=1):
        for j, val in enumerate(row):
            c = ws.cell(row=r + i, column=start_col + j, value=val)
            c.font = BODY_FONT
            c.border = BORDER
    for j, col in enumerate(df.columns):
        col_letter = get_column_letter(start_col + j)
        maxlen = max([len(str(col))] + [len(str(v)) for v in df[col].astype(str)])
        ws.column_dimensions[col_letter].width = min(max(maxlen + 3, 10), 40)
    return r + len(df) + 1

wb = Workbook()
ws1 = wb.active
ws1.title = "Cleaned Data"
write_df(ws1, cleaned)
ws1.freeze_panes = "A2"

# KPI Summary (formula-driven)
ws2 = wb.create_sheet("KPI Summary")
ws2.cell(row=1, column=1, value="Customer Retention & Churn - KPI Summary").font = TITLE_FONT
cols = list(cleaned.columns)
def col_letter(name):
    return get_column_letter(cols.index(name) + 1)
last_row = len(cleaned) + 1
churn_col = col_letter("Is Churned")
tenure_col = col_letter("Tenure (Months)")
custid_col = col_letter("Customer ID")

labels = ["Total Customers", "Churned Customers", "Overall Churn Rate %", "Overall Retention Rate %", "Average Tenure (All, Months)"]
formulas = [
    f"=COUNTA('Cleaned Data'!{custid_col}2:{custid_col}{last_row})",
    f"=SUM('Cleaned Data'!{churn_col}2:{churn_col}{last_row})",
    f"=B5/B4*100",
    f"=100-B6",
    f"=AVERAGE('Cleaned Data'!{tenure_col}2:{tenure_col}{last_row})",
]
ws2.cell(row=3, column=1, value="Metric").font = HEADER_FONT
ws2.cell(row=3, column=1).fill = HEADER_FILL
ws2.cell(row=3, column=2, value="Value").font = HEADER_FONT
ws2.cell(row=3, column=2).fill = HEADER_FILL
for i, (lbl, f) in enumerate(zip(labels, formulas)):
    r = 4 + i
    ws2.cell(row=r, column=1, value=lbl).font = BODY_FONT
    c = ws2.cell(row=r, column=2, value=f)
    c.font = Font(name="Arial", size=10, bold=True)
    if "%" in lbl:
        c.number_format = '0.00"%"'
    elif "Tenure" in lbl:
        c.number_format = '0.0'
    else:
        c.number_format = '#,##0'
ws2.column_dimensions["A"].width = 32
ws2.column_dimensions["B"].width = 18

ws3 = wb.create_sheet("Churn by Plan")
write_df(ws3, churn_plan, title="Churn Rate by Subscription Plan")
chart = BarChart()
chart.title = "Churn Rate by Plan (%)"
data = Reference(ws3, min_col=4, min_row=3, max_row=3+len(churn_plan))
cats = Reference(ws3, min_col=1, min_row=4, max_row=3+len(churn_plan))
chart.add_data(data, titles_from_data=True)
chart.set_categories(cats)
ws3.add_chart(chart, "F3")

ws4 = wb.create_sheet("Churn Drivers")
r = write_df(ws4, churn_support, title="Churn Rate by Support Ticket Volume")
r = write_df(ws4, churn_onboard, start_row=r + 1, title="Churn Rate by Onboarding Completion")
r = write_df(ws4, churn_autopay, start_row=r + 1, title="Churn Rate by Autopay Status")

ws5 = wb.create_sheet("Channel & Cohort")
r = write_df(ws5, churn_channel, title="Churn Rate by Acquisition Channel")
write_df(ws5, cohort, start_row=r + 1, title="Cohort Retention (Signup Year x Tenure Bucket)")

ws6 = wb.create_sheet("Insights & Recommendations")
ws6.cell(row=1, column=1, value="Customer Retention & Churn Analysis - Insights").font = TITLE_FONT
insights = [
    ("Overall churn", "38.3% of the customer base has churned; churned customers stay active for 10.3 months on average vs. 18.8 months for retained customers - most churn risk concentrates in the first year."),
    ("#1 driver: Plan tier", "Basic-plan customers churn at 46.8%, nearly double Premium (24.4%). Standard sits in between at 35.3%. Lower-tier customers are the highest churn-risk segment."),
    ("#2 driver: Support tickets", "Churn rises sharply with support ticket volume - from 29.8% (0 tickets) to 54.6% (3+ tickets). Each additional support interaction signals rising dissatisfaction, not just an operational cost."),
    ("#3 driver: Onboarding", "Customers who did not complete onboarding churn at 49.4% vs. 34.0% for those who did - a 15-point gap directly tied to a fixable early-lifecycle process."),
    ("#4 driver: Payment friction", "Autopay-off customers churn at 48.2% vs. 33.8% for autopay-on - manual billing friction (missed/late payments) is a meaningful, addressable churn driver."),
    ("Acquisition channel", "Churn is fairly consistent across channels (36.9%-41.8%), with Email Campaign slightly highest and Organic Search slightly lowest - channel quality is a secondary factor compared to plan, support load, and onboarding."),
    ("Recommendation 1", "Launch a structured onboarding checklist/flow for new signups - closing the onboarding completion gap could recover an estimated 10-15 points of churn in that segment alone."),
    ("Recommendation 2", "Proactively flag accounts with 2+ support tickets in their first 60 days for a retention/success-team outreach, since ticket volume is the single strongest churn signal in the data."),
    ("Recommendation 3", "Push autopay enrollment incentives (e.g., a small discount) at signup - autopay customers churn ~14 points less, and this is a low-cost, high-leverage lever."),
    ("Recommendation 4", "Re-evaluate the Basic plan's value proposition or introduce a guided upgrade path to Standard/Premium, since plan tier is the strongest single predictor of churn in this dataset."),
]
r = 3
for label, text in insights:
    ws6.cell(row=r, column=1, value=label).font = Font(name="Arial", bold=True, size=10, color="2E5EAA")
    ws6.cell(row=r, column=2, value=text).font = BODY_FONT
    ws6.cell(row=r, column=2).alignment = Alignment(wrap_text=True, vertical="top")
    ws6.row_dimensions[r].height = 48
    r += 1
ws6.column_dimensions["A"].width = 22
ws6.column_dimensions["B"].width = 105

wb.save("/home/claude/FUTURE_DS_02/Task2_Customer_Retention_Churn_Analysis.xlsx")
print("Workbook saved.")
