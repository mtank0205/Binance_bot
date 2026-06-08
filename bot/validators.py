import re
from typing import Optional


def validate_symbol(symbol: str) -> str:
    s = symbol.strip().upper()
    if not re.match(r"^[A-Z0-9]{5,20}$", s):
        raise ValueError(
            f"Invalid symbol '{symbol}'. Expected format like 'BTCUSDT', 'ETHUSDT'."
        )
    return s


def validate_side(side: str) -> str:
    s = side.strip().upper()
    if s not in ("BUY", "SELL"):
        raise ValueError("Side must be either 'BUY' or 'SELL'.")
    return s


def validate_order_type(order_type: str) -> str:
    t = order_type.strip().upper()
    allowed = {"MARKET", "LIMIT"}
    if t not in allowed:
        raise ValueError(f"Order type must be one of {allowed}.")
    return t


def validate_quantity(quantity: str, symbol: Optional[str] = None) -> str:
    q = quantity.strip()
    try:
        val = float(q)
    except ValueError:
        raise ValueError(f"Invalid quantity '{quantity}'. Must be a number.")
    if val <= 0:
        raise ValueError("Quantity must be greater than 0.")
    return q


def validate_price(price: str) -> Optional[str]:
    if price is None or price.strip() == "":
        return None
    p = price.strip()
    try:
        val = float(p)
    except ValueError:
        raise ValueError(f"Invalid price '{price}'. Must be a number.")
    if val <= 0:
        raise ValueError("Price must be greater than 0.")
    return p
