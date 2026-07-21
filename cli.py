"""
CLI entry point for the trading bot.

Usage examples:
    python cli.py --symbol BTCUSDT --side BUY --type MARKET --quantity 0.01
    python cli.py --symbol BTCUSDT --side SELL --type LIMIT --quantity 0.01 --price 60000
"""

import argparse
import sys

from bot.client import BinanceFuturesTestnetClient, BinanceClientError
from bot.orders import place_order
from bot.logging_config import get_logger

logger = get_logger(__name__)


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="trading_bot",
        description="Place MARKET or LIMIT orders on Binance Futures Testnet (USDT-M).",
    )
    parser.add_argument("--symbol", required=True, help="Trading pair, e.g. BTCUSDT")
    parser.add_argument("--side", required=True, choices=["BUY", "SELL", "buy", "sell"], help="Order side")
    parser.add_argument(
        "--type", dest="order_type", required=True,
        choices=["MARKET", "LIMIT", "market", "limit"], help="Order type"
    )
    parser.add_argument("--quantity", required=True, type=float, help="Order quantity")
    parser.add_argument("--price", required=False, type=float, default=None, help="Price (required for LIMIT orders)")
    return parser


def print_summary(request: dict):
    print("\n--- Order Request ---")
    print(f"  Symbol:   {request.get('symbol')}")
    print(f"  Side:     {request.get('side')}")
    print(f"  Type:     {request.get('order_type')}")
    print(f"  Quantity: {request.get('quantity')}")
    if request.get("order_type") == "LIMIT":
        print(f"  Price:    {request.get('price')}")


def print_result(result):
    if result.success:
        print("\n--- Order Response ---")
        print(f"  Order ID:      {result.order_id}")
        print(f"  Status:        {result.status}")
        print(f"  Executed Qty:  {result.executed_qty}")
        print(f"  Avg Price:     {result.avg_price}")
        print("\n✅ SUCCESS: Order placed successfully.\n")
    else:
        print("\n❌ FAILURE: Order was not placed.")
        print(f"  Reason: {result.error}\n")


def main():
    parser = build_parser()
    args = parser.parse_args()

    request_preview = {
        "symbol": args.symbol,
        "side": args.side,
        "order_type": args.order_type,
        "quantity": args.quantity,
        "price": args.price,
    }
    print_summary(request_preview)

    try:
        client = BinanceFuturesTestnetClient()
    except BinanceClientError as e:
        logger.error("Failed to initialize client: %s", str(e))
        print(f"\n❌ FAILURE: {e}\n")
        sys.exit(1)

    result = place_order(
        client,
        symbol=args.symbol,
        side=args.side,
        order_type=args.order_type,
        quantity=args.quantity,
        price=args.price,
    )

    print_result(result)
    sys.exit(0 if result.success else 1)


if __name__ == "__main__":
    main()
