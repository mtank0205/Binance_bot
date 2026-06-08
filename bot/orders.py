from typing import Any, Optional

from bot.client import BinanceFuturesClient
from bot.logging_config import setup_logging
from bot.validators import (
    validate_order_type,
    validate_price,
    validate_quantity,
    validate_side,
    validate_symbol,
)

logger = setup_logging()


def place_market_order(
    client: BinanceFuturesClient, symbol: str, side: str, quantity: str
) -> Any:
    symbol = validate_symbol(symbol)
    side = validate_side(side)
    validate_order_type("MARKET")
    validate_quantity(quantity)

    logger.info("--- Order Request Summary ---")
    logger.info("  Symbol : %s", symbol)
    logger.info("  Side   : %s", side)
    logger.info("  Type   : MARKET")
    logger.info("  Qty    : %s", quantity)

    result = client.place_order(
        symbol=symbol,
        side=side,
        order_type="MARKET",
        quantity=quantity,
    )

    _print_order_response(result)
    return result


def place_limit_order(
    client: BinanceFuturesClient,
    symbol: str,
    side: str,
    quantity: str,
    price: str,
) -> Any:
    symbol = validate_symbol(symbol)
    side = validate_side(side)
    validate_order_type("LIMIT")
    validate_quantity(quantity)
    price = validate_price(price)
    if price is None:
        raise ValueError("Price is required for LIMIT orders.")

    logger.info("--- Order Request Summary ---")
    logger.info("  Symbol : %s", symbol)
    logger.info("  Side   : %s", side)
    logger.info("  Type   : LIMIT")
    logger.info("  Qty    : %s", quantity)
    logger.info("  Price  : %s", price)

    result = client.place_order(
        symbol=symbol,
        side=side,
        order_type="LIMIT",
        quantity=quantity,
        price=price,
    )

    _print_order_response(result)
    return result


def _print_order_response(result: dict) -> None:
    order_id = result.get("orderId", "N/A")
    status = result.get("status", "N/A")
    executed_qty = result.get("executedQty", "N/A")
    cum_quote = result.get("cumQuote", "N/A")

    avg_price = "N/A"
    if result.get("avgPrice"):
        avg_price = result["avgPrice"]
    elif float(executed_qty) > 0 and float(cum_quote) > 0:
        avg_price = str(float(cum_quote) / float(executed_qty))

    logger.info("--- Order Response ---")
    logger.info("  orderId     : %s", order_id)
    logger.info("  status      : %s", status)
    logger.info("  executedQty : %s", executed_qty)
    logger.info("  avgPrice    : %s", avg_price)

    if status in ("NEW", "FILLED", "PARTIALLY_FILLED"):
        logger.info("  Result      : SUCCESS")
    else:
        logger.info("  Result      : FAILURE")
