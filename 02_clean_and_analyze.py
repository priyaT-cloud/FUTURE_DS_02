"""
Task 2 - Customer Retention & Churn Analysis
Cleaning + cohort/churn analysis pipeline.
"""
import pandas as pd
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

pd.set_option("display.width", 140)

RAW = "/home/claude/FUTURE_DS_02/data/raw_customer_data.csv"
df = pd.read_csv(RAW)

log = []
def note(msg):
    log.append(msg)
    print(msg)

note(f"Raw rows loaded: {len(df)}")

# 1. duplicates
before = len(df)
df = df.drop_duplicates(subset=["Customer ID"], keep="first")
note(f"Removed {before - len(df)} duplicate Customer ID rows")

# 2. clean text
df["Region"] = df["Region"].astype(str).str.strip()
df["Plan"] = df["Plan"].astype(str).str.strip()

# 3. missing values
missing_late = df["Late Payments"].isna().sum()
df["Late Payments"] = df["Late Payments"].fillna(0).astype(int)
note(f"Filled {missing_late} missing Late Payments values with 0")

# 4. types & derived fields
df["Signup Date"] = pd.to_datetime(df["Signup Date"])
df["Signup Cohort"] = df["Signup Date"].dt.to_period("M").astype(str)
df["Signup Year"] = df["Signup Date"].dt.year
df["Is Churned"] = (df["Status"] == "Churned").astype(int)
df["Tenure Bucket"] = pd.cut(df["Tenure (Months)"], bins=[-1, 3, 6, 12, 24, 100],
                              labels=["0-3 mo", "4-6 mo", "7-12 mo", "13-24 mo", "24+ mo"])

df.to_csv("/home/claude/FUTURE_DS_02/data/cleaned_customer_data.csv", index=False)
note(f"Final cleaned rows: {len(df)}")

# ============ ANALYSIS ============
total_customers = len(df)
total_churned = df["Is Churned"].sum()
overall_churn_rate = total_churned / total_customers * 100
avg_tenure_churned = df.loc[df["Is Churned"] == 1, "Tenure (Months)"].mean()
avg_tenure_active = df.loc[df["Is Churned"] == 0, "Tenure (Months)"].mean()

note("\n--- Overall KPIs ---")
note(f"Total Customers: {total_customers:,}")
note(f"Churned Customers: {total_churned:,}")
note(f"Overall Churn Rate: {overall_churn_rate:.2f}%")
note(f"Avg Tenure (Churned): {avg_tenure_churned:.1f} months")
note(f"Avg Tenure (Active): {avg_tenure_active:.1f} months")

# Churn by plan
churn_by_plan = df.groupby("Plan").agg(
    Customers=("Customer ID", "count"), Churned=("Is Churned", "sum")
)
churn_by_plan["Churn Rate %"] = (churn_by_plan["Churned"] / churn_by_plan["Customers"] * 100).round(2)
churn_by_plan.to_csv("/home/claude/FUTURE_DS_02/data/churn_by_plan.csv")

# Churn by support ticket volume
df["Support Bucket"] = pd.cut(df["Support Tickets"], bins=[-1, 0, 1, 2, 100],
                                labels=["0 tickets", "1 ticket", "2 tickets", "3+ tickets"])
churn_by_support = df.groupby("Support Bucket", observed=True).agg(
    Customers=("Customer ID", "count"), Churned=("Is Churned", "sum")
)
churn_by_support["Churn Rate %"] = (churn_by_support["Churned"] / churn_by_support["Customers"] * 100).round(2)
churn_by_support.to_csv("/home/claude/FUTURE_DS_02/data/churn_by_support.csv")

# Churn by onboarding
churn_by_onboard = df.groupby("Onboarding Completed").agg(
    Customers=("Customer ID", "count"), Churned=("Is Churned", "sum")
)
churn_by_onboard["Churn Rate %"] = (churn_by_onboard["Churned"] / churn_by_onboard["Customers"] * 100).round(2)
churn_by_onboard.index = churn_by_onboard.index.map({1: "Completed", 0: "Not Completed"})
churn_by_onboard.to_csv("/home/claude/FUTURE_DS_02/data/churn_by_onboarding.csv")

# Churn by autopay
churn_by_autopay = df.groupby("Autopay Enabled").agg(
    Customers=("Customer ID", "count"), Churned=("Is Churned", "sum")
)
churn_by_autopay["Churn Rate %"] = (churn_by_autopay["Churned"] / churn_by_autopay["Customers"] * 100).round(2)
churn_by_autopay.index = churn_by_autopay.index.map({1: "Autopay On", 0: "Autopay Off"})
churn_by_autopay.to_csv("/home/claude/FUTURE_DS_02/data/churn_by_autopay.csv")

