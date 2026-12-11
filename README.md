# Long Tail Premium Tracker

A tokenized-stock premium tracker, built for the **Long Tail hackathon** (CoinGecko API on Solana, Superteam Earn). Trading track. New work built from **Dec 1, 2026**.

**Live demo:** https://muse.ai/s/premium-tracker-fxj6xp0xkaxqxsxqxz/HUfMObWdWjQQt-vJAiULxASejUnmuC7Lr5ScKzYIXv0

## What it is

A tokenized stock is supposed to track the real share 1:1, but it does not always. The token trades 24/7, the share only trades during market hours, and different issuers and chains have different prices. The gap between the two is the **premium** (or discount), and it is money.

For seven big stocks (NVDA, TSLA, AAPL, MSFT, AMZN, META, GOOGL) this page shows, in plain English:

- The premium %, as the star number, with clear wording like "1.2% above the real share"
- The Solana token price (the xStocks token on Solana, from GeckoTerminal)
- The real share price (Yahoo Finance)
- The token's 24h change
- A premium history line for the last 24h
- The same stock's token versions from other issuers (Ondo, bStocks, Coinbase, Robinhood), side by side, with the cheapest highlighted
- Whether the US stock market is open, or the premium is measured against the last close

Read only. No wallet connection, no trading, no real assets move here.

## How the premium is calculated

```
premium = token_price / share_price - 1
```

Positive means the token costs more than the real share. Negative means it costs less.

## CoinGecko API usage

CoinGecko does the heavy lifting, which is the point of the hackathon:

- `GET /rwas/markets?asset_type=stock`: the tokenized-stock universe, with the aggregated onchain tokenized market price per underlying stock. Note: CoinGecko's own docs say RWA data reflects the onchain tokenized market, not the underlying spot market, which is exactly why the premium exists and why a second source is needed for the real share price.
- `GET /coins/markets?category=tokenized-stock`: per-issuer token prices (xStocks, Ondo, bStocks, Coinbase, Robinhood) and 24h change, which powers the cross-issuer comparison.
- `GET /coins/{id}/market_chart?vs_currency=usd&days=1`: the token price history behind the premium line.
- GeckoTerminal `GET /networks/solana/tokens/{address}`: the xStocks token price on Solana specifically, which is the featured token price and the Solana focus of the entry.

The real share price comes from the Yahoo Finance chart API (`GET /v8/finance/chart/{TICKER}`), which does not allow browser CORS, so the page reaches it through a CORS proxy with retries, and falls back to `data.json` (see below) when that fails.

The page itself calls CoinGecko's public endpoints from the browser, so no key ever ships in client code. The `data.json` snapshot behind it is refreshed server-side every 30 minutes during US market hours using a CoinGecko Analyst API key (granted for the hackathon), which keeps the fallback numbers current without exposing the key. The key lives only in server-side configuration, never in this repo — see `.env.example` for the variable name.

## Files

- `index.html`: the whole app, one self-contained file. Open it in a browser or serve it statically.
- `fetch_data.py`: server-side snapshot script. Fetches CoinGecko, GeckoTerminal, and Yahoo directly (no CORS problem server-side) and writes `data.json`.
- `data.json`: the latest snapshot, refreshed server-side every 30 minutes during US market hours with the keyed CoinGecko fetch described above. The page renders from it instantly, then upgrades each card live; it is also the fallback when a live fetch fails.
- `prototype_share_feed.py`: the original prototype that proved the data layer (CoinGecko RWA markets + Yahoo Finance, no keys).

## Setup

No build step, no dependencies. The page runs with no key at all; a CoinGecko API key is only needed for the optional keyed snapshot refresh.

1. Clone the repo.
2. Open `index.html` in a browser, or serve it: `python3 -m http.server` and open `http://localhost:8000`.
3. To regenerate the fallback snapshot: `python3 fetch_data.py` (writes `data.json`).

The live deployment's snapshot is refreshed on a 30-minute schedule during market hours by a server-side job using the CoinGecko Analyst key; each refresh commits the updated `data.json` to this repo, so the commit history doubles as a freshness log.

## Why this is my own thing

This is not built on anyone else's product. It is a market-data tool: it measures a gap in the market and shows it plainly. The premium tracker is a Trading-track example in the hackathon itself, and the Solana focus (the xStocks token price on Solana, via GeckoTerminal) is what makes it a Solana entry.
