import sqlite3
import pandas as pd

DB_PATH = "data/retail.db"

def compute_rfm():
    with sqlite3.connect(DB_PATH) as conn:
        df = pd.read_sql_query(
            "SELECT CustomerID, InvoiceNo, InvoiceDate, TotalPrice FROM transactions",
            conn,
            parse_dates=["InvoiceDate"],
        )

    # Set snapshot date to 1 day after the latest transaction in the dataset
    snapshot_date = df["InvoiceDate"].max() + pd.Timedelta(days=1)

    # Aggregate R, F, M per customer
    rfm = df.groupby("CustomerID").agg(
        Recency=("InvoiceDate", lambda x: (snapshot_date - x.max()).days),
        Frequency=("InvoiceNo", "nunique"),
        Monetary=("TotalPrice", "sum"),
    ).reset_index()

    # Score 1-5 using quantiles (Recency is reversed: fewer days = higher score)
    rfm["R_Score"] = pd.qcut(rfm["Recency"], 5, labels=[5, 4, 3, 2, 1]).astype(int)
    rfm["F_Score"] = pd.qcut(rfm["Frequency"].rank(method="first"), 5, labels=[1, 2, 3, 4, 5]).astype(int)
    rfm["M_Score"] = pd.qcut(rfm["Monetary"], 5, labels=[1, 2, 3, 4, 5]).astype(int)

    # Map scores to readable business segments
    def assign_segment(row):
        r, f = row["R_Score"], row["F_Score"]
        if r >= 4 and f >= 4:
            return "Champions"
        elif r >= 3 and f >= 3:
            return "Loyal Customers"
        elif r >= 4 and f <= 2:
            return "New / Promising"
        elif r <= 2 and f >= 3:
            return "At Risk"
        elif r <= 2 and f <= 2:
            return "Hibernating"
        else:
            return "Need Attention"

    rfm["Segment"] = rfm.apply(assign_segment, axis=1)
    rfm["Monetary"] = rfm["Monetary"].round(2)
    return rfm

if __name__ == "__main__":
    rfm_df = compute_rfm()
    print("--- CUSTOMER SEGMENT BREAKDOWN ---")
    summary = rfm_df.groupby("Segment").agg(
        Customers=("CustomerID", "count"),
        Avg_Spend=("Monetary", "mean"),
        Avg_Recency_Days=("Recency", "mean"),
    ).round(2).sort_values("Customers", ascending=False)
    print(summary.to_string())