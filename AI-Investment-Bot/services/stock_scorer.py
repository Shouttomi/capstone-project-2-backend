import yfinance as yf
import numpy as np
import pandas as pd
import requests


def get_nifty100_symbols():
    """
    Fetch top 100 NSE listed companies (NIFTY 100) using Yahoo Finance tickers.
    Combines NIFTY 50 and NIFTY Next 50 tickers to form NIFTY 100.
    """
    try:
        nifty50 = [
            "RELIANCE.NS", "TCS.NS", "HDFCBANK.NS", "ICICIBANK.NS", "INFY.NS", "HINDUNILVR.NS", "ITC.NS",
            "BHARTIARTL.NS", "SBIN.NS", "BAJFINANCE.NS", "LT.NS", "AXISBANK.NS", "ASIANPAINT.NS", "MARUTI.NS",
            "KOTAKBANK.NS", "HCLTECH.NS", "ULTRACEMCO.NS", "TITAN.NS", "SUNPHARMA.NS", "WIPRO.NS", "POWERGRID.NS",
            "ADANIENT.NS", "ONGC.NS", "TATAMOTORS.NS", "NESTLEIND.NS", "NTPC.NS", "TATASTEEL.NS", "COALINDIA.NS",
            "BAJAJFINSV.NS", "ADANIPORTS.NS", "GRASIM.NS", "JSWSTEEL.NS", "TECHM.NS", "INDUSINDBK.NS",
            "HDFCLIFE.NS", "CIPLA.NS", "SBILIFE.NS", "DIVISLAB.NS", "DRREDDY.NS", "EICHERMOT.NS", "BRITANNIA.NS",
            "BPCL.NS", "BAJAJ-AUTO.NS", "HEROMOTOCO.NS", "TATACONSUM.NS", "APOLLOHOSP.NS", "HINDZINC.NS",
            "DLF.NS", "VEDL.NS", "ICICIPRULI.NS", "M&M.NS"
        ]

        nifty_next_50 = [
            "PIDILITIND.NS", "GODREJCP.NS", "BANKBARODA.NS", "SHREECEM.NS", "CANBK.NS", "HAVELLS.NS",
            "INDIGO.NS", "PEL.NS", "AMBUJACEM.NS", "TORNTPHARM.NS", "SIEMENS.NS", "PNB.NS", "CHOLAFIN.NS",
             "DLF.NS", "JINDALSTEL.NS", "DMART.NS", "TVSMOTOR.NS", "AUROPHARMA.NS", "ABB.NS",
            "BANDHANBNK.NS", "ICICIGI.NS", "SRF.NS", "ADANIGREEN.NS", "COLPAL.NS", "TRENT.NS", "GAIL.NS",
            "NAUKRI.NS", "MUTHOOTFIN.NS", "BERGEPAINT.NS", "UNITDSPR.NS", "YESBANK.NS", "PGHH.NS", "TORNTPOWER.NS",
            "MARICO.NS", "POLYCAB.NS", "BANKINDIA.NS", "BIOCON.NS", "ADANITRANS.NS", "LUPIN.NS", "IDEA.NS",
            "INDHOTEL.NS", "BEL.NS", "PFC.NS", "RECLTD.NS", "MRF.NS", "ICICISGI.NS", "UBL.NS", "MPHASIS.NS", "OBEROIRLTY.NS"
        ]

        # Combine and remove duplicates
        symbols = list(dict.fromkeys(nifty50 + nifty_next_50))
        print(f"✅ Successfully loaded {len(symbols)} NIFTY 100 symbols from static list.")
        return symbols

    except Exception as e:
        print("⚠️ Could not fetch NIFTY 100 list:", e)
        return ["RELIANCE.NS", "TCS.NS", "INFY.NS", "HDFCBANK.NS", "ICICIBANK.NS"]


def fetch_stock_data(symbol):
    try:
        ticker = yf.Ticker(symbol)
        info = ticker.info
        hist = ticker.history(period="3mo")
        if hist.empty:
            return None
        price = hist["Close"].iloc[-1]
        ma20 = hist["Close"].rolling(window=20).mean().iloc[-1] if len(hist) >= 20 else hist["Close"].mean()
        avg_volume = hist["Volume"].mean()
        volume = hist["Volume"].iloc[-1]
        volatility = float(np.nan_to_num(np.std(hist["Close"].pct_change())))
        return {
            "symbol": symbol.replace(".NS", ""),
            "ma20": float(ma20),
             "price": float(price),
             "sector": info.get("sector", "N/A"),
            "market_cap": float(info.get("marketCap") or 0),
             "volume": int(volume),
             "avg_volume": int(avg_volume),
            "peg": float(info.get("pegRatio") or 2.0),
            "pe": float(info.get("trailingPE") or 20.0),
            "roa": float(info.get("returnOnAssets") or 0.0),
            "net_income": float(info.get("netIncomeToCommon") or 0.0),
            "volatility": volatility,
        }
    except Exception as e:
        print(f"[stock_scorer] fetch error for {symbol}: {e}")
        return None

def score_stock(data):
    score = 0
    peg = data.get("peg", 2.0)
    if peg < 1:
        score += 3
    elif peg < 2:
        score += 1

    if data.get("net_income", 0) > 0 and data.get("roa", 0) > 0:
        score += 2

    if data.get("price", 0) > data.get("ma20", 0):
        score += 2

    vol = data.get("volatility", 1.0)
    if vol < 0.02:
        score += 2
    elif vol < 0.05:
        score += 1

    if data.get("volume", 0) > data.get("avg_volume", 0):
        score += 1

    return score

def classify_score(score):
    if score >= 8:
        return "🟢 Strong Buy"
    elif score >= 5:
        return "🟡 Hold / Moderate"
    else:
        return "🔴 Avoid / Risky"

def get_ranked_stocks(symbols):
    results = []
    for s in symbols:
        data = fetch_stock_data(s)
        if not data:
            continue
        sc = score_stock(data)
        results.append({
             "symbol": data["symbol"],
    "price": round(data["price"], 2),
    "sector": data["sector"],
    "market_cap": data["market_cap"],
    "volume": data["volume"],
    "score": sc,
    "label": classify_score(sc),
        })
    results.sort(key=lambda x: x["score"], reverse=True)
    return results

if __name__ == "__main__":
    symbols = get_nifty100_symbols()
    print(symbols)
    print(f"✅ Fetched {len(symbols)} NIFTY 100 symbols.")
    ranked = get_ranked_stocks(symbols)
    for r in ranked[:20]:  # print top 20
        print(f"{r['symbol']:12s} ₹{r['price']:8.2f} -> {r['label']} (Score {r['score']})")
