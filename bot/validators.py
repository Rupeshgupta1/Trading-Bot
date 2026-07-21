"""
Input validation for order requests.

Keeping validation separate from both the CLI layer and the API client
layer means the same rules can be unit tested or reused (e.g. if a UI
is added later) without touching argparse or the Binance client.
"""

import re

VALID_SIDES = {"BUY", "SELL"}
VALID_ORDER_TYPES = {"MARKET", "LIMIT"}

# Basic sanity check for a USDT-M perpetual futures symbol, e.g. BTCUSDT.
# This intentionally does NOT hit the exchangeInfo endpoint, to keep the
# tool usable even if that endpoint is slow/unavailable; the exchange
# itself will still reject an unknown symbol with a clear API error.
SYMBOL_PATTERN = re.compile(r"^[A-Z0-9]{2,17}USDT$")


class ValidationError(ValueError):
    """Raised when CLI input fails validation before any API call is made."""


def validate_symbol(symbol: str) -> str:
    symbol = symbol.strip().upper()
    if not SYMBOL_PATTERN.match(symbol):
        raise ValidationError(
            f"Invalid symbol '{symbol}'. Expected a USDT-M futures symbol, e.g. BTCUSDT."
        )
    return symbol


def validate_side(side: str) -> str:
    side = side.strip().upper()
    if side not in VALID_SIDES:
        raise ValidationError(f"Invalid side '{side}'. Must be one of {sorted(VALID_SIDES)}.")
    return side


def validate_order_type(order_type: str) -> str:
    order_type = order_type.strip().upper()
    if order_type not in VALID_ORDER_TYPES:
        raise ValidationError(
            f"Invalid order type '{order_type}'. Must be one of {sorted(VALID_ORDER_TYPES)}."
        )
    return order_type


def validate_quantity(quantity: float) -> float:
    if quantity is None:
        raise ValidationError("Quantity is required.")
    try:
        quantity = float(quantity)
    except (TypeError, ValueError):
        raise ValidationError(f"Quantity must be a number, got '{quantity}'.")
    if quantity <= 0:
        raise ValidationError(f"Quantity must be greater than 0, got {quantity}.")
    return quantity


def validate_price(price, order_type: str):
    """
    Price is required for LIMIT orders and ignored for MARKET orders.
    Returns None for MARKET orders so callers can omit it from the payload.
    """
    if order_type == "MARKET":
        return None

    if price is None:
        raise ValidationError("Price is required for LIMIT orders.")
    try:
        price = float(price)
    except (TypeError, ValueError):
        raise ValidationError(f"Price must be a number, got '{price}'.")
    if price <= 0:
        raise ValidationError(f"Price must be greater than 0, got {price}.")
    return price


def validate_order_request(symbol, side, order_type, quantity, price):
    """
    Runs all field validators and returns a clean, normalized dict.
    Raises ValidationError on the first invalid field.
    """
    order_type = validate_order_type(order_type)
    return {
        "symbol": validate_symbol(symbol),
        "side": validate_side(side),
        "order_type": order_type,
        "quantity": validate_quantity(quantity),
        "price": validate_price(price, order_type),
    }
