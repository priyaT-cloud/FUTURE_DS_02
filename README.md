# FUTURE_DS_02 — Customer Retention & Churn Analysis

**Future Interns — Data Science & Analytics Internship, Task 2**

![Dashboard](charts/Task2_Dashboard.png)

## Objective
Analyze customer/subscription data to identify churn patterns, retention drivers, and customer
lifetime trends for a subscription-based (SaaS-style) business.

## Dataset
A simulated subscription customer base (3,000 customers, signups Jan 2023–Jun 2025, observed
through Dec 2025) with plan tier, acquisition channel, autopay status, onboarding completion,
support ticket volume, tenure, and churn status.

*(Per the task's dataset guidance, this can be swapped for the
[Telco Customer Churn dataset](https://www.kaggle.com/datasets/blastchar/telco-customer-churn)
on Kaggle using the same cleaning/analysis pipeline — the columns map closely.)*

## Tools Used
- **Python (pandas, matplotlib)** — cleaning, cohort/segment analysis, charting
- **Excel (openpyxl)** — final KPI dashboard workbook with live formulas

## Data Cleaning Steps
1. Removed 36 duplicate `Customer ID` rows
2. Trimmed inconsistent whitespace in `Region`
3. Filled 62 missing `Late Payments` values with 0 (no record = no late payment on file)
4. Parsed `Signup Date`; derived `Signup Cohort`, `Signup Year`, `Is Churned` (binary), and
   `Tenure Bucket` (0-3, 4-6, 7-12, 13-24, 24+ months) for cohort analysis

## Key Insights
- **Overall churn rate: 38.3%** — churned customers last 10.3 months on average vs. 18.8 months
  for retained customers
- **Plan tier is the strongest single driver**: Basic churns at 46.8% vs. 24.4% for Premium
- **Support ticket volume tracks churn almost linearly**: 29.8% (0 tickets) → 54.6% (3+ tickets)
- **Onboarding completion matters**: 49.4% churn if incomplete vs. 34.0% if completed (15-pt gap)
- **Payment friction matters**: Autopay-off customers churn at 48.2% vs. 33.8% autopay-on
- Acquisition channel has only a minor effect (36.9%–41.8% churn across channels) — plan,
  support load, and onboarding matter far more than how the customer was acquired

Full insights and 4 actionable recommendations are in the **Insights & Recommendations** tab of
the Excel workbook.

## Files
```
FUTURE_DS_02/
├── data/
│   └── cleaned_customer_data.csv                      # cleaned, analysis-ready dataset
├── charts/
│   ├── Task2_Dashboard.png                             # one-page dashboard overview
│   ├── 01_churn_by_plan.png
│   ├── 02_churn_by_support.png
│   ├── 03_onboarding_autopay.png
│   ├── 04_tenure_distribution.png
│   └── 05_churn_by_channel.png
├── 01_generate_raw_data.py
├── 02_clean_and_analyze.py
├── 03_build_workbook.py
├── Task2_Customer_Retention_Churn_Analysis.xlsx        # final deliverable
└── README.md
```

## How to Reproduce
```bash
python3 01_generate_raw_data.py
python3 02_clean_and_analyze.py
python3 03_build_workbook.py
```
Note: the raw dataset isn't included in this repo (only the cleaned output is) — running
`01_generate_raw_data.py` first recreates it before the cleaning step.
