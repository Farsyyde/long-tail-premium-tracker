# Long Tail hackathon — Option 4 breakdown: Exit Liquidity: Live Markets

Prepared Dec 2, 2026 ~20:40 AST, for Dom's pick between option 3 (Premium Tracker) and option 4 (Live Markets).
Sources: live CoinGecko calls made this evening; hackathon pages via web search Dec 2.

## The idea in one line
Exit Liquidity as it already plays — 45-second runs, 8 layers, escape the simulation —
but the charts are real Solana tokens priced live from CoinGecko instead of simulated ones.

## What stays, what changes
- Stays: the game itself (live at exitliquidity.exchange, single-file client-side),
  perps (2x/5x/10x) and prediction markets (YES/NO/FAKE) already in the web version,
  45s sessions, layers, share card.
- Changes (the new work, Dec 1+): a live-price engine. Each run picks a real Solana
  token, polls its live price through the session, and scores the run on the real move.
  README must document that the live engine is the new work; the base game is prior work.

## The one design problem — checked live tonight
Majors barely move in 45 seconds. Tonight SOL was -1.15% over the last hour
(-2.29% over 24h), LINK -0.67%/h. A 45s run on SOL would move ~0.01% — flat and unplayable.
The fix is the token universe: CoinGecko's Solana trending pools tonight showed
24h moves of +31% (Warren/BRK.Bx), +54% (STONK), +45% (SI/NVDAx), +1830% (Jellykit),
-6.6% (TRUMP). So the game must draw from trending / long-tail Solana pools
(CoinGecko onchain trending_pools endpoint), not majors — and score in basis points,
where a 0.5% real move is a big win. That also fits the track name: the long tail.
Open call: keep 45s runs on volatile tokens, or stretch runs (e.g. 2–3 min) — Dom's call.

## Solana + CoinGecko fit (40% of judging is API usage)
- CoinGecko is the game engine, not a sidebar: live prices every few seconds,
  token selection from trending pools, volume/24h change for the pick screen.
  Endpoints: onchain trending pools + token price, all Solana-network.
- Solana angle: every playable token is a Solana token (onchain pools on Solana).
  No real assets move — simulated trades only, same as the web game now.

## Build size vs the Premium Tracker
- Premium Tracker: medium. Feed already proven tonight (7 of 9 tickers clean,
  all premiums within 1%). 2–3 days core + 2 days polish + 1 day video/submit.
  Catch: OnchainTicker already does the same calc; win is being the Solana-focused,
  plain-English version.
- Live Markets: biggest build. New live engine + token picker + scoring in bps +
  wiring into the existing game, then the same polish/video/submit. Roughly 4–5 days
  core, tightest against the Unity Fellowship sprint (due Dec 18, green-screen bug
  still with cc). Catch: no direct competitor — it's Dom's own IP — and the API is
  the core mechanic, which plays well with the 40% API-usage judging weight.
- Track: Live Markets = Consumer Apps (23 entries on Dec 2, least crowded).
  Premium Tracker = Trading (26 entries).

## Deadlines — two uncertainties from earlier, now settled / still open
- Demo video: up to THREE minutes, confirmed from the Superteam listing data
  (earlier "under 2 minutes" was wrong).
- Submissions close Dec 15, 2026, 23:59 UTC (= Dec 15, 19:59 AST). Winners Dec 22.
- API access form: NOT confirmed to have a Dec 12 deadline. What the sources do say:
  the form grants the free Analyst plan through Dec 31, and it is API access, not the
  project submission (submission is on Superteam Earn). Check the Superteam listing
  before assuming Dec 12.
- Proposed window if yes: build Dec 5–13, demo + submit Dec 14–15, Fellowship stays
  priority if time gets tight.

## Decision needed
Build the Premium Tracker, build Live Markets, or skip the hackathon and protect
the Fellowship sprint. Useful to decide by Dec 4 so the Dec 5 build window holds.
