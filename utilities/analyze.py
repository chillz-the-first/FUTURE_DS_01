import numpy as np
import pandas as pd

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



