import os
import sqlite3
import pandas as pd

# 1. EXTRACT: Load the real dataset
def load_raw_data():
    csv_path = "data/raw/online_retail.csv"
    xlsx_path = "data/raw/online_retail.xlsx"

    if os.path.exists(csv_path):
        print(f"Loading CSV: {csv_path}...")
        return pd.read_csv(csv_path, encoding="ISO-8859-1")
    elif os.path.exists(xlsx_path):
        print(f"Loading Excel: {xlsx_path} (this takes ~30–60 seconds)...")
        return pd.read_excel(xlsx_path)
    else:
        raise FileNotFoundError(
            "Dataset not found. Place 'online_retail.csv' or 'online_retail.xlsx' inside 'data/raw/'."
        )

# 2. TRANSFORM: Clean real-world retail messiness
def clean_data(df):
    print(f"Raw rows: {len(df):,}")

    # Standardize column names (handles both Online Retail I and II)
    df.columns = df.columns.str.strip()
    df = df.rename(columns={
        "Invoice": "InvoiceNo",
        "Price": "UnitPrice",
        "Customer ID": "CustomerID",
    })

    df = df.dropna(subset=["CustomerID", "Description"]).copy()
    df["InvoiceNo"] = df["InvoiceNo"].astype(str)
    df = df[~df["InvoiceNo"].str.startswith("C")]
    df = df[(df["Quantity"] > 0) & (df["UnitPrice"] > 0)]

    df["Description"] = df["Description"].astype(str).str.strip()
    df["CustomerID"] = df["CustomerID"].astype(int)
    df["InvoiceDate"] = pd.to_datetime(df["InvoiceDate"])
    df["TotalPrice"] = df["Quantity"] * df["UnitPrice"]

    print(f"Cleaned rows: {len(df):,}")
    return df

# 3. LOAD: Save to SQLite database
def load_to_sqlite(df, db_path="data/retail.db"):
    conn = sqlite3.connect(db_path)
    df.to_sql("transactions", conn, if_exists="replace", index=False)
    conn.close()
    print(f"Successfully loaded {len(df):,} rows into {db_path} (table: 'transactions')")

if __name__ == "__main__":
    raw_df = load_raw_data()
    clean_df = clean_data(raw_df)
    load_to_sqlite(clean_df)