"""Order placement logic – sits between the CLI and the raw API client."""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any

from bot.client import BinanceClient, BinanceAPIError
from bot.logging_config import setup_logger
from bot.validators import (
    ValidationError,
    validate_order_type,
    validate_price,
    validate_quantity,
    validate_side,
    validate_stop_price,
    validate_symbol,
)

logger = setup_logger("orders")


@dataclass
class OrderRequest:
    symbol: str
    side: str
    order_type: str
    quantity: float
    price: float | None = None
    stop_price: float | None = None

    def summary(self) -> str:
        parts = [
            f"  Symbol    : {self.symbol}",
            f"  Side      : {self.side}",
            f"  Type      : {self.order_type}",
            f"  Quantity  : {self.quantity}",
        ]
        if self.price is not None:
            parts.append(f"  Price     : {self.price}")
        if self.stop_price is not None:
            parts.append(f"  Stop Price: {self.stop_price}")
        return "\n".join(parts)


@dataclass
class OrderResult:
    success: bool
    order_id: int | None = None
    status: str | None = None
    executed_qty: str | None = None
    avg_price: str | None = None
    raw: dict[str, Any] = field(default_factory=dict)
    error: str | None = None

    def display(self) -> str:
        if not self.success:
            return f"  ✗ Order FAILED: {self.error}"
        lines = [
            f"  ✓ Order placed successfully!",
            f"  Order ID     : {self.order_id}",
            f"  Status       : {self.status}",
            f"  Executed Qty : {self.executed_qty}",
        ]
        if self.avg_price and float(self.avg_price) > 0:
            lines.append(f"  Avg Price    : {self.avg_price}")
        return "\n".join(lines)


def build_order_request(
    symbol: str,
    side: str,
    order_type: str,
    quantity: float | str,
    price: float | str | None = None,
    stop_price: float | str | None = None,
) -> OrderRequest:
    """Validate inputs and return a structured OrderRequest."""
    symbol = validate_symbol(symbol)
    side = validate_side(side)
    order_type = validate_order_type(order_type)
    quantity = validate_quantity(quantity)
    price = validate_price(price, order_type)
    stop_price = validate_stop_price(stop_price, order_type)
    return OrderRequest(
        symbol=symbol,
        side=side,
        order_type=order_type,
        quantity=quantity,
        price=price,
        stop_price=stop_price,
    )


def place_order(client: BinanceClient, req: OrderRequest) -> OrderResult:
    """Submit the order to Binance and return an OrderResult."""
    try:
        resp = client.new_order(
            symbol=req.symbol,
            side=req.side,
            order_type=req.order_type,
            quantity=req.quantity,
            price=req.price,
            stop_price=req.stop_price,
        )
        logger.info("Order response: %s", resp)
        return OrderResult(
            success=True,
            order_id=resp.get("orderId"),
            status=resp.get("status"),
            executed_qty=resp.get("executedQty"),
            avg_price=resp.get("avgPrice"),
            raw=resp,
        )
    except BinanceAPIError as exc:
        logger.error("BinanceAPIError while placing order: %s", exc)
        return OrderResult(success=False, error=str(exc))
    except Exception as exc:
        logger.error("Unexpected error while placing order: %s", exc)
        return OrderResult(success=False, error=f"Unexpected error: {exc}")
