# PSX-AI-Stock-Intelligence-Dashboard-Live-Prices-Historical-Trends-AI-Powered-Predictions

# 📈 PSX AI Stock Intelligence Dashboard

A full-stack financial analytics platform for the Pakistan Stock Exchange (PSX) — combining a live/historical data pipeline, a machine learning prediction model, and an interactive Power BI dashboard. Built to simulate a real-world, client-ready stock intelligence tool.

---

## 📌 Project Overview

This project tracks Pakistan's top 10 listed companies and answers key questions for traders and analysts:

- What are the current live prices and daily % change for each stock?
- How has each stock performed over the last 2 years?
- Will a stock's price likely go UP or DOWN the next trading day?
- What is the overall market sentiment right now?

The system runs as a continuous pipeline — live prices refresh automatically, and predictions are regenerated on demand — feeding a single, auto-refreshing Power BI dashboard.

---

## 🛠️ Tech Stack & Why Each Tool Was Used

| Tool | Purpose |
|---|---|
| **psxdata (Python library)** | Free, open-source library used to fetch both historical and live PSX stock data directly from the exchange's public data. |
| **Microsoft SQL Server** | Central database storing historical prices, live prices, and model predictions in normalized tables. |
| **Python (pandas, pyodbc)** | Powers the data pipeline — fetching, cleaning, and loading data into SQL Server. |
| **scikit-learn** | Used to train a Random Forest Classifier that predicts next-day price direction from engineered technical indicators. |
| **Power BI** | Connects live to SQL Server (DirectQuery) to deliver an interactive, professional dashboard with tables, trend charts, gauges, and AI prediction cards. |

---

## 📊 Companies Tracked

OGDC · UBL · PPL · MCB · LUCK · BAHL · MEBL · PSO · NBP · HMB

*(Selected from PSX's most liquid, large-cap companies across energy, banking, and cement sectors.)*

---

## ⚙️ How It Works (Pipeline)

```
[psxdata]        →  fetches historical (2024-2025) + live prices every few minutes
        ↓
[SQL Server]      →  stores prices in PSX_stock_prices (historical) and
                      PSX_live_prices (live) tables
        ↓
[Feature Engineering] → price change %, moving averages, RSI, MACD, volume trends
        ↓
[Random Forest Model] →  trained per company, predicts next-day direction (UP/DOWN)
        ↓
[SQL Server]      →  predictions saved to PSX_predictions table
        ↓
[Power BI]        →  DirectQuery dashboard visualizing all of the above, live
```

---

## 🤖 Machine Learning Model

- **Type:** Random Forest Classifier (scikit-learn)
- **Features:** 10 engineered indicators — price change %, 3/5/10-day moving averages, volume change %, high-low spread, RSI, MACD, MACD signal, and price-vs-moving-average deviation
- **Target:** Binary classification — next trading day's price direction (UP / DOWN)
- **Result:** ~50-55% average accuracy across all 10 companies

**Honest note:** This accuracy range is consistent with academic research on short-term price prediction using technical indicators alone (without news or fundamental data). Multiple experiments — extending the training data to 2 years and testing reduced feature sets — did not meaningfully move accuracy beyond this range, reinforcing that price history alone has limited predictive power for next-day direction. Full methodology and results are documented separately.

---

## 📊 Dashboard Features

- **Live Market Prices** — real-time price table, color-coded by company
- **AI Price Direction Forecast** — next-day UP/DOWN predictions with confidence scores, color-coded
- **2-Year Price Performance Trend** — historical line chart across all 10 companies
- **Market Sentiment Meter** — gauge chart showing overall bullish/bearish sentiment
- **Today's Gainers & Losers** — daily % change comparison bar chart
- **Prediction Outlook** — UP vs DOWN breakdown (donut chart)
- **Price Leadership Over Time** — ribbon chart showing how price rankings shift across companies
- **KPI Cards** — stocks tracked, top gainer, highest-confidence signal, bullish sentiment %

---

## 🚀 Key Skills Demonstrated

- End-to-end data pipeline design (extraction → storage → transformation)
- Live and historical financial data integration
- Feature engineering for time-series/financial data (RSI, MACD, moving averages)
- Machine learning model training, evaluation, and honest performance reporting
- Power BI dashboard design (DirectQuery, DAX measures, conditional formatting, gauges)
- Working with real-world, imperfect data (handling source data inconsistencies)

---

## ⚠️ Disclaimer

This project is for educational and portfolio purposes. Predictions are generated from historical technical patterns only and do not constitute financial advice. Past performance and model accuracy do not guarantee future results — always consult a licensed financial advisor before making investment decisions.

---

## 📷 Preview

*(Add dashboard screenshots here)*

---

## 🔧 Setup / How to Run

1. Create the required SQL Server tables: `PSX_stock_prices`, `PSX_live_prices`, `PSX_predictions`.
2. Update connection details in `psx_pipeline_final.py` and run it to load historical data and start live price collection:
   ```
   pip install psxdata pyodbc
   python psx_pipeline_final.py
   ```
3. Run the prediction model to train and save AI forecasts:
   ```
   pip install pandas scikit-learn
   python train_prediction_model.py
   ```
4. Open the `.pbix` file in Power BI Desktop and connect to your SQL Server instance via DirectQuery.
5. Set the dashboard's refresh interval to keep prices and predictions up to date.
