"""
ICT Futures Bot v1 — SAFE PAPER MODE ONLY
Scans Binance USD-M Futures public market data and simulates trades locally.
It DOES NOT send orders and DOES NOT need API keys.
"""
import os, time, json
from datetime import datetime, timezone
import ccxt
import pandas as pd

SYMBOLS = os.getenv("SYMBOLS", "BTC/USDT,ETH/USDT,SOL/USDT").split(",")
RISK_PCT = float(os.getenv("RISK_PCT", "0.5"))  # paper-account risk per trade
RR = float(os.getenv("RR", "2.0"))
POLL_SECONDS = int(os.getenv("POLL_SECONDS", "60"))
START_BALANCE = float(os.getenv("PAPER_BALANCE", "1000"))

exchange = ccxt.binanceusdm({"enableRateLimit": True})
paper_balance = START_BALANCE
open_trades = {}
last_signal_candle = {}

def candles(symbol, timeframe, limit=150):
    data = exchange.fetch_ohlcv(symbol, timeframe=timeframe, limit=limit)
    return pd.DataFrame(data, columns=["time","open","high","low","close","volume"])

def pivots(df, left=3, right=3):
    highs, lows = [], []
    for i in range(left, len(df)-right):
        if df.high.iloc[i] == df.high.iloc[i-left:i+right+1].max():
            highs.append((i, float(df.high.iloc[i])))
        if df.low.iloc[i] == df.low.iloc[i-left:i+right+1].min():
            lows.append((i, float(df.low.iloc[i])))
    return highs, lows

def structure_bias(df):
    highs, lows = pivots(df)
    if len(highs) < 2 or len(lows) < 2:
        return "NEUTRAL"
    close = float(df.close.iloc[-2])  # last closed candle
    last_high, prev_high = highs[-1][1], highs[-2][1]
    last_low, prev_low = lows[-1][1], lows[-2][1]
    if last_high > prev_high and last_low > prev_low and close > prev_high:
        return "BULLISH"
    if last_high < prev_high and last_low < prev_low and close < prev_low:
        return "BEARISH"
    return "NEUTRAL"

def detect_setup(df, bias):
    # Uses only completed candles. These are mechanical approximations of ICT concepts,
    # not a claim to identify discretionary ICT setups perfectly.
    a, b, c = df.iloc[-4], df.iloc[-3], df.iloc[-2]
    price = float(c.close)
    atr = float((df.high - df.low).rolling(14).mean().iloc[-2])
    if not atr or pd.isna(atr):
        return None

    # Three-candle fair value gap
    bull_fvg = float(a.high) < float(c.low)
    bear_fvg = float(a.low) > float(c.high)

    # Simple sweep: prior 20-candle extreme taken and close returned inside
    prior = df.iloc[-22:-2]
    bull_sweep = float(c.low) < float(prior.low.min()) and price > float(prior.low.min())
    bear_sweep = float(c.high) > float(prior.high.max()) and price < float(prior.high.max())

    # Confirmed close beyond recent swing range as a simple BOS proxy
    prior_high = float(prior.high.max())
    prior_low = float(prior.low.min())
    bull_bos = price > prior_high
    bear_bos = price < prior_low

    if bias == "BULLISH" and bull_sweep and bull_fvg and bull_bos:
        entry = price
        stop = min(float(c.low), float(b.low)) - 0.15 * atr
        if stop >= entry:
            return None
        return {"side":"LONG", "entry":entry, "stop":stop,
                "target":entry + RR*(entry-stop), "reason":"Bullish bias + sweep + FVG + BOS"}
    if bias == "BEARISH" and bear_sweep and bear_fvg and bear_bos:
        entry = price
        stop = max(float(c.high), float(b.high)) + 0.15 * atr
        if stop <= entry:
            return None
        return {"side":"SHORT", "entry":entry, "stop":stop,
                "target":entry - RR*(stop-entry), "reason":"Bearish bias + sweep + FVG + BOS"}
    return None

def risk_size(entry, stop):
    risk_cash = paper_balance * RISK_PCT / 100
    distance = abs(entry-stop)
    return 0 if distance == 0 else risk_cash / distance

def manage_paper_trades(symbol, price):
    global paper_balance
    trade = open_trades.get(symbol)
    if not trade:
        return
    hit_sl = price <= trade["stop"] if trade["side"] == "LONG" else price >= trade["stop"]
    hit_tp = price >= trade["target"] if trade["side"] == "LONG" else price <= trade["target"]
    if hit_sl or hit_tp:
        exit_price = trade["stop"] if hit_sl else trade["target"]
        pnl = ((exit_price-trade["entry"]) if trade["side"]=="LONG" else (trade["entry"]-exit_price))*trade["qty"]
        paper_balance += pnl
        print(f"\nPAPER CLOSE {symbol} {trade['side']} | {'SL' if hit_sl else 'TP'} | PnL={pnl:.2f} | Balance={paper_balance:.2f}")
        del open_trades[symbol]

def scan(symbol):
    global open_trades
    h4 = candles(symbol, "4h")
    h1 = candles(symbol, "1h")
    m15 = candles(symbol, "15m")
    bias4 = structure_bias(h4)
    bias1 = structure_bias(h1)
    if bias4 != bias1 or bias4 == "NEUTRAL":
        print(f"{symbol}: no trade — 4H={bias4}, 1H={bias1}")
        return
    setup = detect_setup(m15, bias4)
    last_price = float(m15.close.iloc[-1])
    manage_paper_trades(symbol, last_price)
    if setup and symbol not in open_trades:
        candle_id = int(m15.time.iloc[-2])
        if last_signal_candle.get(symbol) == candle_id:
            return
        qty = risk_size(setup["entry"], setup["stop"])
        if qty <= 0:
            return
        setup.update({"qty":qty, "symbol":symbol, "opened":datetime.now(timezone.utc).isoformat()})
        open_trades[symbol] = setup
        last_signal_candle[symbol] = candle_id
        print("\nPAPER OPEN", json.dumps(setup, indent=2))
    else:
        print(f"{symbol}: no setup | 4H/1H={bias4}")

def main():
    print("ICT Futures Bot v1 — PAPER MODE ONLY")
    print("No API keys, no live orders. Ctrl+C to stop.")
    while True:
        for symbol in SYMBOLS:
            try:
                scan(symbol.strip())
            except Exception as exc:
                print(f"{symbol}: error: {exc}")
        time.sleep(POLL_SECONDS)

if __name__ == "__main__":
    main()