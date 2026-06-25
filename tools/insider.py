import pandas as pd
import sqlite3
from pathlib import Path

DB_PATH = Path(__file__).parent.parent / "data" / "insider.db"
CSV_PATH = Path(__file__).parent.parent / "data" / "insider_transactions_english.csv"

def load_data():
    """Load CSV into SQLite database"""
    conn = sqlite3.connect(DB_PATH)
    df = pd.read_csv(CSV_PATH)
    df.columns = [c.strip().lower().replace(" ", "_") for c in df.columns]
    df.to_sql("transactions", conn, if_exists="replace", index=False)
    conn.close()
    print(f"Loaded {len(df)} transactions into database")
    
def get_top_buyers(
    transaction_type: str = "Förvärv",
    position: str = "Verkställande direktör",
    limit: int = 10
) -> list[dict]:
    conn = sqlite3.connect(DB_PATH)
    
    query = """
        SELECT person, company, position, 
            SUM(total_amount) as total_bought,
            COUNT(*) as num_transactions
        FROM transactions
        WHERE "transaction" LIKE ?
        AND position LIKE ?
        AND date >= date((SELECT MAX(date) FROM transactions), '-30 days')
        GROUP BY person, company
        ORDER BY total_bought DESC
        LIMIT ?
    """
    
    cursor = conn.execute(query, [f"%{transaction_type}%", f"%{position}%", limit])
    columns = [d[0] for d in cursor.description]
    results = [dict(zip(columns, row)) for row in cursor.fetchall()]
    conn.close()
    
    return results


def search_insider_transactions(
    company: str = None,
    person: str = None,
    transaction_type: str = None,
    limit: int = 10
) -> list[dict]:
    """
    Search insider transactions.
    
    Args:
        company: Company name to filter on
        person: Person name to filter on  
        transaction_type: 'Förvärv' (buy) or 'Avyttring' (sell)
        limit: Max number of results
    """
    conn = sqlite3.connect(DB_PATH)
    
    query = "SELECT * FROM transactions WHERE 1=1"
    params = []
    
    if company:
        query += " AND company LIKE ?"
        params.append(f"%{company}%")
    if person:
        query += " AND person LIKE ?"
        params.append(f"%{person}%")
    if transaction_type:
        query += " AND transaction LIKE ?"
        params.append(f"%{transaction_type}%")
    
    query += f" ORDER BY date DESC LIMIT {limit}"
    
    cursor = conn.execute(query, params)
    columns = [d[0] for d in cursor.description]
    results = [dict(zip(columns, row)) for row in cursor.fetchall()]
    conn.close()
    
    return results

if __name__ == "__main__":
    load_data()
    results = search_insider_transactions(company="Skanska", limit=5)
    for r in results:
        print(r)