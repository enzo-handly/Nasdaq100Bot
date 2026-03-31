"""
Module for fetching NASDAQ 100 market data: prices, technical indicators, and market structure.
"""

import yfinance as yf
import pandas as pd
import ta
from datetime import datetime, timedelta
import pytz


NY_TZ = pytz.timezone("America/New_York")


def get_nasdaq_prices(period: str = "1mo", interval: str = "1h") -> pd.DataFrame:
    """Fetch NASDAQ 100 (NQ=F futures / QQQ ETF) price data."""
    ticker = yf.Ticker("NQ=F")
    df = ticker.history(period=period, interval=interval)
    if df.empty:
        ticker = yf.Ticker("QQQ")
        df = ticker.history(period=period, interval=interval)
    return df


def get_daily_prices(period: str = "6mo") -> pd.DataFrame:
    """Fetch daily NASDAQ 100 prices for higher timeframe analysis."""
    ticker = yf.Ticker("NQ=F")
    df = ticker.history(period=period, interval="1d")
    if df.empty:
        ticker = yf.Ticker("QQQ")
        df = ticker.history(period=period, interval="1d")
    return df


def calculate_technical_indicators(df: pd.DataFrame) -> dict:
    """Calculate key technical indicators from price data."""
    if df.empty or len(df) < 20:
        return {"error": "Insufficient data for technical analysis"}

    close = df["Close"]
    high = df["High"]
    low = df["Low"]
    volume = df["Volume"] if "Volume" in df.columns else None

    indicators = {}

    # Moving Averages
    indicators["sma_20"] = round(ta.trend.sma_indicator(close, window=20).iloc[-1], 2)
    indicators["sma_50"] = round(ta.trend.sma_indicator(close, window=50).iloc[-1], 2) if len(close) >= 50 else None
    indicators["ema_9"] = round(ta.trend.ema_indicator(close, window=9).iloc[-1], 2)
    indicators["ema_21"] = round(ta.trend.ema_indicator(close, window=21).iloc[-1], 2)

    # RSI
    indicators["rsi_14"] = round(ta.momentum.rsi(close, window=14).iloc[-1], 2)

    # MACD
    macd = ta.trend.MACD(close)
    indicators["macd_line"] = round(macd.macd().iloc[-1], 2)
    indicators["macd_signal"] = round(macd.macd_signal().iloc[-1], 2)
    indicators["macd_histogram"] = round(macd.macd_diff().iloc[-1], 2)

    # Bollinger Bands
    bb = ta.volatility.BollingerBands(close)
    indicators["bb_upper"] = round(bb.bollinger_hband().iloc[-1], 2)
    indicators["bb_middle"] = round(bb.bollinger_mavg().iloc[-1], 2)
    indicators["bb_lower"] = round(bb.bollinger_lband().iloc[-1], 2)

    # ATR (Average True Range) for SL/TP calculation
    atr = ta.volatility.AverageTrueRange(high, low, close, window=14)
    indicators["atr_14"] = round(atr.average_true_range().iloc[-1], 2)

    # Stochastic
    stoch = ta.momentum.StochasticOscillator(high, low, close)
    indicators["stoch_k"] = round(stoch.stoch().iloc[-1], 2)
    indicators["stoch_d"] = round(stoch.stoch_signal().iloc[-1], 2)

    # ADX
    adx = ta.trend.ADXIndicator(high, low, close)
    indicators["adx"] = round(adx.adx().iloc[-1], 2)

    # Current price info
    indicators["current_price"] = round(close.iloc[-1], 2)
    indicators["prev_close"] = round(close.iloc[-2], 2) if len(close) > 1 else None
    indicators["daily_change_pct"] = round(
        ((close.iloc[-1] - close.iloc[-2]) / close.iloc[-2]) * 100, 2
    ) if len(close) > 1 else None

    return indicators


