#!/usr/bin/env python3
"""Fetch the premium-tracker snapshot and write data.json.

Runs server-side (GitHub Action, every 30 minutes). No CORS problem here:
Yahoo is called directly. The static page uses this file only as a fallback
when its live Yahoo fetch fails.

Sources, no keys:
  - CoinGecko RWA markets + tokenized-stock category -> token prices
  - GeckoTerminal -> the xStocks token price on Solana
  - Yahoo Finance chart API -> real share price + previous close
Premium = token_price / share_price - 1.
"""
import json
import time
import urllib.request

UA = {"User-Agent": "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36"}

STOCKS = [
    ("NVDA", "nvidia-xstock", "Xsc9qvGR1efVDFGLrVsmkzv3qi45LTBjeUKSPmx9qEh"),
    ("TSLA", "tesla-xstock", "XsDoVfqeBukxuZHWhdvWHBhgEHjGNst4MLodqsJHzoB"),
    ("AAPL", "apple-xstock", "XsbEhLAtcf6HdfpFZ5xEMdqW8nfAvcsP5bdudRLJzJp"),
    ("MSFT", "microsoft-xstock", "XspzcW1PRtgf6Wj92HCiZdjzKCyFekVD8P5Ueh3dRMX"),
    ("AMZN", "amazon-xstock", "Xs3eBt7uRfJX8QUs4suhyU8p2M6DoUDrJyWBa8LLZsg"),
    ("META", "meta-xstock", "Xsa62P5mvPszXL1krVUnU5ar38bBSVcWAB6fmPCo5Zu"),
    ("GOOGL", "alphabet-xstock", "XsCPL9dNWBMvFtTmwcCA5v3xWPSMEBCszbQdiLLq6aN"),
]

CG = "https://api.coingecko.com/api/v3"
GT = "https://api.geckoterminal.com/api/v2"


def get_json(url):
    req = urllib.request.Request(url, headers=UA)
    with urllib.request.urlopen(req, timeout=25) as r:
        return json.loads(r.read().decode())


def main():
    now = time.time()
    out = {"generated_at": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime(now)), "stocks": {}}

    # Token prices per issuer, from CoinGecko category endpoint.
    cat = {}
    try:
        data = get_json(CG + "/coins/markets?vs_currency=usd&category=tokenized-stock&per_page=250&price_change_percentage=24h")
        for tok in data:
            if "xstock" in tok.get("id", ""):
                sym = tok["symbol"].upper().replace("X", "")
                cat[sym] = {"price": tok.get("current_price"), "chg24": tok.get("price_change_percentage_24h_in_currency")}
    except Exception as e:
        print("category fetch failed:", e)

    market_open = None
    for ticker, xstock_id, sol_addr in STOCKS:
        entry = {}
        # Solana pool price (GeckoTerminal).
        try:
            d = get_json(GT + "/networks/solana/tokens/" + sol_addr)
            entry["tokenSolana"] = float(d["data"]["attributes"]["price_usd"])
        except Exception as e:
            print(ticker, "geckoterminal failed:", e)
            entry["tokenSolana"] = None
        # xStocks token price + 24h change (CoinGecko).
        c = cat.get(ticker)
        entry["token"] = c["price"] if c else None
        entry["tokenChg24"] = c["chg24"] if c else None
        # Real share price (Yahoo chart).
        try:
            d = get_json("https://query1.finance.yahoo.com/v8/finance/chart/%s?range=1d&interval=1d" % ticker)
            meta = d["chart"]["result"][0]["meta"]
            entry["share"] = meta.get("regularMarketPrice")
            entry["sharePrevClose"] = meta.get("chartPreviousClose")
            reg = (meta.get("currentTradingPeriod") or {}).get("regular") or {}
            if reg.get("start") and reg.get("end"):
                market_open = reg["start"] <= now <= reg["end"]
        except Exception as e:
            print(ticker, "yahoo failed:", e)
            entry["share"] = None
            entry["sharePrevClose"] = None
        # Premium, preferring the Solana token price.
        tok = entry.get("tokenSolana") if entry.get("tokenSolana") is not None else entry.get("token")
        sh = entry.get("share")
        entry["premium"] = ((tok / sh - 1) * 100) if (tok and sh) else None
        out["stocks"][ticker] = entry

    out["market_open"] = market_open
    with open("data.json", "w") as f:
        json.dump(out, f, indent=2)
    print("wrote data.json")
    for t, e in out["stocks"].items():
        prem = e.get("premium")
        print(f"  {t}: token={e.get('tokenSolana')} share={e.get('share')} premium={('%+.2f%%' % prem) if prem is not None else 'n/a'}")


if __name__ == "__main__":
    main()
