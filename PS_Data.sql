USE internship;


DROP TABLE IF EXISTS PSX_live_prices;

CREATE TABLE PSX_live_prices (
    id INT IDENTITY(1,1) PRIMARY KEY,
    symbol VARCHAR(20) NOT NULL,
    current_price DECIMAL(10,2),
    change_percent DECIMAL(6,2),
    fetched_at DATETIME NOT NULL
);

SELECT symbol, COUNT(*) AS Total_rows
FROM PSX_stock_prices
GROUP BY symbol
ORDER BY symbol;

CREATE TABLE PSX_predictions (
    id INT IDENTITY(1,1) PRIMARY KEY,
    symbol VARCHAR(20) NOT NULL,
    prediction VARCHAR(10) NOT NULL,
    confidence DECIMAL(5,2) NOT NULL,
    model_accuracy DECIMAL(5,2) NOT NULL,
    predicted_at DATETIME DEFAULT GETDATE()
);

SELECT symbol, prediction, confidence, model_accuracy, predicted_at
FROM PSX_predictions
ORDER BY symbol;

SELECT COUNT(*) AS Total_Predictions FROM PSX_predictions;

SELECT DISTINCT symbol FROM PSX_live_prices;

SELECT COUNT(*) FROM PSX_stock_prices;
SELECT symbol, COUNT(*) FROM PSX_stock_prices GROUP BY symbol;


TRUNCATE TABLE PSX_stock_prices;

TRUNCATE TABLE PSX_stock_prices;

SELECT symbol, price_date, COUNT(*) 
FROM PSX_stock_prices
GROUP BY symbol, price_date
HAVING COUNT(*) > 1;