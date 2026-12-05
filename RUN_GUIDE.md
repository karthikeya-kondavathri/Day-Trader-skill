# Run Guide

This project is a free, research and paper-trading workflow. It does not place
real trades. Keep `"paper": true` and leave options, margin, and short selling
disabled.

## Requirements

- Python 3.8 or newer. Python 3.11 is the tested version.
- No packages, API keys, accounts, or paid services are required for the local
  tools and offline tests.

Check Python:

```powershell
py -3.11 --version
```

## Verify the installation

From the repository root:

```powershell
py -3.11 -m unittest discover -s tests -v
```

The tests use saved fixtures and do not need network access.

## Configure a market

Create a local `trader` folder, then copy one of the example configurations:

```powershell
New-Item -ItemType Directory -Force trader
Copy-Item trader-budget\config.example.json trader\config.json
```

### US: NYSE and NASDAQ

`trader-budget/config.example.json` is the US example:

```json
{
  "market": "us",
  "currency": "USD",
  "paper": true
}
```

Regular research session: 09:30 to 16:00 America/New_York.

### India: NSE or BSE

For NSE, copy the India example:

```powershell
Copy-Item trader-budget\config.india.example.json trader\config.json
```

It uses:

```json
{
  "market": "nse",
  "currency": "INR",
  "paper": true
}
```

For BSE, change `"market": "nse"` to `"market": "bse"`.

Use Yahoo-format Indian symbols:

- NSE: `RELIANCE.NS`
- BSE: `500325.BO`

India regular-session research is 09:15 to 15:30 Asia/Kolkata. The included
India holiday calendar covers 2026; an uncovered year fails closed in the
risk gate until its calendar is updated.

## Paper-trading workflow

Run commands from the repository root.

```powershell
# 1. Scan US symbols or an explicit watchlist
py -3.11 trader-scanner\scan.py daily --symbols TSLA,NVDA

# 2. Read news for a symbol
py -3.11 trader-news\news.py --tickers TSLA --hours 12

# 3. Check an entry setup
py -3.11 trader-entry\entry.py check TSLA --setup orb --write

# 4. Make a stop and target plan
py -3.11 trader-exit\exit.py plan --stop or-mid --target 1R --write

# 5. Simulate historical outcomes
py -3.11 trader-timemachine\timemachine.py run --write

# 6. Size a proposed paper order
py -3.11 trader-budget\size.py --write

# 7. Enforce risk limits before any ticket is considered ready
py -3.11 trader-risk\check.py

# 8. Display the local paper ticket
py -3.11 trader-broker\ticket.py show
```

For India, create or supply a plan using a canonical NSE/BSE symbol and INR
prices, then use the same sizing and risk commands. The risk gate rejects a
USD/INR mismatch and blocks entries outside the India regular session.

## Alerts and offline runs

```powershell
py -3.11 trader-alerts\alerts.py quote TSLA --write
py -3.11 trader-alerts\alerts.py add --from-plan
py -3.11 trader-alerts\alerts.py check
```

Most tools accept `--offline` and test-style input fixtures. Use offline data
when repeatability matters or a free endpoint is unavailable.

## Safety checks

- Always set a stop loss before sizing an entry.
- Set realistic per-trade and daily-loss limits in `trader/config.json`.
- Do not mix INR and USD plans, prices, orders, portfolios, or broker state.
- Treat Yahoo Finance data as unofficial and potentially delayed.
- A scanner hit, simulation result, or risk PASS is research output, not a
  trading recommendation or a guarantee.

## Troubleshooting

| Problem | What to do |
| --- | --- |
| `market is closed` | Check the configured market, timezone, weekend, and holiday calendar. |
| Invalid Indian symbol | Use `SYMBOL.NS` for NSE or `SYMBOL.BO` for BSE. |
| Currency mismatch | Use one market/currency per workflow and regenerate the order. |
| Yahoo request fails | Retry later, reduce the watchlist, or use `--offline` fixtures. |
| Risk check blocks an order | Read every block reason. Do not bypass the check; adjust the plan or limits instead. |

