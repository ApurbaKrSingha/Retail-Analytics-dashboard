# Retail Performance & Customer Intelligence Dashboard

An end-to-end retail analytics pipeline and interactive BI dashboard built with **Python, SQLite, SQL, and Streamlit**. Designed to transform 541,000+ raw e-commerce transactions from the UCI Online Retail dataset into executive KPIs, RFM customer cohorts, and high-lift product bundle recommendations.

<!--
Uncomment these lines once you add screenshots to an `assets/` folder:
![Executive Overview](assets/executive_overview.png)
![Customer Segmentation](assets/rfm_segmentation.png)
-->

---

## Business Problem
Raw point-of-sale data is noisy—filled with cancelled invoices, returns, negative prices, and guest checkouts—making it difficult for retail teams to answer three core questions:
1. **Operations:** When are peak shopping hours, and which SKUs drive the majority of revenue?
2. **Retention:** Which customers are VIPs (*Champions*) and which high-value buyers are about to churn (*At Risk*)?
3. **Cross-Selling:** Which products are genuinely bought together rather than by random chance?

## Key Features & Technical Highlights
* **Automated ETL Pipeline (`src/etl.py`):** Ingests raw `.xlsx` / `.csv` retail data, standardizes schema variations, removes ~144,000 invalid records (cancellations, non-positive quantities/prices, missing Customer IDs), engineers line-item revenue (`TotalPrice`), and loads clean records into a local **SQLite** database.
* **Parameterized SQL Analytics (`src/queries.py`):** Offloads aggregations to SQLite to compute Gross Revenue, Completed Orders, Active Customers, Average Order Value (AOV), Monthly Revenue Trends, Top 10 SKUs, and a Day-of-Week × Hour Order Heatmap with dynamic date and country filtering.
* **RFM Customer Segmentation (`src/rfm.py`):** Calculates Recency, Frequency, and Monetary metrics per customer, assigns 1–5 quintile scores, and maps buyers into 6 actionable cohorts (*Champions, Loyal Customers, New / Promising, Need Attention, At Risk, Hibernating*) with one-click CSV export for marketing campaigns.
* **Market Basket Analysis (`src/basket.py`):** Implements the **FP-Growth** algorithm (`mlxtend`) over the top 100 SKUs to surface association rules ranked by **Lift** and **Confidence**, with interactive threshold sliders.

---

## Project Architecture
```text
retail-analytics-dashboard/
├── .streamlit/
│   └── config.toml          # Custom dark-mode theme configuration
├── data/
│   ├── raw/                 # Raw UCI Online Retail dataset (gitignored)
│   └── retail.db            # Cleaned SQLite database (gitignored)
├── src/
│   ├── etl.py               # Extract, Transform, Load pipeline
│   ├── queries.py           # Parameterized SQL queries for KPIs & charts
│   ├── rfm.py               # RFM scoring & customer cohort classification
│   └── basket.py            # FP-Growth Market Basket Analysis engine
├── app.py                   # Interactive Streamlit & Plotly dashboard
├── requirements.txt
└── README.md