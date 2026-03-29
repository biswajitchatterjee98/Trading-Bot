from __future__ import annotations

import logging
from typing import Any, Dict, Optional

from binance.client import Client

logger = logging.getLogger(__name__)


def create_futures_testnet_client(
    api_key: str,
    api_secret: str,
    *,
    timeout: float = 30.0,
) -> Client:
    """
    USDT-M Futures on Binance testnet.

    python-binance uses https://testnet.binancefuture.com/fapi when testnet=True.
    """
    key, secret = api_key.strip(), api_secret.strip()
    if not key or not secret:
        raise ValueError("API key and secret must be non-empty.")

    client = Client(
        key,
        secret,
        testnet=True,
        requests_params={"timeout": timeout},
    )
    logger.info("Futures testnet client initialized (testnet=True).")
    return client


def format_order_response(response: Dict[str, Any]) -> Dict[str, Optional[str]]:
    """Pick stable fields for CLI output and logging."""
    keys = (
        "orderId",
        "clientOrderId",
        "algoId",
        "status",
        "symbol",
        "side",
        "type",
        "origQty",
        "executedQty",
        "cumQty",
        "avgPrice",
        "price",
        "stopPrice",
        "updateTime",
    )
    out: Dict[str, Optional[str]] = {}
    for k in keys:
        if k not in response:
            continue
        v = response[k]
        out[k] = str(v) if v is not None else None
    return out
