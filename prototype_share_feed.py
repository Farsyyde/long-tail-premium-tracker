#!/usr/bin/env python3
"""Prototype: share-price feed for the Long Tail premium tracker.
Two sources, no keys:
  - CoinGecko RWA markets endpoint -> tokenized stock price per underlying
  - Yahoo Finance chart API        -> real share price + market hours
Premium = token_price / share_price - 1
"""
import json
import time
import urllib.request

UA = {"User-Agent": "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36"}

TICKERS = ["NVDA", "TSLA", "AAPL", "MSFT", "AMZN", "META", "GOOGL", "SPY", "QQQ"]


def get_json(url):
    req = urllib.request.Request(url, headers=UA)
    with urllib.request.urlopen(req, timeout=20) as r:
        return json.loads(r.read().decode())


def main():
    # 1. Token prices from CoinGecko (one call, all tokenized stocks)
    rwas = get_json(
        "https://api.coingecko.com/api/v3/rwas/markets?asset_type=stock&per_page=250"
    )
    tokens = {}
    for item in rwas:
        sym = item.get("symbol", "").upper()
        md = item.get("tokenized_market_data") or {}
        price = md.get("current_price")
        if sym and price:
            tokens[sym] = price

    # 2. Share prices from Yahoo, premium per ticker
    now = time.time()
    print(f"{'Ticker':<7} {'Token':>9} {'Share':>9} {'Premium':>9}  Market")
    print("-" * 55)
    for t in TICKERS:
        token = tokens.get(t)
        if token is None:
            print(f"{t:<7} {'n/a':>9} {'n/a':>9} {'n/a':>9}  not in CoinGecko RWA list")
            continue
        data = get_json(
            f"https://query1.finance.yahoo.com/v8/finance/chart/{t}?range=1d&interval=1d"
        )
        meta = data["chart"]["result"][0]["meta"]
        share = meta.get("regularMarketPrice")
        reg = meta.get("currentTradingPeriod", {}).get("regular", {})
        is_open = bool(reg) and reg.get("start", 0) <= now <= reg.get("end", 0)
        status = "OPEN" if is_open else "closed, vs last close"
        if share:
            prem = (token / share - 1) * 100
            print(f"{t:<7} ${token:>8.2f} ${share:>8.2f} {prem:>+8.2f}%  {status}")
        else:
            print(f"{t:<7} ${token:>8.2f} {'n/a':>9} {'n/a':>9}  no Yahoo price")
    print()
    print("Token prices: CoinGecko RWA markets (aggregated onchain tokenized market).")
    print("Share prices: Yahoo Finance regular market price.")
    print("Premium = token / share - 1. Positive = token above the real share.")


if __name__ == "__main__":
    main()
