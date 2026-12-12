import sqlite3
import pandas as pd

DB_PATH = "data/retail.db"

def get_connection():
    return sqlite3.connect(DB_PATH)

def get_filter_options():
    with get_connection() as conn:
        dates = pd.read_sql_query(
            "SELECT MIN(DATE(InvoiceDate)) AS min_date, MAX(DATE(InvoiceDate)) AS max_date FROM transactions",
            conn,
        )
        countries = pd.read_sql_query(
            "SELECT DISTINCT Country FROM transactions WHERE Country IS NOT NULL ORDER BY Country",
            conn,
        )["Country"].tolist()
    return dates.iloc[0]["min_date"], dates.iloc[0]["max_date"], countries

def _build_where_clause(start_date, end_date, countries):
    clauses = ["DATE(InvoiceDate) BETWEEN ? AND ?"]
    params = [str(start_date), str(end_date)]
    if countries:
        placeholders = ",".join(["?"] * len(countries))
        clauses.append(f"Country IN ({placeholders})")
        params.extend(countries)
    return " WHERE " + " AND ".join(clauses), params

def get_kpis(start_date, end_date, countries=None):
    where, params = _build_where_clause(start_date, end_date, countries)
    query = f"""
    SELECT
        COALESCE(ROUND(SUM(TotalPrice), 2), 0) AS total_revenue,
        COUNT(DISTINCT InvoiceNo) AS total_orders,
        COUNT(DISTINCT CustomerID) AS unique_customers,
        COALESCE(ROUND(SUM(TotalPrice) / NULLIF(COUNT(DISTINCT InvoiceNo), 0), 2), 0) AS avg_order_value
    FROM transactions
    {where};
    """
    with get_connection() as conn:
        return pd.read_sql_query(query, conn, params=params)

def get_monthly_revenue(start_date, end_date, countries=None):
    where, params = _build_where_clause(start_date, end_date, countries)
    query = f"""
    SELECT
        strftime('%Y-%m', InvoiceDate) AS month,
        ROUND(SUM(TotalPrice), 2) AS revenue,
        COUNT(DISTINCT InvoiceNo) AS orders
    FROM transactions
    {where}
    GROUP BY month
    ORDER BY month;
    """
    with get_connection() as conn:
        return pd.read_sql_query(query, conn, params=params)

def get_top_products(start_date, end_date, countries=None, limit=10):
    where, params = _build_where_clause(start_date, end_date, countries)
    query = f"""
    SELECT
        Description AS product,
        ROUND(SUM(TotalPrice), 2) AS revenue,
        SUM(Quantity) AS units_sold
    FROM transactions
    {where}
    GROUP BY Description
    ORDER BY revenue DESC
    LIMIT ?;
    """
    with get_connection() as conn:
        return pd.read_sql_query(query, conn, params=params + [limit])

def get_peak_hours(start_date, end_date, countries=None):
    where, params = _build_where_clause(start_date, end_date, countries)
    query = f"""
    SELECT
        CAST(strftime('%w', InvoiceDate) AS INTEGER) AS day_num,
        CAST(strftime('%H', InvoiceDate) AS INTEGER) AS hour_of_day,
        COUNT(DISTINCT InvoiceNo) AS order_count
    FROM transactions
    {where}
    GROUP BY day_num, hour_of_day
    ORDER BY day_num, hour_of_day;
    """
    with get_connection() as conn:
        df = pd.read_sql_query(query, conn, params=params)

    day_map = {0: "Sun", 1: "Mon", 2: "Tue", 3: "Wed", 4: "Thu", 5: "Fri", 6: "Sat"}
    df["day_name"] = df["day_num"].map(day_map)
    return df