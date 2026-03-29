# Binance Futures Testnet — simplified trading bot

Small Python CLI for placing **USDT-M** orders on **Binance Futures Testnet**, with a separated API layer, file logging, and input validation.

## Prerequisites

- Python 3.10+ (3.x as required by the brief)
- **Futures testnet API credentials** that authenticate against the USDT-M futures testnet REST API (see below)

The app uses `python-binance` with **`testnet=True`**. Requests are signed against the futures testnet REST base path: **`https://testnet.binancefuture.com/fapi`** (as in the assignment brief).

## Getting API keys (browser vs API)

Binance often **redirects** opening [testnet.binancefuture.com](https://testnet.binancefuture.com) in a browser to **Demo Trading** on **`demo.binance.com`**. That is normal: the **marketing / web UI** and the **programmatic testnet `fapi` host** are not the same page.

**Typical flow today:**

1. Ensure you are logged into Binance in the browser.
2. Use **Demo Trading** if prompted: click **Start demo trading** and accept the demo terms until setup finishes (otherwise you may loop on the landing page).
3. Open **API Management on the demo domain**, for example:
   - [https://demo.binance.com/en/my/settings/api-management](https://demo.binance.com/en/my/settings/api-management)  
   If that does not load, try the same path on **`demo.binance.info`** (some regions use it).
4. Click **Create API**, choose **System generated** (HMAC): you receive an **API Key** and **Secret Key**.
5. Enable **Futures** / contract permissions as offered; avoid **Withdraw** unless you have a specific need (not required for this task).
6. Copy both values into **`.env`** (see Setup). The secret is often shown **once**—if you lose it, create a new key.

**Do not use** keys from **main** Binance **binance.com → Account → API Management** for this project: those are for **live** trading. They usually fail here with errors like **`-2015 Invalid API-key, IP, or permissions`** because this bot talks to **testnet `fapi`**, not production.

## Setup

```bash
cd TradingBot
python3 -m venv .venv
source .venv/bin/activate   # Windows: .venv\Scripts\activate
pip install -r requirements.txt
cp .env.example .env
# Edit .env: BINANCE_API_KEY=... and BINANCE_API_SECRET=... (no spaces around '=')
```

- **`.env`** holds real secrets and is **gitignored**—do not commit it.
- **`.env.example`** stays **empty** (placeholders only) for GitHub.

The CLI loads **`.env`** from the current working directory before reading credentials (run commands from the `TradingBot` folder).

## Real money / fees

**With this repository as shipped:** there are **no real debits** from your bank or spot wallet. All orders go to **Futures Testnet** (`testnet=True`), which uses **test balances** only.

**If you ever** point the client at **live** futures (`testnet=False` / production `fapi`) and use **live** API keys, then trades and fees are **real**. This repo does not enable that path by default.

## How to run

From the `TradingBot` directory (so imports resolve):

**Minimum notional:** On many symbols (including `BTCUSDT`) the testnet enforces a **minimum order value of about 100 USDT** (`notional = quantity × price`). If you see **`-4164`**, increase `--quantity` (for MARKET, notional uses the market price) or pick a limit price so `quantity × price ≥ 100`.

```bash
python -m trading_bot.cli --symbol BTCUSDT --side BUY --type MARKET --quantity 0.002
```

### Limit order

```bash
python -m trading_bot.cli --symbol BTCUSDT --side BUY --type LIMIT --quantity 0.002 --price 50000
```

### Bonus: stop-limit (`STOP`)

Uses the futures **STOP** type (stop-limit). Requires both trigger and limit prices:

```bash
python -m trading_bot.cli --symbol BTCUSDT --side SELL --type STOP --quantity 0.002 \
  --stop-price 51000 --price 50900
```

### Logging

- Default log file: `logs/trading_bot.log`
- Override: `--log-file path/to/custom.log`
- You may pass credentials via `--api-key` / `--api-secret` instead of `.env` (avoid shell history on shared machines).

### Disable `.env` loading

```bash
python -m trading_bot.cli --no-dotenv ...
```

## Deliverable: log files

The assignment asks for logs from at least one **MARKET** and one **LIMIT** run.

1. Run a market order and a limit order successfully (use small size on testnet).
2. Commit the resulting files, for example:
   - `logs/market_order.log` — use `--log-file logs/market_order.log` for the market run
   - `logs/limit_order.log` — use `--log-file logs/limit_order.log` for the limit run

Example:

```bash
python -m trading_bot.cli --log-file logs/market_order.log --symbol BTCUSDT --side BUY --type MARKET --quantity 0.002
python -m trading_bot.cli --log-file logs/limit_order.log --symbol BTCUSDT --side BUY --type LIMIT --quantity 0.004 --price 30000
```

Adjust symbol, side, quantity, and limit price to whatever your testnet filters and balance allow.

## Troubleshooting

| Symptom | Likely cause |
|--------|----------------|
| **`-2015` Invalid API-key** | Keys from **live** binance.com API Management, IP whitelist blocking your PC, or futures permission off for that key. Use keys from **demo** API Management (see above). |
| **`-4164` (notional too small)** | Order value in USDT is below the symbol minimum (often **100 USDT** on testnet). Increase quantity or limit price so **quantity × price** meets the minimum. |
| **`-2019` Margin is insufficient** | Your **USDT-M futures** test wallet does not have enough **available margin**. In **Demo Trading**, transfer or claim **test USDT** into the **USDT-M Futures** wallet (or raise leverage in the UI to reduce margin per order). |
| **Other filter / precision errors** | Wrong step size or tick size; check `futures_exchange_info` for the symbol on testnet. |
| **Missing API credentials** | Run from `TradingBot` with a filled **`.env`**, or pass `--api-key` / `--api-secret`. |

If your keys only ever work against **Binance Demo FAPI** (`demo-fapi.binance.com`) and never against testnet `fapi`, you would need to change the client to use **`demo=True`** in `python-binance` instead of **`testnet=True`**—that is a different environment than this README’s default.

## Project layout

```
TradingBot/
  trading_bot/
    bot/
      client.py          # Binance client factory (testnet) + response helpers
      orders.py          # futures order placement + logging
      validators.py      # CLI input validation
      logging_config.py
    cli.py               # argparse entrypoint
  logs/
  requirements.txt
  README.md
  .env.example
```

## Assumptions

- **USDT-M perpetuals only**; symbols are validated as `*USDT` (e.g. `BTCUSDT`).
- **Futures testnet (`testnet=True`) only**; no mainnet switch in this repo.
- **LIMIT** orders use `timeInForce=GTC`.
- **python-binance** may route conditional types (e.g. `STOP`) to the futures algo order endpoint; behavior depends on the installed library version.

## Publishing to GitHub

1. Create a new repository (no secrets).
2. Do **not** commit **`.env`** (it is gitignored).
3. Add your two log files under `logs/` after successful testnet runs.
4. Push this `TradingBot` folder (or its contents as the repo root, your choice).

## License

Task submission — use as needed for the application process.
