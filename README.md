# Trading Bot — Binance Futures Testnet (USDT-M)

Python CLI that places **USDT-M perpetual** orders on **Binance Futures Testnet** via [`python-binance`](https://github.com/sammchardy/python-binance) with **`testnet=True`** (REST base: `https://testnet.binancefuture.com/fapi`).

## Features

- **Order types:** `MARKET`, `LIMIT`, and bonus **`STOP`** (stop-limit)
- **Sides:** `BUY`, `SELL`
- **Layers:** `trading_bot/bot/` (client, orders, validation, logging) and `trading_bot/cli.py` (CLI only)
- **Logging:** API request/response and errors to a log file (default `logs/trading_bot.log`) and the console
- **Input validation** before any network call

## Requirements

- Python **3.10+**
- Dependencies: see `requirements.txt` (`python-binance`, `python-dotenv`)

## API credentials

Create **system-generated (HMAC)** keys with **Futures** permission:

1. Log in at Binance and open **Demo Trading** if you use the demo flow (**Start demo trading** and accept terms when asked).
2. Open **API Management** on the demo site, e.g.  
   [demo.binance.com/.../api-management](https://demo.binance.com/en/my/settings/api-management)  
   (same path on `demo.binance.info` if your region uses it.)

Opening [testnet.binancefuture.com](https://testnet.binancefuture.com) in a browser may **redirect** to Demo Trading; that does not change the **programmatic** testnet `fapi` host the library uses.

Use keys from this **demo / testnet** flow—not from **binance.com → Account → API Management** for **live** trading, which targets production APIs.

## Installation

```bash
cd TradingBot
python3 -m venv .venv
source .venv/bin/activate          # Windows: .venv\Scripts\activate
pip install -r requirements.txt
cp .env.example .env
```

Edit **`.env`**:

```env
BINANCE_API_KEY=your_key_here
BINANCE_API_SECRET=your_secret_here
```

No spaces around `=`. **`.env`** is gitignored; keep **`.env.example`** without real secrets for the repo.

Run CLI commands from the **`TradingBot`** directory so imports and `.env` resolve.

## Usage

```text
python -m trading_bot.cli --symbol SYMBOL --side BUY|SELL --type MARKET|LIMIT|STOP --quantity QTY [--price PRICE] [--stop-price STOP] [--log-file PATH] [--api-key ...] [--api-secret ...] [--no-dotenv]
```

| Argument | Required | Description |
|----------|----------|-------------|
| `--symbol` | Yes | e.g. `BTCUSDT` |
| `--side` | Yes | `BUY` or `SELL` |
| `--type` | Yes | `MARKET`, `LIMIT`, or `STOP` |
| `--quantity` | Yes | Order size (base asset, as a decimal string) |
| `--price` | For `LIMIT` and `STOP` | Limit price |
| `--stop-price` | For `STOP` | Trigger price |
| `--log-file` | No | Default: `logs/trading_bot.log` |
| `--api-key` / `--api-secret` | No | Override env vars |
| `--no-dotenv` | No | Skip loading `.env` |

### Examples

**Market**

```bash
python -m trading_bot.cli --symbol BTCUSDT --side BUY --type MARKET --quantity 0.002
```

**Limit** (`timeInForce` is `GTC`)

```bash
python -m trading_bot.cli --symbol BTCUSDT --side BUY --type LIMIT --quantity 0.002 --price 50000
```

**Stop-limit (bonus)**

```bash
python -m trading_bot.cli --symbol BTCUSDT --side SELL --type STOP --quantity 0.002 \
  --stop-price 51000 --price 50900
```

Choose **quantity** and **limit price** so they satisfy the exchange **minimum notional** and **step size** for that symbol, and ensure your **USDT-M futures** test wallet has enough **margin** for the order (fund or transfer test USDT in the Demo Trading UI as needed).

## Output

The CLI prints an **order request summary**, then key fields from the API response (`orderId`, `status`, `executedQty`, `avgPrice`, etc. when present), and a **success** or **failure** message. Details are also written to the log file.

## Assignment deliverables

Include in your submission:

- Source code, **`README.md`**, **`requirements.txt`**
- Log files from at least one successful **MARKET** and one **LIMIT** run (e.g. separate `--log-file` paths):

```bash
python -m trading_bot.cli --log-file logs/market_order.log --symbol BTCUSDT --side BUY --type MARKET --quantity 0.002
python -m trading_bot.cli --log-file logs/limit_order.log --symbol BTCUSDT --side BUY --type LIMIT --quantity 0.004 --price 30000
```

Adjust symbol, side, quantity, and price to match your account and instrument rules.

## Project layout

```
TradingBot/
  trading_bot/
    bot/
      __init__.py
      client.py           # Client factory (testnet), response formatting
      orders.py           # Order placement + logging
      validators.py       # CLI input validation
      logging_config.py   # File + console logging
    cli.py                # Entry point (argparse)
  logs/
  requirements.txt
  .env.example
  README.md
```

## Assumptions

- **USDT-M** symbols only; validated as `*USDT` (e.g. `BTCUSDT`).
- **Testnet only** in this repo (`testnet=True`); no mainnet toggle.
- **LIMIT** orders use `timeInForce=GTC`.
- Conditional futures types (e.g. `STOP`) follow the behavior of your installed **`python-binance`** version (may use the algo order endpoint).

## Safety

This project is intended for **Futures Testnet** with **test funds**. It does **not** switch to live futures by default.

## GitHub

Do not commit **`.env`**. Commit **`.env.example`** with empty placeholders. Add your submission log files under **`logs/`** after successful runs.

## License

Task submission — use as needed for the application process.
