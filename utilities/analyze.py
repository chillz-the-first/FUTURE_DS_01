"""
Analysis and visualisation utilities for the Superstore project.

Provides one function per analytical question (regional performance, top
products, categories, revenue trends, discount diagnostics), plus a dashboard
builder that composes a 2x2 figure from those analyses.
"""

import os
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns

sns.set_theme(style="whitegrid")

DISCOUNT_BINS = [-0.001, 0.0, 0.15, 0.30, 0.50, 1.0]
DISCOUNT_LABELS = [
    "No Discount",
    "Light (1-15%)",
    "Moderate (16-30%)",
    "High (31-50%)",
    "Deep (50%+)",
]

COLOR_POSITIVE = "#90EE90"
COLOR_NEGATIVE = "#ff474c"


def get_regional_performance(df):
    """Aggregate sales, profit, and order count per region."""
    return (
        df.groupby("Region").agg(
            Total_Sales=("Sales", "sum"),
            Total_Profit=("Profit", "sum"),
            Count=("Sales", "count"),
        ).sort_values("Total_Sales", ascending=False).reset_index()
    )

def get_top_products(df):
    """Aggregate sales, profit, and order count per product, sorted by sales."""
    return (
        df.groupby("Product Name").agg(
            Total_Sales=("Sales", "sum"),
            Total_Profit=("Profit", "sum"),
            Count=("Sales", "count"),
        ).sort_values("Total_Sales", ascending=False).reset_index()
    )

def get_high_value_categories(df):
    """
    Aggregate sales/profit at three levels of granularity:
    - by Category
    - by Sub-Category (sorted by profit to make loss-makers obvious)
    - by Category + Sub-Category (hierarchical view)
    Returns all three so the caller can choose which to display.
    """
    categories = df.groupby("Category").agg(
        Total_Sales = ("Sales", "sum"),
        Total_Profit = ("Profit", "sum"),
        Count = ("Sales", "count"),
    ).sort_values("Total_Sales", ascending=False).reset_index()

    sub_categories = df.groupby("Sub-Category").agg(
        Total_Sales = ("Sales", "sum"),
        Total_Profit = ("Profit", "sum"),
        Count = ("Sales", "count"),
    ).sort_values("Total_Profit", ascending=False).reset_index()

    combined = df.groupby(["Category", "Sub-Category"]).agg(
        Total_Sales = ("Sales", "sum"),
        Total_Profit = ("Profit", "sum"),
        Count = ("Sales", "count"),
    )

    return categories, sub_categories, combined

def get_revenue_trends(df):
    """
    Aggregate sales and profit by month, returning a tidy time series.

    Works on a local copy so the caller's DataFrame isn't mutated with the
    intermediate 'Month' column.
    """
    df = df.copy()
    df["Month"] = df["Order Date"].dt.to_period("M")

    return (
        df.groupby("Month").agg(
            Total_Sales=("Sales", "sum"),
            Total_Profit=("Profit", "sum"),
        ).sort_values("Month").reset_index()
    )

def discount_analysis(df):
    """
    Bin orders into discount tiers and compute the typical profit per tier.

    The key question this answers: at what discount level does the average
    order start losing money? Works on a local copy to avoid silently
    adding a 'Discount_Tier' column to the caller's DataFrame.
    """
    df = df.copy()
    df["Discount_Tier"] = pd.cut(
        df["Discount"],
        bins=[-0.001, 0.0, 0.15, 0.30, 0.50, 1.0],
        labels=["No Discount", "Light (1-15%)", "Moderate (16-30%)", "High (31-50%)", "Deep (50%+)"],
        include_lowest=True,
    )

    return (
        df.groupby("Discount_Tier", observed=False).agg(
            Avg_Profit=("Profit", "mean"),
            Avg_Sales=("Sales", "mean"),
            Count=("Sales", "count"),
        ).sort_values("Avg_Profit", ascending=False).reset_index()
    )

