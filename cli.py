"""CLI entry point for placing Binance Futures Testnet orders."""

from __future__ import annotations

import argparse
import logging
import sys
from typing import Any

from bot.client import BinanceAPIError, BinanceFuturesClient, BinanceNetworkError, MissingCredentialsError
from bot.logging_config import setup_logging
from bot.orders import OrderService
from bot.validators import ValidationError, validate_order_input


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Place MARKET and LIMIT orders on Binance Futures Testnet (USDT-M)."
    )
    parser.add_argument("--symbol", required=True, help="Trading symbol, e.g. BTCUSDT")
    parser.add_argument("--side", required=True, help="BUY or SELL")
    parser.add_argument("--type", required=True, help="MARKET or LIMIT")
    parser.add_argument("--quantity", required=True, help="Order quantity, e.g. 0.01")
    parser.add_argument("--price", help="Limit price. Required for LIMIT orders.")
    return parser


def print_order_summary(request: dict[str, Any]) -> None:
    print("\nOrder request summary")
    print("---------------------")
    print(f"Symbol:   {request.get('symbol')}")
    print(f"Side:     {request.get('side')}")
    print(f"Type:     {request.get('type')}")
    print(f"Quantity: {request.get('quantity')}")

    if request.get("type") == "LIMIT":
        print(f"Price:    {request.get('price')}")
        print(f"TIF:      {request.get('timeInForce')}")


def print_order_response(response: dict[str, Any]) -> None:
    print("\nOrder response")
    print("--------------")
    print(f"orderId:     {response.get('orderId', 'N/A')}")
    print(f"status:      {response.get('status', 'N/A')}")
    print(f"executedQty: {response.get('executedQty', 'N/A')}")
    print(f"avgPrice:    {response.get('avgPrice', 'N/A')}")


def main() -> int:
    setup_logging()
    parser = build_parser()
    args = parser.parse_args()

    try:
        order_input = validate_order_input(
            symbol=args.symbol,
            side=args.side,
            order_type=args.type,
            quantity=args.quantity,
            price=args.price,
        )

        client = BinanceFuturesClient()
        service = OrderService(client)
        request_payload = service.build_order_payload(order_input)

        print_order_summary(request_payload)
        print("\nSubmitting order...")

        result = service.execute(order_input)

        print_order_response(result["response"])
        print("\nFinal result: SUCCESS - order submitted.")
        return 0

    except ValidationError as exc:
        logging.error("Invalid CLI input: %s", exc)
        print(f"Input error: {exc}", file=sys.stderr)
    except MissingCredentialsError as exc:
        logging.error("Missing credentials: %s", exc)
        print(f"Configuration error: {exc}", file=sys.stderr)
    except BinanceAPIError as exc:
        logging.error("Binance API failure: %s", exc)
        print(f"Binance API error: {exc}", file=sys.stderr)
    except BinanceNetworkError as exc:
        logging.error("Network failure: %s", exc)
        print(f"Network error: {exc}", file=sys.stderr)
    except Exception as exc:
        logging.exception("Unexpected application error")
        print(f"Unexpected error: {exc}", file=sys.stderr)

    print("\nFinal result: FAILURE - order was not submitted.", file=sys.stderr)
    return 1


if __name__ == "__main__":
    raise SystemExit(main())
