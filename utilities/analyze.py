import numpy as np
import pandas as pd

def get_regional_performance(df):
    performance = df.groupby("Region").agg(
        Total_Sales = ("Sales", "sum"),
        Total_Profit = ("Profit", "sum"),
        Count = ("Sales", "count"),
    ).sort_values("Total_Sales", ascending=False).reset_index()

    print(f"Regional Performance:\n{performance}")