def identify_support_resistance(df: pd.DataFrame, lookback: int = 50) -> dict:
    """Identify key support and resistance levels."""
    if df.empty or len(df) < lookback:
        return {"support_levels": [], "resistance_levels": []}

    recent = df.tail(lookback)
    close = recent["Close"].values
    high = recent["High"].values
    low = recent["Low"].values
    current_price = close[-1]

    # Find swing highs and swing lows
    swing_highs = []
    swing_lows = []

    for i in range(2, len(close) - 2):
        if high[i] > high[i - 1] and high[i] > high[i - 2] and high[i] > high[i + 1] and high[i] > high[i + 2]:
            swing_highs.append(round(high[i], 2))
        if low[i] < low[i - 1] and low[i] < low[i - 2] and low[i] < low[i + 1] and low[i] < low[i + 2]:
            swing_lows.append(round(low[i], 2))

    # Separate into support (below price) and resistance (above price)
    support_levels = sorted([s for s in swing_lows if s < current_price], reverse=True)[:3]
    resistance_levels = sorted([r for r in swing_highs if r > current_price])[:3]

    return {
        "support_levels": support_levels,
        "resistance_levels": resistance_levels,
        "recent_high": round(max(high), 2),
        "recent_low": round(min(low), 2),
    }


def get_market_structure(df: pd.DataFrame) -> dict:
    """Determine market structure: trend direction, HH/HL or LH/LL."""
    if df.empty or len(df) < 20:
        return {"structure": "undefined"}

    close = df["Close"].values
    high = df["High"].values
    low = df["Low"].values

    # Find recent swing points
    swing_highs = []
    swing_lows = []

    for i in range(2, len(close) - 2):
        if high[i] > high[i - 1] and high[i] > high[i + 1]:
            swing_highs.append((i, high[i]))
        if low[i] < low[i - 1] and low[i] < low[i + 1]:
            swing_lows.append((i, low[i]))

    structure = "ranging"
    trend_strength = "weak"

    if len(swing_highs) >= 2 and len(swing_lows) >= 2:
        # Check for Higher Highs and Higher Lows (uptrend)
        hh = swing_highs[-1][1] > swing_highs[-2][1]
        hl = swing_lows[-1][1] > swing_lows[-2][1]

        # Check for Lower Highs and Lower Lows (downtrend)
        lh = swing_highs[-1][1] < swing_highs[-2][1]
        ll = swing_lows[-1][1] < swing_lows[-2][1]

        if hh and hl:
            structure = "bullish"
            trend_strength = "strong" if (swing_highs[-1][1] - swing_highs[-2][1]) > 50 else "moderate"
        elif lh and ll:
            structure = "bearish"
            trend_strength = "strong" if (swing_lows[-2][1] - swing_lows[-1][1]) > 50 else "moderate"
        elif hh and ll:
            structure = "ranging_volatile"
        else:
            structure = "ranging"

    return {
        "structure": structure,
        "trend_strength": trend_strength,
        "last_swing_high": round(swing_highs[-1][1], 2) if swing_highs else None,
        "last_swing_low": round(swing_lows[-1][1], 2) if swing_lows else None,
    }


def get_full_market_analysis() -> dict:
    """Run complete market data analysis."""
    now = datetime.now(NY_TZ)

    # Fetch data from multiple timeframes
    hourly_data = get_nasdaq_prices(period="1mo", interval="1h")
    daily_data = get_daily_prices(period="6mo")

    # Technical indicators on both timeframes
    hourly_technicals = calculate_technical_indicators(hourly_data)
    daily_technicals = calculate_technical_indicators(daily_data)

    # Support/Resistance on daily
    sr_levels = identify_support_resistance(daily_data, lookback=60)

    # Market structure on both timeframes
    hourly_structure = get_market_structure(hourly_data)
    daily_structure = get_market_structure(daily_data)

    # Recent candle data (last 5 candles)
    recent_candles = []
    if not hourly_data.empty:
        for _, row in hourly_data.tail(5).iterrows():
            recent_candles.append({
                "open": round(row["Open"], 2),
                "high": round(row["High"], 2),
                "low": round(row["Low"], 2),
                "close": round(row["Close"], 2),
            })

    return {
        "timestamp": now.strftime("%Y-%m-%d %H:%M:%S %Z"),
        "hourly_technicals": hourly_technicals,
        "daily_technicals": daily_technicals,
        "support_resistance": sr_levels,
        "hourly_structure": hourly_structure,
        "daily_structure": daily_structure,
        "recent_hourly_candles": recent_candles,
    }
