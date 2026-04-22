"""Input validation helpers for CLI order requests."""

from __future__ import annotations

from dataclasses import dataclass
from decimal import Decimal, InvalidOperation
import re


VALID_SIDES = {"BUY", "SELL"}
VALID_ORDER_TYPES = {"MARKET", "LIMIT"}
SYMBOL_PATTERN = re.compile(r"^[A-Z0-9_]+$")


class ValidationError(ValueError):
    """Raised when user input fails validation."""


@dataclass(frozen=True)
class OrderInput:
    symbol: str
    side: str
    order_type: str
    quantity: Decimal
    price: Decimal | None = None


def _parse_positive_decimal(value: str, field_name: str) -> Decimal:
    try:
        parsed = Decimal(value)
    except (InvalidOperation, TypeError) as exc:
        raise ValidationError(f"{field_name} must be a valid number.") from exc

    if parsed <= 0:
        raise ValidationError(f"{field_name} must be greater than 0.")

    return parsed


def validate_order_input(
    symbol: str,
    side: str,
    order_type: str,
    quantity: str,
    price: str | None,
) -> OrderInput:
    """Validate and normalize an order request."""
    if not symbol:
        raise ValidationError("symbol is required.")

    if symbol != symbol.upper() or not SYMBOL_PATTERN.fullmatch(symbol):
        raise ValidationError("symbol must be an uppercase string, e.g. BTCUSDT.")

    if side not in VALID_SIDES:
        raise ValidationError("side must be BUY or SELL.")

    if order_type not in VALID_ORDER_TYPES:
        raise ValidationError("type must be MARKET or LIMIT.")

    parsed_quantity = _parse_positive_decimal(quantity, "quantity")
    parsed_price: Decimal | None = None

    if order_type == "LIMIT":
        if price is None:
            raise ValidationError("price is required for LIMIT orders.")
        parsed_price = _parse_positive_decimal(price, "price")
    elif price is not None:
        raise ValidationError("price is only allowed for LIMIT orders.")

    return OrderInput(
        symbol=symbol,
        side=side,
        order_type=order_type,
        quantity=parsed_quantity,
        price=parsed_price,
    )

