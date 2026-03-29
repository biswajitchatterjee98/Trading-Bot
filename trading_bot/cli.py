from __future__ import annotations

import argparse
import logging
import os
import sys
from pathlib import Path

from dotenv import load_dotenv

from trading_bot.bot.client import create_futures_testnet_client, format_order_response
from trading_bot.bot.logging_config import setup_logging
from trading_bot.bot.orders import place_futures_order
from trading_bot.bot.validators import parse_order_params

logger = logging.getLogger(__name__)


def _build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(
        description="Place USDT-M orders on Binance Futures Testnet.",
    )
    p.add_argument("--symbol", required=True, help="e.g. BTCUSDT")
    p.add_argument("--side", required=True, choices=("BUY", "SELL"))
    p.add_argument(
        "--type",
        dest="order_type",
        required=True,
        choices=("MARKET", "LIMIT", "STOP"),
        help="MARKET, LIMIT, or STOP (stop-limit; bonus).",
    )
    p.add_argument("--quantity", required=True, help="Order quantity (base asset)")
    p.add_argument("--price", help="Limit price (required for LIMIT and STOP)")
    p.add_argument(
        "--stop-price",
        help="Trigger price for STOP (stop-limit) orders",
    )
    p.add_argument(
        "--log-file",
        default="logs/trading_bot.log",
        help="Log file path (default: logs/trading_bot.log)",
    )
    p.add_argument(
        "--api-key",
        default=os.environ.get("BINANCE_API_KEY", ""),
        help="Override BINANCE_API_KEY",
    )
    p.add_argument(
        "--api-secret",
        default=os.environ.get("BINANCE_API_SECRET", ""),
        help="Override BINANCE_API_SECRET",
    )
    p.add_argument(
        "--no-dotenv",
        action="store_true",
        help="Do not load a .env file from the current working directory",
    )
    return p


def _print_section(title: str) -> None:
    print(f"\n=== {title} ===")


def main(argv: list[str] | None = None) -> int:
    argv = argv if argv is not None else sys.argv[1:]
    if "--no-dotenv" not in argv:
        load_dotenv()

    args = _build_parser().parse_args(argv)

    setup_logging(Path(args.log_file))

    try:
        params = parse_order_params(
            args.symbol,
            args.side,
            args.order_type,
            args.quantity,
            args.price,
            args.stop_price,
        )
    except ValueError as e:
        print(f"Validation error: {e}", file=sys.stderr)
        logger.warning("Validation failed: %s", e)
        return 2

    api_key = (args.api_key or os.environ.get("BINANCE_API_KEY", "")).strip()
    api_secret = (args.api_secret or os.environ.get("BINANCE_API_SECRET", "")).strip()
    if not api_key or not api_secret:
        print(
            "Missing API credentials. Set BINANCE_API_KEY and BINANCE_API_SECRET "
            "or pass --api-key / --api-secret.",
            file=sys.stderr,
        )
        return 2

    _print_section("Order request summary")
    print(f"  symbol:    {params.symbol}")
    print(f"  side:      {params.side.value}")
    print(f"  type:      {params.order_type.value}")
    print(f"  quantity:  {params.quantity}")
    if params.price is not None:
        print(f"  price:     {params.price}")
    if params.stop_price is not None:
        print(f"  stopPrice: {params.stop_price}")

    try:
        client = create_futures_testnet_client(api_key, api_secret)
        raw = place_futures_order(client, params)
    except ValueError as e:
        print(f"Configuration error: {e}", file=sys.stderr)
        logger.exception("Configuration error")
        return 2
    except Exception as e:  # BinanceAPIException, BinanceRequestException, network
        print(f"Order failed: {e}", file=sys.stderr)
        logger.exception("Order placement failed")
        return 1

    summary = format_order_response(raw)
    _print_section("Order response (key fields)")
    for k in sorted(summary.keys()):
        print(f"  {k}: {summary[k]}")

    _print_section("Result")
    print("  SUCCESS — order accepted by the API.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
