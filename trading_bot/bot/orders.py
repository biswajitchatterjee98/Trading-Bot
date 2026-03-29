from __future__ import annotations

import json
import logging
from typing import Any, Dict

from binance.client import Client
from binance.exceptions import BinanceAPIException, BinanceRequestException

from trading_bot.bot.client import format_order_response
from trading_bot.bot.validators import OrderParams, OrderType

logger = logging.getLogger(__name__)


def _build_futures_order_kwargs(params: OrderParams) -> Dict[str, Any]:
    kwargs: Dict[str, Any] = {
        "symbol": params.symbol,
        "side": params.side.value,
        "quantity": str(params.quantity),
    }

    if params.order_type is OrderType.MARKET:
        kwargs["type"] = "MARKET"
    elif params.order_type is OrderType.LIMIT:
        kwargs["type"] = "LIMIT"
        kwargs["timeInForce"] = "GTC"
        kwargs["price"] = str(params.price)
    else:
        kwargs["type"] = "STOP"
        kwargs["timeInForce"] = "GTC"
        kwargs["price"] = str(params.price)
        kwargs["stopPrice"] = str(params.stop_price)

    return kwargs


def place_futures_order(client: Client, params: OrderParams) -> Dict[str, Any]:
    """
    Place a USDT-M futures order on testnet via python-binance.

    Returns the raw API response dict.
    """
    payload = _build_futures_order_kwargs(params)
    logger.info("Order request: %s", json.dumps(payload, sort_keys=True))

    try:
        result = client.futures_create_order(**payload)
    except BinanceAPIException as e:
        logger.error(
            "Binance API error: code=%s msg=%s",
            getattr(e, "code", None),
            getattr(e, "message", str(e)),
        )
        raise
    except BinanceRequestException as e:
        logger.error("Binance request error: %s", e)
        raise

    logger.info("Order response: %s", json.dumps(result, default=str, sort_keys=True))
    return result


def summarize_response_for_display(raw: Dict[str, Any]) -> Dict[str, Any]:
    return format_order_response(raw)
