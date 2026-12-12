import sqlite3
import pandas as pd
from mlxtend.frequent_patterns import fpgrowth, association_rules

DB_PATH = "data/retail.db"

def compute_market_basket(min_support=0.015, min_lift=1.5):
    with sqlite3.connect(DB_PATH) as conn:
        df = pd.read_sql_query(
            "SELECT InvoiceNo, Description FROM transactions",
            conn,
        )

    # Filter to top 100 most frequent products for speed and cleaner bundles
    top_products = df["Description"].value_counts().head(100).index
    df = df[df["Description"].isin(top_products)]

    # Create a one-hot encoded matrix (rows = InvoiceNo, columns = Products, values = True/False)
    basket = (
        df.groupby(["InvoiceNo", "Description"])["Description"]
        .count()
        .unstack()
        .fillna(0)
    )
    basket = basket > 0

    # Find frequent itemsets using FP-Growth
    frequent_itemsets = fpgrowth(basket, min_support=min_support, use_colnames=True)
    if frequent_itemsets.empty:
        return pd.DataFrame()

    # Generate association rules
    rules = association_rules(frequent_itemsets, metric="lift", min_threshold=min_lift)

    # Convert frozensets into readable strings
    rules["antecedents"] = rules["antecedents"].apply(lambda x: ", ".join(list(x)))
    rules["consequents"] = rules["consequents"].apply(lambda x: ", ".join(list(x)))

    # Keep the cleanest columns and sort by Lift
    result = rules[["antecedents", "consequents", "support", "confidence", "lift"]].copy()
    result[["support", "confidence", "lift"]] = result[["support", "confidence", "lift"]].round(3)
    return result.sort_values("lift", ascending=False).reset_index(drop=True)

if __name__ == "__main__":
    rules_df = compute_market_basket()
    print("--- TOP 10 PRODUCT BUNDLES (BY LIFT) ---")
    print(rules_df.head(10).to_string(index=False))