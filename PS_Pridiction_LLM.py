"""
PSX Price Direction Prediction Model
------------------------------------------
Yeh script SQL Server se historical PSX data leta hai, features banata hai
(moving averages, price change %), aur ek Machine Learning model train karta hai
jo predict karta hai: agla din price UP jayega ya DOWN.

Requirements:
    pip install pandas scikit-learn pyodbc

Run:
    python train_prediction_model.py
"""

import pandas as pd
import pyodbc
from datetime import datetime
from sklearn.ensemble import RandomForestClassifier
from sklearn.model_selection import train_test_split
from sklearn.metrics import accuracy_score, classification_report

# ============================================
# DATABASE CONNECTION SETTINGS
# ============================================
SERVER = "STUFYYY"
DATABASE = "INTERNSHIP"
USERNAME = "metabase_user"
PASSWORD = "123456"
DRIVER = "{ODBC Driver 17 for SQL Server}"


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


def load_data(symbol):
    """Ek company ka historical data SQL se load karo"""
    conn = get_connection()
    query = f"""
        SELECT price_date, open_price, high_price, low_price, close_price, volume
        FROM PSX_stock_prices
        WHERE symbol = '{symbol}'
        ORDER BY price_date ASC
    """
    df = pd.read_sql(query, conn)
    conn.close()
    return df


def create_features(df):
    """
    Raw price data se useful "features" (patterns) banate hain jo model
    ko pattern samajhne mein madad karenge.
    """
    df = df.copy()

    # Feature 1: Aaj ka price, kal ke price se kitna % change hua
    df["price_change_pct"] = df["close_price"].pct_change() * 100

    # Feature 2: 3-din aur 5-din ka moving average (trend dikhata hai)
    df["ma_3"] = df["close_price"].rolling(window=3).mean()
    df["ma_5"] = df["close_price"].rolling(window=5).mean()
    df["ma_10"] = df["close_price"].rolling(window=10).mean()

    # Feature 3: Volume mein change
    df["volume_change_pct"] = df["volume"].pct_change() * 100

    # Feature 4: High-Low spread (us din price kitna fluctuate hua)
    df["high_low_spread"] = df["high_price"] - df["low_price"]

    # Feature 5: RSI (Relative Strength Index) - batata hai stock
    # "overbought" (bohot zyada khareeda gaya) ya "oversold" hai
    delta = df["close_price"].diff()
    gain = delta.where(delta > 0, 0).rolling(window=14).mean()
    loss = -delta.where(delta < 0, 0).rolling(window=14).mean()
    rs = gain / loss
    df["rsi"] = 100 - (100 / (1 + rs))

    # Feature 6: MACD (Moving Average Convergence Divergence) - trend momentum
    ema_12 = df["close_price"].ewm(span=12, adjust=False).mean()
    ema_26 = df["close_price"].ewm(span=26, adjust=False).mean()
    df["macd"] = ema_12 - ema_26
    df["macd_signal"] = df["macd"].ewm(span=9, adjust=False).mean()

    # Feature 7: Price ka moving average se kitna door hai (% mein)
    df["price_vs_ma5"] = ((df["close_price"] - df["ma_5"]) / df["ma_5"]) * 100

    # TARGET: Kya agla din price upar gaya (1) ya neeche (0)?
    df["next_day_close"] = df["close_price"].shift(-1)
    df["target"] = (df["next_day_close"] > df["close_price"]).astype(int)

    # Khaali/incomplete rows hata do
    df = df.dropna()

    return df