# Churn by acquisition channel
churn_by_channel = df.groupby("Acquisition Channel").agg(
    Customers=("Customer ID", "count"), Churned=("Is Churned", "sum")
)
churn_by_channel["Churn Rate %"] = (churn_by_channel["Churned"] / churn_by_channel["Customers"] * 100).round(2)
churn_by_channel = churn_by_channel.sort_values("Churn Rate %", ascending=False)
churn_by_channel.to_csv("/home/claude/FUTURE_DS_02/data/churn_by_channel.csv")

# Cohort retention (signup year x tenure bucket -> % still active)
cohort = df.groupby(["Signup Year", "Tenure Bucket"], observed=True).agg(
    Customers=("Customer ID", "count"), Churned=("Is Churned", "sum")
).reset_index()
cohort["Retention Rate %"] = (100 - cohort["Churned"] / cohort["Customers"] * 100).round(2)
cohort.to_csv("/home/claude/FUTURE_DS_02/data/cohort_retention.csv", index=False)

note("\n--- Churn by Plan ---")
note(churn_by_plan.to_string())
note("\n--- Churn by Support Ticket Volume ---")
note(churn_by_support.to_string())
note("\n--- Churn by Onboarding Completion ---")
note(churn_by_onboard.to_string())
note("\n--- Churn by Autopay ---")
note(churn_by_autopay.to_string())
note("\n--- Churn by Acquisition Channel ---")
note(churn_by_channel.to_string())

# ============ CHARTS ============
plt.style.use("seaborn-v0_8-whitegrid")
COLOR = "#2E5EAA"
RED = "#D9534F"

# 1. Churn rate by plan
fig, ax = plt.subplots(figsize=(7, 5))
ax.bar(churn_by_plan.index, churn_by_plan["Churn Rate %"], color=[COLOR, "#5B9BD5", "#8EB4E3"])
ax.set_title("Churn Rate by Plan Tier", fontsize=13, fontweight="bold")
ax.set_ylabel("Churn Rate (%)")
for i, v in enumerate(churn_by_plan["Churn Rate %"]):
    ax.text(i, v + 0.5, f"{v}%", ha="center", fontweight="bold")
plt.tight_layout()
plt.savefig("/home/claude/FUTURE_DS_02/charts/01_churn_by_plan.png", dpi=150)
plt.close()

# 2. Churn rate by support tickets
fig, ax = plt.subplots(figsize=(7, 5))
ax.bar(churn_by_support.index.astype(str), churn_by_support["Churn Rate %"], color=RED)
ax.set_title("Churn Rate by Support Ticket Volume", fontsize=13, fontweight="bold")
ax.set_ylabel("Churn Rate (%)")
plt.tight_layout()
plt.savefig("/home/claude/FUTURE_DS_02/charts/02_churn_by_support.png", dpi=150)
plt.close()

# 3. Onboarding vs autopay churn comparison
fig, axes = plt.subplots(1, 2, figsize=(11, 5))
axes[0].bar(churn_by_onboard.index, churn_by_onboard["Churn Rate %"], color=[COLOR, RED])
axes[0].set_title("Churn: Onboarding Completed vs Not")
axes[0].set_ylabel("Churn Rate (%)")
axes[1].bar(churn_by_autopay.index, churn_by_autopay["Churn Rate %"], color=[COLOR, RED])
axes[1].set_title("Churn: Autopay On vs Off")
plt.tight_layout()
plt.savefig("/home/claude/FUTURE_DS_02/charts/03_onboarding_autopay.png", dpi=150)
plt.close()

# 4. Tenure distribution: churned vs active
fig, ax = plt.subplots(figsize=(9, 5))
ax.hist(df.loc[df["Is Churned"] == 1, "Tenure (Months)"], bins=20, alpha=0.6, label="Churned", color=RED)
ax.hist(df.loc[df["Is Churned"] == 0, "Tenure (Months)"], bins=20, alpha=0.6, label="Active", color=COLOR)
ax.set_title("Customer Tenure Distribution: Churned vs Active", fontsize=13, fontweight="bold")
ax.set_xlabel("Tenure (Months)")
ax.set_ylabel("Number of Customers")
ax.legend()
plt.tight_layout()
plt.savefig("/home/claude/FUTURE_DS_02/charts/04_tenure_distribution.png", dpi=150)
plt.close()

# 5. Churn rate by acquisition channel
fig, ax = plt.subplots(figsize=(9, 5))
ax.barh(churn_by_channel.index, churn_by_channel["Churn Rate %"], color=COLOR)
ax.set_title("Churn Rate by Acquisition Channel", fontsize=13, fontweight="bold")
ax.set_xlabel("Churn Rate (%)")
plt.tight_layout()
plt.savefig("/home/claude/FUTURE_DS_02/charts/05_churn_by_channel.png", dpi=150)
plt.close()

with open("/home/claude/FUTURE_DS_02/data/analysis_log.txt", "w") as f:
    f.write("\n".join(log))

print("\nDone.")
