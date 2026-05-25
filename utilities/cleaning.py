import numpy as np
import pandas as pd

def report(df):
    print(f"Total rows: {df.shape[0]}, Total columns: {df.shape[1]}")

    total_dupes = df.duplicated().sum()
    print(f"\nDuplicate rows: {total_dupes}")

    null_values = df.isnull().sum()
    null_values = null_values[null_values != 0]
    if len(null_values) > 0:
        print("\nMissing values:")
        for col, val in null_values.items():
                print(f"{col}: {val} missing values")
    else:
        print("\nNo missing values")

    print("\nThe first and last 5 rows of the dataset:")
    print(df.head(5))
    print(df.tail(5))

    print()
    df.info()

def find_outliers(df, col):
    Q1 = df[col].quantile(0.25)
    Q3 = df[col].quantile(0.75)
    IQR = Q3 - Q1

    lower_bound = Q1 - 1.5 * IQR
    upper_bound = Q3 + 1.5 * IQR
    outliers = df[(df[col] < lower_bound) | (df[col] > upper_bound)].reset_index(drop=True)

    print(f"Mean: {df[col].mean()}")
    print(f"Median: {df[col].median()}")
    print(f"Outliers found: {len(outliers)}")

def check_categories(df):
    cols =df.columns
    cols = [col for col in cols if col in ["Ship Mode", "Segment", "Region", "Category", "Sub-Category"]]

    for col in cols:
        if pd.api.types.is_numeric_dtype(df[col]):
          continue
        print(f"Categories in {col}")
        print(df[col].value_counts())
        print()

def standardize_text(df):
    excl = ["Order Id", "Order Date", "Ship Date", "Customer ID", "Product ID"]

    cols = df.columns
    cols = [col for col in cols if col not in excl and not pd.api.types.is_numeric_dtype(df[col])]

    for col in cols:
        df[col] = df[col].str.strip().str.title()

def cleaning_data(df):
    standardize_text(df)

    df = df.drop_duplicates().reset_index(drop=True)

    # Handle missing values
    df = df.dropna(subset=["Sales"]).reset_index(drop=True)
    df["Postal Code"] = df["Postal Code"].fillna("Unknown")

    df["Order Date"] = pd.to_datetime(df["Order Date"], format="mixed", dayfirst=False)
    df["Ship Date"] = pd.to_datetime(df["Ship Date"], format="mixed", dayfirst=False)

    return df








