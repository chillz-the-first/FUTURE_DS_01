import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns

sns.set_theme(style="whitegrid")


def get_regional_performance(df):
    performance = df.groupby("Region").agg(
        Total_Sales = ("Sales", "sum"),
        Total_Profit = ("Profit", "sum"),
        Count = ("Sales", "count"),
    ).sort_values("Total_Sales", ascending=False).reset_index()

    # print(f"Regional Performance:\n{performance}")
    return performance

def get_top_products(df):
    products = df.groupby("Product Name").agg(
        Total_Sales = ("Sales", "sum"),
        Total_Profit = ("Profit", "sum"),
        Count = ("Sales", "count"),
    ).sort_values("Total_Sales", ascending=False).reset_index()

    # products.columns = ["Product Name", "Total_Sales", "Total_Profit", "Count"]

    # print(f"Top Products:\n{products.head(10)}")
    return products

def get_high_value_categories(df):
    categories = df.groupby("Category").agg(
        Total_Sales = ("Sales", "sum"),
        Total_Profit = ("Profit", "sum"),
        Count = ("Sales", "count"),
    ).sort_values("Total_Sales", ascending=False).reset_index()
    # print(f"Most valuable categories:\n{categories}")

    sub_categories = df.groupby("Sub-Category").agg(
        Total_Sales = ("Sales", "sum"),
        Total_Profit = ("Profit", "sum"),
        Count = ("Sales", "count"),
    ).sort_values("Total_Profit", ascending=False).reset_index()
    # print(f"\n\nMost valuable sub-categories:\n{sub_categories}")

    combined = df.groupby(["Category", "Sub-Category"]).agg(
        Total_Sales = ("Sales", "sum"),
        Total_Profit = ("Profit", "sum"),
        Count = ("Sales", "count"),
    )
    # print(f"\n\nMost valuable categories and sub-categories combined:\n{combined}")

    return categories, sub_categories, combined

def get_revenue_trends(df):
    df["Month"] = df["Order Date"].dt.to_period("M")

    monthly_revenue = df.groupby("Month").agg(
        Total_Sales = ("Sales", "sum"),
        Total_Profit = ("Profit", "sum"),
    ).sort_values("Month").reset_index()

    # print(f"Monthly Revenue:\n{monthly_revenue}")

    return monthly_revenue

def discount_analysis(df):
    df["Discount_Tier"] = pd.cut(
        df["Discount"],
        bins=[-0.001, 0.0, 0.15, 0.30, 0.50, 1.0],
        labels=["No Discount", "Light (1-15%)", "Moderate (16-30%)", "High (31-50%)", "Deep (50%+)"],
        include_lowest=True,
    )

    bins_grouped = df.groupby("Discount_Tier", observed=False).agg(
        Avg_Profit = ("Profit", "mean"),
        Avg_Sales = ("Sales", "mean"),
        Count = ("Sales", "count"),
    ).sort_values("Avg_Profit", ascending=False).reset_index()

    return bins_grouped

def sub_category_analysis(df):
    sub_categories_grouped = df.groupby("Sub-Category", observed=False).agg(
        Avg_Discount = ("Discount", "mean"),
        Avg_Profit = ("Profit", "mean"),
        Total_Profit = ("Profit", "sum"),
        Count = ("Sales", "count"),
    ).sort_values("Avg_Discount", ascending=False).reset_index()

    sub_categories_grouped["Discount_Tier"] = pd.cut(
        sub_categories_grouped["Avg_Discount"],
        bins=[-0.001, 0.0, 0.15, 0.30, 0.50, 1.0],
        labels=["No Discount", "Light (1-15%)", "Moderate (16-30%)", "High (31-50%)", "Deep (50%+)"],
        include_lowest=True,
    )

    return sub_categories_grouped

def get_dashboard(df, performance, sub, revenue, discount):
    fig, axes = plt.subplots(nrows=2, ncols=2, figsize=(16, 12))
    # Current has only 1 row and 2 columns

    # Row 1, column 1
    performance = performance.drop(columns=["Count"])
    performance_melted = performance.melt(id_vars="Region", var_name="Metric", value_name="Amount")
    sns.barplot(
        data=performance_melted,
        x="Region",
        y="Amount",
        hue="Metric",
        palette="Set2",
        ax=axes[0, 0]
    )
    axes[0, 0].set_title("Regional performance")
    axes[0, 0].set(xlabel="Region", ylabel="Amount ($)")

    for container in axes[0, 0].containers:
        axes[0, 0].bar_label(container, fmt="$%.0f", fontsize=10, padding=3)

    # Row 1, column 2
    colors = ["#ff474c" if v < 0 else "#90EE90" for v in sub["Total_Profit"]]
    sns.barplot(
        data=sub,
        x="Sub-Category",
        y="Total_Profit",
        palette=colors,
        hue="Sub-Category",
        legend=False,
        ax=axes[0, 1],
    )
    axes[0, 1].set_title("Profit by sub-category")
    axes[0, 1].set(xlabel="Sub-Category", ylabel="Total Profit ($)")
    axes[0, 1].tick_params(axis="x", rotation=45)

    for container in axes[0, 1].containers:
        axes[0, 1].bar_label(container, fmt="%.0f", fontsize=10, padding=3, label_type="edge")

    # Row 2, column 1

    if pd.api.types.is_period_dtype(revenue["Month"]):
        revenue['Month'] = revenue['Month'].dt.to_timestamp()

    revenue_melted = revenue.melt(id_vars="Month", var_name="Metric", value_name="Amount")

    sns.lineplot(
        data=revenue_melted,
        x="Month",
        y="Amount",
        hue="Metric",
        marker="o",
        palette="Set2",
        ax=axes[1, 0],
        linewidth=2,
    )
    axes[1, 0].set_title("Monthly revenue trend")
    axes[1, 0].set(xlabel="Month", ylabel="Revenue ($)")

    # Row 2, column 2
    colors = ["#ff474c" if v < 0 else "#90EE90" for v in discount["Avg_Profit"]]
    sns.barplot(
        data=discount,
        x="Discount_Tier",
        y="Avg_Profit",
        palette=colors,
        hue="Discount_Tier",
        legend=False,
        ax=axes[1, 1],
    )
    axes[1, 1].set_title("Average profit per discount tier")
    axes[1, 1].set(xlabel="Discount Tier", ylabel="Average Profit ($)")

    for container in axes[1, 1].containers:
        axes[1, 1].bar_label(container, fmt="$%.0f", fontsize=10, padding=3, label_type="edge")

    plt.tight_layout()
    plt.savefig("../outputs/dashboard.png", dpi=150, bbox_inches="tight")
    plt.show()
