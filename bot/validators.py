"""Input validation for CLI arguments."""

from __future__ import annotations

VALID_SIDES = {"BUY", "SELL"}
VALID_ORDER_TYPES = {"MARKET", "LIMIT", "STOP_MARKET"}


class ValidationError(ValueError):
    """Raised when user-supplied input fails validation."""


def validate_symbol(symbol: str) -> str:
    """Return upper-cased symbol or raise ValidationError."""
    s = symbol.strip().upper()
    if not s or not s.isalpha():
        raise ValidationError(
            f"Invalid symbol '{symbol}'. Must be alphabetic, e.g. BTCUSDT."
        )
    return s


def validate_side(side: str) -> str:
    """Return upper-cased side or raise ValidationError."""
    s = side.strip().upper()
    if s not in VALID_SIDES:
        raise ValidationError(
            f"Invalid side '{side}'. Must be one of: {', '.join(sorted(VALID_SIDES))}."
        )
    return s


def validate_order_type(order_type: str) -> str:
    """Return upper-cased order type or raise ValidationError."""
    ot = order_type.strip().upper()
    if ot not in VALID_ORDER_TYPES:
        raise ValidationError(
            f"Invalid order type '{order_type}'. Must be one of: {', '.join(sorted(VALID_ORDER_TYPES))}."
        )
    return ot


def validate_quantity(quantity: float | str) -> float:
    """Return a positive float quantity or raise ValidationError."""
    try:
        q = float(quantity)
    except (TypeError, ValueError):
        raise ValidationError(f"Quantity '{quantity}' is not a valid number.")
    if q <= 0:
        raise ValidationError(f"Quantity must be greater than zero, got {q}.")
    return q


def validate_price(price: float | str | None, order_type: str) -> float | None:
    """Validate price based on order type."""
    if order_type in ("LIMIT", "STOP_MARKET"):
        if price is None:
            raise ValidationError(
                f"Price is required for {order_type} orders."
            )
        try:
            p = float(price)
        except (TypeError, ValueError):
            raise ValidationError(f"Price '{price}' is not a valid number.")
        if p <= 0:
            raise ValidationError(f"Price must be greater than zero, got {p}.")
        return p
    # MARKET order – price ignored
    return None


def validate_stop_price(stop_price: float | str | None, order_type: str) -> float | None:
    """Validate stop price for STOP_MARKET orders."""
    if order_type == "STOP_MARKET":
        if stop_price is None:
            raise ValidationError("Stop price is required for STOP_MARKET orders.")
        try:
            sp = float(stop_price)
        except (TypeError, ValueError):
            raise ValidationError(f"Stop price '{stop_price}' is not a valid number.")
        if sp <= 0:
            raise ValidationError(f"Stop price must be greater than zero, got {sp}.")
        return sp
    return None
