"""
Task 2 - Customer Retention & Churn Analysis
Generates a realistic SaaS/subscription customer dataset with signup cohorts,
plan tiers, support interactions, and churn outcomes - with built-in causal
structure (churn driven by plan type, support tickets, and payment issues)
so the analysis produces genuine, defensible findings.
"""
import numpy as np
import pandas as pd
from datetime import datetime, timedelta

rng = np.random.default_rng(7)

n_customers = 3000
plans = ["Basic", "Standard", "Premium"]
plan_price = {"Basic": 499, "Standard": 999, "Premium": 1999}
regions = ["North", "South", "East", "West"]
acquisition = ["Organic Search", "Paid Ads", "Referral", "Social Media", "Email Campaign"]

signup_start = datetime(2023, 1, 1)
signup_end = datetime(2025, 6, 30)
signup_range_days = (signup_end - signup_start).days
analysis_date = datetime(2025, 12, 31)

rows = []
for i in range(n_customers):
    cust_id = f"CUST-{i+1:05d}"
    signup_offset = rng.integers(0, signup_range_days)
    signup_date = signup_start + timedelta(days=int(signup_offset))
    plan = rng.choice(plans, p=[0.45, 0.35, 0.20])
    region = rng.choice(regions)
    channel = rng.choice(acquisition, p=[0.30, 0.25, 0.20, 0.15, 0.10])
    autopay = rng.choice([1, 0], p=[0.7, 0.3])
    support_tickets = int(rng.poisson(1.2 if plan == "Basic" else 0.7))
    late_payments = int(rng.poisson(0.8 if autopay == 0 else 0.15))
    onboarding_completed = rng.choice([1, 0], p=[0.72, 0.28])

    # base monthly churn hazard depends on plan, support tickets, late payments, onboarding
    base_hazard = {"Basic": 0.022, "Standard": 0.012, "Premium": 0.006}[plan]
    hazard = base_hazard
    hazard += 0.006 * support_tickets
    hazard += 0.012 * late_payments
    hazard += 0.012 if onboarding_completed == 0 else -0.003
    hazard += 0.004 if autopay == 0 else 0
    hazard = max(0.003, min(hazard, 0.5))

    # simulate month-by-month survival up to analysis_date
    months_active = 0
    max_months = int((analysis_date - signup_date).days / 30.44)
    churned = 0
    for m in range(max_months):
        months_active += 1
        if rng.random() < hazard:
            churned = 1
            break

    status = "Churned" if churned else "Active"
    tenure_months = months_active

    rows.append({
        "Customer ID": cust_id,
        "Signup Date": signup_date.strftime("%Y-%m-%d"),
        "Plan": plan,
        "Region": region if rng.random() > 0.04 else f"{region} ",
        "Acquisition Channel": channel,
        "Autopay Enabled": autopay,
        "Onboarding Completed": onboarding_completed,
        "Support Tickets": support_tickets,
        "Late Payments": late_payments if rng.random() > 0.02 else None,
        "Tenure (Months)": tenure_months,
        "Monthly Charges": plan_price[plan] + rng.integers(-20, 21),
        "Status": status,
    })

df = pd.DataFrame(rows)

# duplicate a few rows
dupes = df.sample(frac=0.012, random_state=5)
df = pd.concat([df, dupes], ignore_index=True)
df = df.sample(frac=1, random_state=9).reset_index(drop=True)

df.to_csv("/home/claude/FUTURE_DS_02/data/raw_customer_data.csv", index=False)
print("Rows generated:", len(df))
print("Churn rate (raw):", (df["Status"] == "Churned").mean().round(4))
print(df.head(8).to_string())
