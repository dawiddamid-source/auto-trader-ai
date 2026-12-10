
import ccxt
import yfinance as yf
import pandas as pd
from datetime import datetime

# AUTO TRADER AI - VERSION 0.1
# PAPER MODE - NO REAL MONEY

print("=" * 55)
print("          AUTO TRADER AI")
print("          PAPER TRADING MODE")
print("=" * 55)

# Kryptowaluty na Kraken
crypto_exchange = ccxt.kraken({
    "enableRateLimit": True
})

crypto_assets = [
    "BTC/GBP",
    "ETH/GBP",
    "SOL/GBP"
]

# Akcje na Yahoo Finance
stock_assets = [
    "AAPL",
    "MSFT",
    "NVDA"
]


def calculate_indicators(data):
    data = data.copy()

    data["EMA20"] = data["Close"].ewm(
        span=20, adjust=False
    ).mean()

    data["EMA50"] = data["Close"].ewm(
        span=50, adjust=False
    ).mean()

    delta = data["Close"].diff()
    gain = delta.clip(lower=0)
    loss = -delta.clip(upper=0)

    avg_gain = gain.ewm(
        alpha=1/14, adjust=False
    ).mean()

    avg_loss = loss.ewm(
        alpha=1/14, adjust=False
    ).mean()

    rs = avg_gain / avg_loss.replace(0, float("nan"))
    data["RSI"] = 100 - (100 / (1 + rs))

    return data


def show_analysis(name, data, currency):
    data = calculate_indicators(data)
    latest = data.iloc[-1]

    price = latest["Close"]
    ema20 = latest["EMA20"]
    ema50 = latest["EMA50"]
    rsi = latest["RSI"]

    if pd.isna(rsi):
        signal = "WAIT - insufficient data"
    elif ema20 > ema50 and 45 <= rsi <= 70:
        signal = "BUY SIGNAL"
    elif ema20 < ema50 or rsi > 75:
        signal = "SELL SIGNAL"
    else:
        signal = "WAIT"

    print(f"\n{name}")
    print("-" * 40)
    print(f"Price: {price:.4f} {currency}")
    print(f"EMA 20: {ema20:.4f}")
    print(f"EMA 50: {ema50:.4f}")
    print(f"RSI: {rsi:.2f}")
    print(f"Signal: {signal}")


def get_crypto_data(symbol):
    candles = crypto_exchange.fetch_ohlcv(
        symbol,
        timeframe="1d",
        limit=100
    )

    data = pd.DataFrame(
        candles,
        columns=[
            "Timestamp", "Open", "High",
            "Low", "Close", "Volume"
        ]
    )

    data["Timestamp"] = pd.to_datetime(
        data["Timestamp"], unit="ms"
    )

    data.set_index("Timestamp", inplace=True)

    return data


def get_stock_data(symbol):
    data = yf.download(
        symbol,
        period="6mo",
        interval="1d",
        auto_adjust=True,
        progress=False
    )

    if data.empty:
        raise ValueError("No stock data returned")

    if isinstance(data.columns, pd.MultiIndex):
        data.columns = data.columns.get_level_values(0)

    return data


print("\nDATE:", datetime.now().strftime("%Y-%m-%d %H:%M"))
print("\n========== CRYPTOCURRENCIES ==========")

for asset in crypto_assets:
    try:
        market_data = get_crypto_data(asset)
        show_analysis(asset, market_data, "GBP")
    except Exception as error:
        print(f"\n{asset}: ERROR - {error}")

print("\n========== STOCK MARKET ==========")

for asset in stock_assets:
    try:
        market_data = get_stock_data(asset)
        show_analysis(asset, market_data, "USD")
    except Exception as error:
        print(f"\n{asset}: ERROR - {error}")

print("\n======================================")
print("Analysis complete.")
print("No real trades have been executed.")
print("======================================")
