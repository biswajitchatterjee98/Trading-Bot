from __future__ import annotations

import re
from dataclasses import dataclass
from decimal import Decimal, InvalidOperation
from enum import Enum
from typing import Optional


class Side(str, Enum):
    BUY = "BUY"
    SELL = "SELL"


class OrderType(str, Enum):
    MARKET = "MARKET"
    LIMIT = "LIMIT"
    STOP = "STOP"


# Base asset length varies (e.g. BTCUSDT); require explicit USDT quote suffix.
_SYMBOL_RE = re.compile(r"^[A-Z0-9]{2,16}USDT$")


@dataclass(frozen=True)
class OrderParams:
    symbol: str
    side: Side
    order_type: OrderType
    quantity: Decimal
    price: Optional[Decimal]
    stop_price: Optional[Decimal]


def _parse_decimal(name: str, raw: str) -> Decimal:
    raw = raw.strip()
    try:
        d = Decimal(raw)
    except InvalidOperation as e:
        raise ValueError(f"{name} must be a valid decimal number.") from e
    if d <= 0:
        raise ValueError(f"{name} must be positive.")
    return d


def parse_order_params(
    symbol: str,
    side: str,
    order_type: str,
    quantity: str,
    price: Optional[str],
    stop_price: Optional[str],
) -> OrderParams:
    sym = symbol.strip().upper()
    if not _SYMBOL_RE.match(sym):
        raise ValueError(
            "symbol must look like a USDT-M perpetual (e.g. BTCUSDT), uppercase letters/digits ending in USDT."
        )

    try:
        s = Side(side.strip().upper())
    except ValueError as e:
        raise ValueError("side must be BUY or SELL.") from e

    try:
        ot = OrderType(order_type.strip().upper())
    except ValueError as e:
        raise ValueError("order type must be MARKET, LIMIT, or STOP (stop-limit bonus).") from e

    qty = _parse_decimal("quantity", quantity)

    p: Optional[Decimal] = None
    sp: Optional[Decimal] = None

    if ot is OrderType.LIMIT:
        if not price:
            raise ValueError("price is required for LIMIT orders.")
        p = _parse_decimal("price", price)

    if ot is OrderType.STOP:
        if not price:
            raise ValueError("price (limit price) is required for STOP (stop-limit) orders.")
        if not stop_price:
            raise ValueError("stop_price is required for STOP (stop-limit) orders.")
        p = _parse_decimal("price", price)
        sp = _parse_decimal("stop_price", stop_price)

    if ot is OrderType.MARKET and price:
        raise ValueError("price must not be set for MARKET orders.")
    if ot is OrderType.MARKET and stop_price:
        raise ValueError("stop_price must not be set for MARKET orders.")

    return OrderParams(
        symbol=sym,
        side=s,
        order_type=ot,
        quantity=qty,
        price=p,
        stop_price=sp,
    )
