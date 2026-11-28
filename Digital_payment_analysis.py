import sqlite3
import pandas as pd
import os

BASE_DIR  = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'transactions.csv')
# ── Load CSV into in-memory SQLite ────────────────────────────────────────────
df = pd.read_csv(DATA_PATH)
conn = sqlite3.connect(':memory:')
df.to_sql('transactions', conn, index=False, if_exists='replace')
cur = conn.cursor()

def run_query(title, sql, explanation):
    """Execute a SQL query, print title, explanation, and results."""
    print(f"\n{'─'*70}")
    print(f"◆  {title}")
    print(f"{'─'*70}")
    print(f"   Explanation: {explanation}")
    print(f"\n   SQL:\n   {sql.strip()}")
    result = pd.read_sql_query(sql, conn)
    print(f"\n   Result:")
    print(result.to_string(index=False))
    return result

print("\n" + "="*70)
print("SQL ANALYSIS — Digital Payment Transaction Dataset")
print("="*70)

# ── Q1: All transactions ──────────────────────────────────────────────────────
run_query(
    "Q1 — View All Transactions",
    "SELECT * FROM transactions;",
    "Retrieve every record in the dataset to see the complete picture."
)

# ── Q2: Unique Transaction IDs ────────────────────────────────────────────────
run_query(
    "Q2 — Unique Transaction IDs",
    "SELECT DISTINCT Transaction_ID FROM transactions ORDER BY Transaction_ID;",
    "List all unique Transaction IDs to confirm no duplicates exist."
)

# ── Q3: Count total and unique transactions ───────────────────────────────────
run_query(
    "Q3 — Total Records vs Unique Transaction IDs",
    """SELECT
         COUNT(*)                      AS Total_Records,
         COUNT(DISTINCT Transaction_ID) AS Unique_IDs
       FROM transactions;""",
    "If Total_Records equals Unique_IDs, there are no duplicate transactions."
)

# ── Q4: Duplicate Transaction IDs ────────────────────────────────────────────
run_query(
    "Q4 — Detect Duplicate Transaction IDs",
    """SELECT Transaction_ID, COUNT(*) AS Occurrences
       FROM transactions
       GROUP BY Transaction_ID
       HAVING COUNT(*) > 1;""",
    "Flag any Transaction_ID that appears more than once."
)

# ── Q5: Transactions by Payment Mode ─────────────────────────────────────────
run_query(
    "Q5 — Transaction Count and Total Amount by Payment Mode",
    """SELECT
         Payment_Mode,
         COUNT(*)                        AS Num_Transactions,
         SUM(Transaction_Amount)         AS Total_Amount,
         ROUND(AVG(Transaction_Amount),2) AS Avg_Amount,
         MIN(Transaction_Amount)         AS Min_Amount,
         MAX(Transaction_Amount)         AS Max_Amount
       FROM transactions
       GROUP BY Payment_Mode
       ORDER BY Num_Transactions DESC;""",
    "Understand which payment platform is used most and handles the most money."
)

# ── Q6: Successful transactions ───────────────────────────────────────────────
run_query(
    "Q6 — All Successful Transactions",
    """SELECT Transaction_ID, Payment_Mode, Transaction_Amount, Transaction_Date
       FROM transactions
       WHERE Transaction_Status = 'Success'
       ORDER BY Transaction_Amount DESC;""",
    "Retrieve only transactions that completed successfully."
)

# ── Q7: Failed transactions ───────────────────────────────────────────────────
run_query(
    "Q7 — All Failed Transactions",
    """SELECT Transaction_ID, Payment_Mode, Transaction_Amount, Transaction_Date
       FROM transactions
       WHERE Transaction_Status = 'Failed';""",
    "Identify transactions that did not complete — useful for issue investigation."
)

# ── Q8: Pending transactions ──────────────────────────────────────────────────
run_query(
    "Q8 — All Pending Transactions",
    """SELECT Transaction_ID, Payment_Mode, Transaction_Amount, Transaction_Date
       FROM transactions
       WHERE Transaction_Status = 'Pending';""",
    "Find transactions still awaiting final settlement."
)

