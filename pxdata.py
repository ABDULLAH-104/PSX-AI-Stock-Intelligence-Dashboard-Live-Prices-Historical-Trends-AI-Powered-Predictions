"""
PSX Data Pipeline - Historical + Live (Final Version)
-----------------------------------------------------------
Step 1: Top 10 companies ka HISTORICAL data (2025) fetch karke SQL mein load karta hai (ek baar).
Step 2: Uske baad automatically LIVE mode mein chala jata hai - har 5 minute mein
        current prices fetch karke SQL mein daalta rehta hai (jab tak band na karo).

Requirements:
    pip install psxdata pyodbc

Run:
    python psx_pipeline.py
"""

import psxdata
import pyodbc
import time
from datetime import datetime

# ============================================
# DATABASE CONNECTION SETTINGS - APNE HISAAB SE BADLO
# ============================================
SERVER = "STUFYYY"        # ipconfig se apna current IP daalo
DATABASE = "internship"
USERNAME = "metabase_user"
PASSWORD = "123456"
DRIVER = "{ODBC Driver 17 for SQL Server}"

# Top 10 PSX Companies (ENGRO aur FFBL ko replace kiya kyunke unka historical
# data PSX website se corrupt/incomplete aata hai - library flag kar deti hai)
COMPANIES = ["OGDC", "UBL", "PPL", "MCB", "LUCK", "BAHL", "MEBL", "PSO", "NBP", "HMB"]

START_DATE = "2024-01-01"
END_DATE = "2025-12-31"

LIVE_CHECK_INTERVAL = 300  # har 5 minute (300 second) mein naya live check


def get_connection():
    conn_str = (
        f"DRIVER={DRIVER};"
        f"SERVER={SERVER};"
        f"DATABASE={DATABASE};"
        f"UID={USERNAME};"
        f"PWD={PASSWORD};"
        f"TrustServerCertificate=yes;"
    )
    return pyodbc.connect(conn_str)


# ============================================
# STEP 1: HISTORICAL DATA LOAD (Runs Once)
# ============================================
def load_historical_data():
    print("=" * 50)
    print("STEP 1: Loading historical data (2025)...")
    print("=" * 50)

    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("SELECT COUNT(*) FROM PSX_stock_prices")
    existing_count = cursor.fetchone()[0]

    if existing_count > 0:
        print(f"Historical data already exists ({existing_count} rows). Skipping historical load.\n")
        cursor.close()
        conn.close()
        return

    insert_query = """
        INSERT INTO PSX_stock_prices
        (symbol, price_date, open_price, high_price, low_price, close_price, volume)
        VALUES (?, ?, ?, ?, ?, ?, ?)
    """

    total_inserted = 0

    for symbol in COMPANIES:
        symbol_total = 0
        symbol_skipped = 0
        try:
            print(f"Fetching historical data for {symbol}...")
            df = psxdata.stocks(symbol, start=START_DATE, end=END_DATE)

            for _, row in df.iterrows():
                try:
                    cursor.execute(insert_query, (
                        symbol, row["date"], row["open"], row["high"],
                        row["low"], row["close"], row["volume"]
                    ))
                    symbol_total += 1
                except Exception:
                    symbol_skipped += 1

            conn.commit()
            print(f"  -> {symbol_total} rows inserted for {symbol} ({symbol_skipped} skipped).")
            total_inserted += symbol_total
            time.sleep(1)

        except Exception as e:
            print(f"  -> Error with {symbol}: {e}")

    cursor.close()
    conn.close()
    print(f"\nHistorical load complete! Total rows: {total_inserted}\n")


# ============================================
# STEP 2: LIVE DATA FETCHING (Runs Continuously)
# ============================================
def fetch_live_prices():
    conn = get_connection()
    cursor = conn.cursor()

    for symbol in COMPANIES:
        try:
            quote_df = psxdata.quote(symbol)

            if quote_df.empty:
                print(f"  -> No live data returned for {symbol} (skipping).")
                continue

            row = quote_df.iloc[0]
            price = row.get("price", None)
            change_pct = row.get("change_pct", None)

            query = """
                INSERT INTO PSX_live_prices
                (symbol, current_price, change_percent, fetched_at)
                VALUES (?, ?, ?, ?)
            """
            cursor.execute(query, (
                symbol,
                float(price) if price is not None else None,
                float(change_pct) if change_pct is not None else None,
                datetime.now()
            ))
            print(f"[{datetime.now().strftime('%H:%M:%S')}] {symbol}: Rs. {price} ({change_pct}%)")

        except Exception as e:
            print(f"  -> Error fetching live price for {symbol}: {e}")

    conn.commit()
    cursor.close()
    conn.close()


def run_live_loop():
    print("=" * 50)
    print("STEP 2: Starting live price monitoring...")
    print("(Press Ctrl+C to stop)")
    print("=" * 50)

    try:
        while True:
            fetch_live_prices()
            print(f"\nWaiting {LIVE_CHECK_INTERVAL} seconds before next fetch...\n")
            time.sleep(LIVE_CHECK_INTERVAL)
    except KeyboardInterrupt:
        print("\nStopped by user.")


# ============================================
# MAIN
# ============================================
if __name__ == "__main__":
    load_historical_data()
    run_live_loop()