"""Order construction and execution logic."""

from __future__ import annotations

from typing import Any

from bot.client import BinanceFuturesClient
from bot.validators import OrderInput


DEFAULT_LIMIT_TIME_IN_FORCE = "GTC"


class OrderService:
    """Build and execute Binance Futures orders."""

    def __init__(self, client: BinanceFuturesClient) -> None:
        self.client = client

    def build_order_payload(self, order: OrderInput) -> dict[str, str]:
        if order.order_type == "MARKET":
            return self._build_market_order(order)
        return self._build_limit_order(order)

    def execute(self, order: OrderInput) -> dict[str, Any]:
        payload = self.build_order_payload(order)

        response = self.client.place_order(payload)
        return {
            "request": payload,
            "response": response,
            "success": True,
        }

    @staticmethod
    def _build_market_order(order: OrderInput) -> dict[str, str]:
        return {
            "symbol": order.symbol,
            "side": order.side,
            "type": "MARKET",
            "quantity": str(order.quantity),
            "newOrderRespType": "RESULT",
        }

    @staticmethod
    def _build_limit_order(order: OrderInput) -> dict[str, str]:
        if order.price is None:
            raise ValueError("LIMIT order requires price.")

        return {
            "symbol": order.symbol,
            "side": order.side,
            "type": "LIMIT",
            "quantity": str(order.quantity),
            "price": str(order.price),
            "timeInForce": DEFAULT_LIMIT_TIME_IN_FORCE,
            "newOrderRespType": "RESULT",
        }