# ── Q9: Status summary with percentage ───────────────────────────────────────
run_query(
    "Q9 — Transaction Status Distribution (%)",
    """SELECT
         Transaction_Status,
         COUNT(*) AS Count,
         ROUND(COUNT(*) * 100.0 / (SELECT COUNT(*) FROM transactions), 1) AS Percentage
       FROM transactions
       GROUP BY Transaction_Status
       ORDER BY Count DESC;""",
    "Show the proportion of Success / Failed / Pending transactions."
)

# ── Q10: Highest-value transactions ──────────────────────────────────────────
run_query(
    "Q10 — Top 3 Highest-Value Transactions",
    """SELECT Transaction_ID, Payment_Mode, Transaction_Amount, Transaction_Status
       FROM transactions
       ORDER BY Transaction_Amount DESC
       LIMIT 3;""",
    "Find the transactions that moved the largest amounts of money."
)

# ── Q11: Lowest-value transactions ───────────────────────────────────────────
run_query(
    "Q11 — Top 3 Lowest-Value Transactions",
    """SELECT Transaction_ID, Payment_Mode, Transaction_Amount, Transaction_Status
       FROM transactions
       ORDER BY Transaction_Amount ASC
       LIMIT 3;""",
    "Find the smallest transactions — useful for detecting micro-payments."
)

# ── Q12: Total transaction volume ─────────────────────────────────────────────
run_query(
    "Q12 — Overall Transaction Summary",
    """SELECT
         COUNT(*)                        AS Total_Transactions,
         SUM(Transaction_Amount)         AS Total_Volume_INR,
         ROUND(AVG(Transaction_Amount),2) AS Average_Amount,
         MIN(Transaction_Amount)         AS Minimum_Amount,
         MAX(Transaction_Amount)         AS Maximum_Amount
       FROM transactions;""",
    "Single-row aggregate giving a full financial picture of the dataset."
)

# ── Q13: Daily transaction trend ─────────────────────────────────────────────
run_query(
    "Q13 — Daily Transaction Trend",
    """SELECT
         Transaction_Date,
         COUNT(*)               AS Transactions_Per_Day,
         SUM(Transaction_Amount) AS Daily_Volume
       FROM transactions
       GROUP BY Transaction_Date
       ORDER BY Transaction_Date;""",
    "Show how many transactions occurred each day and total amount moved."
)

# ── Q14: Amount above average ─────────────────────────────────────────────────
run_query(
    "Q14 — Transactions Above Average Amount (Potential High-Value Flags)",
    """SELECT Transaction_ID, Payment_Mode, Transaction_Amount, Transaction_Status
       FROM transactions
       WHERE Transaction_Amount > (SELECT AVG(Transaction_Amount) FROM transactions)
       ORDER BY Transaction_Amount DESC;""",
    "Flag transactions whose value exceeds the dataset average — a simple anomaly heuristic."
)

# ── Q15: Amount by Status ─────────────────────────────────────────────────────
run_query(
    "Q15 — Total Amount by Transaction Status",
    """SELECT
         Transaction_Status,
         SUM(Transaction_Amount)         AS Total_Amount,
         ROUND(AVG(Transaction_Amount),2) AS Avg_Amount
       FROM transactions
       GROUP BY Transaction_Status
       ORDER BY Total_Amount DESC;""",
    "Determine how much money is tied up in failed or pending states."
)

# ── Q16: Payment mode success rate ───────────────────────────────────────────
run_query(
    "Q16 — Success Rate by Payment Mode",
    """SELECT
         Payment_Mode,
         COUNT(*) AS Total,
         SUM(CASE WHEN Transaction_Status='Success' THEN 1 ELSE 0 END) AS Successful,
         ROUND(
           SUM(CASE WHEN Transaction_Status='Success' THEN 1 ELSE 0 END) * 100.0 / COUNT(*),
           1
         ) AS Success_Rate_Pct
       FROM transactions
       GROUP BY Payment_Mode
       ORDER BY Success_Rate_Pct DESC;""",
    "Assess reliability of each payment platform."
)

conn.close()
print("\n" + "="*70)
print("SQL ANALYSIS COMPLETE")
print("="*70)
