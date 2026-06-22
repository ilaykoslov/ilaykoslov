import ccxt
import pandas as pd
import ta
import time
from datetime import datetime

def fetch_data(symbol='RAVE/USDT', timeframe='1h', limit=100):
    """
    Fetches historical OHLCV data from MEXC.
    """
    try:
        # RAVE/USDT is available on MEXC
        exchange = ccxt.mexc()

        # Fetch OHLCV data
        ohlcv = exchange.fetch_ohlcv(symbol, timeframe, limit=limit)

        # Convert to pandas DataFrame
        df = pd.DataFrame(ohlcv, columns=['timestamp', 'open', 'high', 'low', 'close', 'volume'])

        # Convert timestamp to datetime
        df['timestamp'] = pd.to_datetime(df['timestamp'], unit='ms')

        return df
    except Exception as e:
        print(f"Error fetching data: {e}")
        return None

def generate_signals(df):
    """
    Calculates technical indicators and generates a trading signal.
    """
    if df is None or len(df) < 26: # Need enough data for indicators
        return "INSUFFICIENT DATA"

    # Calculate Simple Moving Averages (SMA)
    # Short-term (e.g., 9 periods)
    df['sma_9'] = ta.trend.sma_indicator(df['close'], window=9)
    # Long-term (e.g., 21 periods)
    df['sma_21'] = ta.trend.sma_indicator(df['close'], window=21)

    # Calculate Relative Strength Index (RSI)
    df['rsi'] = ta.momentum.rsi(df['close'], window=14)

    # Get the latest data point
    latest = df.iloc[-1]
    previous = df.iloc[-2]

    signal = "HOLD"
    reason = "No clear trend change."

    # SMA Crossover Strategy
    if previous['sma_9'] <= previous['sma_21'] and latest['sma_9'] > latest['sma_21']:
        if latest['rsi'] < 70: # Check if not overbought
            signal = "BUY"
            reason = "SMA 9 crossed above SMA 21 (Bullish Crossover) and RSI is below 70."
    elif previous['sma_9'] >= previous['sma_21'] and latest['sma_9'] < latest['sma_21']:
        if latest['rsi'] > 30: # Check if not oversold
            signal = "SELL"
            reason = "SMA 9 crossed below SMA 21 (Bearish Crossover) and RSI is above 30."

    # Also consider RSI extremes
    if latest['rsi'] >= 70 and signal != "SELL":
        signal = "SELL (Weak)"
        reason = "RSI indicates overbought conditions."
    elif latest['rsi'] <= 30 and signal != "BUY":
        signal = "BUY (Weak)"
        reason = "RSI indicates oversold conditions."

    return {
        "timestamp": latest['timestamp'],
        "close_price": latest['close'],
        "sma_9": latest['sma_9'],
        "sma_21": latest['sma_21'],
        "rsi": latest['rsi'],
        "signal": signal,
        "reason": reason
    }

def print_signal(signal_data):
    """
    Prints the signal data in a formatted way.
    """
    if signal_data == "INSUFFICIENT DATA":
        print("Not enough data to generate signals.")
        return

    print("="*50)
    print(f"RAVE/USDT Signal Generator")
    print(f"Time: {signal_data['timestamp']}")
    print("="*50)
    print(f"Current Price : {signal_data['close_price']:.6f} USDT")
    print(f"SMA (9)       : {signal_data['sma_9']:.6f}")
    print(f"SMA (21)      : {signal_data['sma_21']:.6f}")
    print(f"RSI (14)      : {signal_data['rsi']:.2f}")
    print("-" * 50)
    print(f"SIGNAL        : {signal_data['signal']}")
    print(f"Reason        : {signal_data['reason']}")
    print("="*50)

if __name__ == "__main__":
    print("Initializing RAVE/USDT Signal Generator...")
    print("Fetching latest data from MEXC...")

    df = fetch_data(symbol='RAVE/USDT', timeframe='15m', limit=100)

    if df is not None:
        signal_info = generate_signals(df)
        print_signal(signal_info)
    else:
        print("Failed to fetch data and generate signal.")