def train_model(symbol):
    print(f"\n{'='*50}")
    print(f"Training model for {symbol}")
    print(f"{'='*50}")

    # Data load aur features banao
    df = load_data(symbol)
    df = create_features(df)

    if len(df) < 30:
        print(f"Not enough data for {symbol} (only {len(df)} rows). Skipping.")
        return None

    # Features (X) aur Target (y) alag karo
    all_feature_cols = ["price_change_pct", "ma_3", "ma_5", "ma_10", "volume_change_pct",
                         "high_low_spread", "rsi", "macd", "macd_signal", "price_vs_ma5"]
    X = df[all_feature_cols]
    y = df["target"]

    # Data ko training (80%) aur testing (20%) mein baanto
    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.2, random_state=42, shuffle=False
    )

    # ============================================
    # ROUND 1: Sab 10 features ke saath train karo
    # ============================================
    model_all = RandomForestClassifier(n_estimators=100, random_state=42)
    model_all.fit(X_train, y_train)
    y_pred_all = model_all.predict(X_test)
    accuracy_all = accuracy_score(y_test, y_pred_all)

    print(f"\n[ROUND 1] All 10 features -> Accuracy: {accuracy_all*100:.2f}%")

    # Feature importance dikhao (sorted, sabse important upar)
    importances = model_all.feature_importances_
    feature_importance_pairs = sorted(
        zip(all_feature_cols, importances), key=lambda x: x[1], reverse=True
    )
    print("\nFeature Importance (sabse zyada useful upar):")
    for feature, importance in feature_importance_pairs:
        print(f"  {feature}: {importance:.4f}")

    # ============================================
    # ROUND 2: Sirf top 5 features ke saath dobara train karo
    # ============================================
    top_5_features = [f for f, _ in feature_importance_pairs[:5]]
    print(f"\nTop 5 features selected: {top_5_features}")

    X_train_top = X_train[top_5_features]
    X_test_top = X_test[top_5_features]

    model_top = RandomForestClassifier(n_estimators=100, random_state=42)
    model_top.fit(X_train_top, y_train)
    y_pred_top = model_top.predict(X_test_top)
    accuracy_top = accuracy_score(y_test, y_pred_top)

    print(f"\n[ROUND 2] Top 5 features only -> Accuracy: {accuracy_top*100:.2f}%")

    # Behtar wala model use karo final prediction ke liye
    if accuracy_top >= accuracy_all:
        print(f"\n*** Top 5 features model is BETTER (or equal). Using this one. ***")
        final_model = model_top
        final_features = top_5_features
        final_accuracy = accuracy_top
    else:
        print(f"\n*** All 10 features model is BETTER. Using this one. ***")
        final_model = model_all
        final_features = all_feature_cols
        final_accuracy = accuracy_all

    print(f"\nDetailed Report (Final Model):")
    final_pred = final_model.predict(X_test[final_features])
    print(classification_report(y_test, final_pred, target_names=["DOWN", "UP"]))

    # Latest data se AGLA DIN predict karo
    latest_features = X[final_features].iloc[[-1]]
    prediction = final_model.predict(latest_features)[0]
    prediction_proba = final_model.predict_proba(latest_features)[0]

    direction = "UP" if prediction == 1 else "DOWN"
    confidence = max(prediction_proba) * 100

    print(f"\n>>> Prediction for next trading day: {direction} "
          f"(confidence: {confidence:.1f}%)")

    return {
        "symbol": symbol,
        "accuracy": final_accuracy,
        "prediction": direction,
        "confidence": confidence,
        "features_used": len(final_features)
    }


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


def save_predictions_to_sql(results):
    """Sab predictions ko SQL Server ke PSX_predictions table mein save karta hai"""
    conn = get_connection()
    cursor = conn.cursor()

    # Purane predictions clear karo (taake hamesha sirf latest prediction ho)
    cursor.execute("DELETE FROM PSX_predictions")

    insert_query = """
        INSERT INTO PSX_predictions
        (symbol, prediction, confidence, model_accuracy, predicted_at)
        VALUES (?, ?, ?, ?, ?)
    """

    for r in results:
        cursor.execute(insert_query, (
            r["symbol"],
            r["prediction"],
            r["confidence"],
            r["accuracy"] * 100,
            datetime.now()
        ))

    conn.commit()
    cursor.close()
    conn.close()
    print(f"\n{len(results)} predictions saved to SQL Server (PSX_predictions table).")


if __name__ == "__main__":
    COMPANIES = ["OGDC", "UBL", "PPL", "MCB", "LUCK", "BAHL", "MEBL", "PSO", "NBP", "HMB"]

    results = []
    for symbol in COMPANIES:
        result = train_model(symbol)
        if result:
            results.append(result)

    print(f"\n\n{'='*50}")
    print("SUMMARY - All Predictions")
    print(f"{'='*50}")
    for r in results:
        print(f"{r['symbol']}: {r['prediction']} "
              f"(accuracy: {r['accuracy']*100:.1f}%, confidence: {r['confidence']:.1f}%, "
              f"features used: {r['features_used']})")

    # Predictions ko SQL mein save karo (Power BI ke liye)
    save_predictions_to_sql(results)