def sub_category_analysis(df):
    """
    Per-sub-category view of average discount alongside average profit.

    Used to test whether heavily-discounted sub-categories are the same ones
    losing money — a more nuanced question than the order-level cut.
    """
    grouped = df.groupby("Sub-Category", observed=False).agg(
        Avg_Discount = ("Discount", "mean"),
        Avg_Profit = ("Profit", "mean"),
        Total_Profit = ("Profit", "sum"),
        Count = ("Sales", "count"),
    ).sort_values("Avg_Discount", ascending=False).reset_index()

    grouped["Discount_Tier"] = pd.cut(
        grouped["Avg_Discount"],
        bins=DISCOUNT_BINS,
        labels=DISCOUNT_LABELS,
        include_lowest=True,
    )

    return grouped

def plot_regional(performance, ax):
    """Grouped bar chart: sales vs profit per region."""
    data = performance.drop(columns=["Count"])
    melted = data.melt(id_vars="Region", var_name="Metric", value_name="Amount")

    sns.barplot(
        data=melted,
        x="Region",
        y="Amount",
        hue="Metric",
        palette="Set2",
        ax=ax,
    )
    ax.set_title("Regional performance")
    ax.set(xlabel="Region", ylabel="Amount ($)")

    for container in ax.containers:
        ax.bar_label(container, fmt="$%.0f", fontsize=10, padding=3)


def plot_sub_category(sub, ax):
    """Bar chart of total profit per sub-category, red for unprofitable."""
    colors = [COLOR_NEGATIVE if v < 0 else COLOR_POSITIVE for v in sub["Total_Profit"]]

    sns.barplot(
        data=sub,
        x="Sub-Category",
        y="Total_Profit",
        palette=colors,
        hue="Sub-Category",
        legend=False,
        ax=ax,
    )
    ax.set_title("Profit by sub-category")
    ax.set(xlabel="Sub-Category", ylabel="Total Profit ($)")
    ax.tick_params(axis="x", rotation=45)

    for container in ax.containers:
        ax.bar_label(container, fmt="%.0f", fontsize=10, padding=3, label_type="edge")


def plot_revenue_trend(revenue, ax):
    """Line chart of monthly sales and profit across the full date range."""
    revenue = revenue.copy()
    if isinstance(revenue["Month"].dtype, pd.PeriodDtype):
        revenue["Month"] = revenue["Month"].dt.to_timestamp()

    melted = revenue.melt(id_vars="Month", var_name="Metric", value_name="Amount")

    sns.lineplot(
        data=melted,
        x="Month",
        y="Amount",
        hue="Metric",
        marker="o",
        palette="Set2",
        ax=ax,
        linewidth=2,
    )
    ax.set_title("Monthly revenue trend")
    ax.set(xlabel="Month", ylabel="Revenue ($)")

def plot_discount(discount, ax):
    """Bar chart of average profit per discount tier — the profit cliff."""
    colors = [COLOR_NEGATIVE if v < 0 else COLOR_POSITIVE for v in discount["Avg_Profit"]]

    sns.barplot(
        data=discount,
        x="Discount_Tier",
        y="Avg_Profit",
        palette=colors,
        hue="Discount_Tier",
        legend=False,
        ax=ax,
    )
    ax.set_title("Average profit per discount tier")
    ax.set(xlabel="Discount Tier", ylabel="Average Profit ($)")

    for container in ax.containers:
        ax.bar_label(container, fmt="$%.0f", fontsize=10, padding=3, label_type="edge")

def get_dashboard(performance, sub, revenue, discount, output_path="../outputs/dashboard.png"):
    """
    Build the 2x2 dashboard from pre-computed analysis tables and save it.

    Each panel is delegated to a dedicated plot function so the layout logic
    stays small and each chart can be modified or reused independently.
    """
    os.makedirs(os.path.dirname(output_path), exist_ok=True)

    fig, axes = plt.subplots(nrows=2, ncols=2, figsize=(16, 12))

    plot_regional(performance, axes[0, 0])
    plot_sub_category(sub, axes[0, 1])
    plot_revenue_trend(revenue, axes[1, 0])
    plot_discount(discount, axes[1, 1])

    plt.tight_layout()
    plt.savefig(output_path, dpi=150, bbox_inches="tight")
    plt.show()
