import argparse
import os
import sys

from bot.client import BinanceFuturesClient
from bot.logging_config import setup_logging
from bot.orders import place_limit_order, place_market_order
from bot.validators import (
    validate_order_type,
    validate_price,
    validate_quantity,
    validate_side,
    validate_symbol,
)

logger = setup_logging()


def get_api_credentials() -> tuple[str, str]:
    api_key = os.environ.get("BINANCE_TESTNET_API_KEY")
    api_secret = os.environ.get("BINANCE_TESTNET_API_SECRET")
    return api_key, api_secret


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="trading-bot",
        description="Place orders on Binance Futures Testnet (USDT-M).",
    )

    parser.add_argument("--symbol", required=True, help="Trading pair (e.g., BTCUSDT)")
    parser.add_argument(
        "--side", required=True, choices=["BUY", "SELL"], help="Order side"
    )
    parser.add_argument(
        "--type",
        dest="order_type",
        required=True,
        choices=["MARKET", "LIMIT"],
        help="Order type",
    )
    parser.add_argument("--qty", "--quantity", dest="quantity", required=True, help="Order quantity")
    parser.add_argument("--price", help="Price (required for LIMIT orders)")
    parser.add_argument("--demo", action="store_true", help="Run in Demo/Simulated mode")

    return parser


def interactive_mode():
    print("=== Binance Futures Testnet Trading Bot ===")
    print("Enter order details below.\n")

    while True:
        try:
            symbol = input("Symbol (e.g., BTCUSDT): ").strip()
            symbol = validate_symbol(symbol)
            break
        except ValueError as e:
            print(f"  ERROR: {e}\n")

    while True:
        try:
            side = input("Side (BUY/SELL): ").strip()
            side = validate_side(side)
            break
        except ValueError as e:
            print(f"  ERROR: {e}\n")

    while True:
        try:
            order_type = input("Order type (MARKET/LIMIT): ").strip()
            order_type = validate_order_type(order_type)
            break
        except ValueError as e:
            print(f"  ERROR: {e}\n")

    while True:
        try:
            quantity = input("Quantity: ").strip()
            quantity = validate_quantity(quantity)
            break
        except ValueError as e:
            print(f"  ERROR: {e}\n")

    price = None
    if order_type == "LIMIT":
        while True:
            try:
                p = input("Price: ").strip()
                price = validate_price(p)
                if price is None:
                    print("  ERROR: Price is required for LIMIT orders.\n")
                    continue
                break
            except ValueError as e:
                print(f"  ERROR: {e}\n")

    return symbol, side, order_type, quantity, price


def main():
    demo_mode = "--demo" in sys.argv
    argv_copy = list(sys.argv)
    if "--demo" in argv_copy:
        argv_copy.remove("--demo")

    parser = build_parser()

    if len(argv_copy) == 1:
        symbol, side, order_type, quantity, price = interactive_mode()
    else:
        args = parser.parse_args()
        symbol = args.symbol
        side = args.side
        order_type = args.order_type
        quantity = args.quantity
        price = args.price
        if args.demo:
            demo_mode = True

        try:
            symbol = validate_symbol(symbol)
            side = validate_side(side)
            order_type = validate_order_type(order_type)
            quantity = validate_quantity(quantity)
            if order_type == "LIMIT":
                price = validate_price(price)
                if price is None:
                    print("ERROR: --price is required for LIMIT orders.")
                    sys.exit(1)
        except ValueError as e:
            print(f"Validation error: {e}")
            sys.exit(1)

    api_key, api_secret = get_api_credentials()
    if not api_key or not api_secret:
        demo_mode = True
        print("\n*** RUNNING IN DEMO (SIMULATED) MODE ***")
        print("Reason: BINANCE_TESTNET_API_KEY and/or BINANCE_TESTNET_API_SECRET not set in environment.\n")
        api_key, api_secret = "DEMO_KEY", "DEMO_SECRET"
    elif demo_mode:
        print("\n*** RUNNING IN DEMO (SIMULATED) MODE ***\n")

    client = BinanceFuturesClient(api_key, api_secret, demo=demo_mode)

    try:
        if order_type == "MARKET":
            result = place_market_order(client, symbol, side, quantity)
        else:
            result = place_limit_order(client, symbol, side, quantity, price)

        print(f"\nOrder placed successfully! Order ID: {result.get('orderId', 'N/A')}")

    except Exception as e:
        logger.error("Failed to place order: %s", str(e))
        print(f"\nFAILED: {e}")
        sys.exit(1)
    finally:
        client.close()


if __name__ == "__main__":
    main()
