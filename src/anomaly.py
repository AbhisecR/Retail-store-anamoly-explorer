import numpy as np
import pandas as pd

def detect_anomalies(store_df, method="zscore", window=7, threshold=3):
    store_df = store_df.copy()

    if "Customers" in store_df.columns and store_df["Customers"].sum() > 0:
        store_df["Sales_per_Customer"] = store_df["Sales"] / store_df["Customers"]
    else:
        store_df["Sales_per_Customer"] = store_df["Sales"]

    rolling_mean = store_df["Sales"].rolling(window=window, min_periods=1).mean()
    rolling_std = store_df["Sales"].rolling(window=window, min_periods=1).std()
    rolling_median = store_df["Sales"].rolling(window=window, min_periods=1).median()
    rolling_mad = store_df["Sales"].rolling(window=window, min_periods=1).apply(
        lambda x: np.median(np.abs(x - np.median(x))), raw=True
    )

    if method == "zscore":
        store_df["score"] = (store_df["Sales"] - rolling_mean) / (rolling_std + 1e-9)
    elif method == "mad":
        store_df["score"] = 0.6745 * (store_df["Sales"] - rolling_median) / (rolling_mad + 1e-9)
    else:
        raise ValueError("Invalid method. Choose 'zscore' or 'mad'.")

    store_df["is_anomaly"] = store_df["score"].abs() > threshold

    return store_df

def tag_cause(row):
    if "Promo" in row and row["Promo"] == 1:
        return "Promotion"
    elif "StateHoliday" in row and row["StateHoliday"] != "0":
        return "Holiday effect"
    elif "SchoolHoliday" in row and row["SchoolHoliday"] == 1:
        return "School Holiday"
    else:
        return "Other"

def run_detection(df, method="zscore", window=7, threshold=3, multi_store_min=3):
    df = df.copy()
    df["Date"] = pd.to_datetime(df["Date"])

    all_results = []
    for store_id, group in df.groupby("Store"):
        result = detect_anomalies(group.sort_values("Date"), method, window, threshold)
        all_results.append(result)

    df_results = pd.concat(all_results)

    df_results["Cause"] = df_results.apply(tag_cause, axis=1)

    multi_store_days = (
        df_results[df_results["is_anomaly"]]
        .groupby("Date")["Store"]
        .nunique()
        .reset_index()
    )
    multi_store_days = multi_store_days[multi_store_days["Store"] >= multi_store_min]["Date"]
    df_results["Multi_store"] = df_results["Date"].isin(multi_store_days)

    return df_results[df_results["is_anomaly"]]
