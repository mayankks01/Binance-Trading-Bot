#!/usr/bin/env python3
"""
CLI entry point for the Binance Futures Testnet Trading Bot.

Usage examples:
    # Market BUY
    python -m bot.cli --symbol BTCUSDT --side BUY --type MARKET --quantity 0.001

    # Limit SELL
    python -m bot.cli --symbol ETHUSDT --side SELL --type LIMIT --quantity 0.01 --price 3500

    # Stop-Market BUY
    python -m bot.cli --symbol BTCUSDT --side BUY --type STOP_MARKET --quantity 0.001 --stop-price 65000
"""

from __future__ import annotations

import argparse
import os
import sys,io

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')
sys.stderr = io.TextIOWrapper(sys.stderr.buffer, encoding='utf-8')

from bot.client import BinanceClient
from bot.logging_config import setup_logger
from bot.orders import build_order_request, place_order
from bot.validators import ValidationError

logger = setup_logger("cli")

BANNER = r"""
╔══════════════════════════════════════════════╗
║   Binance Futures Testnet  –  Trading Bot   ║
╚══════════════════════════════════════════════╝
"""


def _get_credentials() -> tuple[str, str]:
    """Read API credentials from environment variables."""
    api_key = os.getenv("BINANCE_API_KEY", "").strip()
    api_secret = os.getenv("BINANCE_API_SECRET", "").strip()
    if not api_key or not api_secret:
        print(
            "\n[ERROR] Missing API credentials.\n"
            "Set environment variables before running:\n"
            "  export BINANCE_API_KEY=<your_key>\n"
            "  export BINANCE_API_SECRET=<your_secret>\n"
        )
        sys.exit(1)
    return api_key, api_secret


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="trading_bot",
        description="Place orders on Binance Futures Testnet (USDT-M)",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog=__doc__,
    )
    parser.add_argument(
        "--symbol", "-s",
        required=True,
        metavar="SYMBOL",
        help="Trading pair, e.g. BTCUSDT",
    )
    parser.add_argument(
        "--side",
        required=True,
        choices=["BUY", "SELL"],
        help="Order side: BUY or SELL",
    )
    parser.add_argument(
        "--type", "-t",
        dest="order_type",
        required=True,
        choices=["MARKET", "LIMIT", "STOP_MARKET"],
        help="Order type: MARKET, LIMIT, or STOP_MARKET",
    )
    parser.add_argument(
        "--quantity", "-q",
        required=True,
        type=float,
        metavar="QTY",
        help="Order quantity (base asset units)",
    )
    parser.add_argument(
        "--price", "-p",
        type=float,
        default=None,
        metavar="PRICE",
        help="Limit price (required for LIMIT orders)",
    )
    parser.add_argument(
        "--stop-price",
        type=float,
        default=None,
        metavar="STOP_PRICE",
        help="Stop price (required for STOP_MARKET orders)",
    )
    parser.add_argument(
        "--time-in-force",
        default="GTC",
        choices=["GTC", "IOC", "FOK"],
        help="Time in force for LIMIT orders (default: GTC)",
    )
    return parser


def main(argv: list[str] | None = None) -> int:
    print(BANNER)

    parser = build_parser()
    args = parser.parse_args(argv)

    logger.info(
        "CLI invoked | symbol=%s side=%s type=%s qty=%s price=%s stop_price=%s",
        args.symbol, args.side, args.order_type, args.quantity,
        args.price, args.stop_price,
    )

    # Validate inputs
    try:
        req = build_order_request(
            symbol=args.symbol,
            side=args.side,
            order_type=args.order_type,
            quantity=args.quantity,
            price=args.price,
            stop_price=args.stop_price,
        )
    except ValidationError as exc:
        print(f"\n[VALIDATION ERROR] {exc}\n")
        logger.error("Validation failed: %s", exc)
        return 2

    # Show request summary
    print("─" * 48)
    print("  ORDER REQUEST")
    print("─" * 48)
    print(req.summary())
    print("─" * 48)

    # Confirm
    try:
        confirm = input("\nProceed with this order? [y/N]: ").strip().lower()
    except (KeyboardInterrupt, EOFError):
        print("\nAborted.")
        return 0

    if confirm != "y":
        print("Order cancelled.")
        logger.info("User cancelled order.")
        return 0

    # Execute
    api_key, api_secret = _get_credentials()
    client = BinanceClient(api_key=api_key, api_secret=api_secret)

    print("\nSubmitting order…\n")
    result = place_order(client, req)

    print("─" * 48)
    print("  ORDER RESULT")
    print("─" * 48)
    print(result.display())
    print("─" * 48 + "\n")

    return 0 if result.success else 1


if __name__ == "__main__":
    sys.exit(main())
