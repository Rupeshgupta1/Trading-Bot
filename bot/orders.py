"""
Order placement logic: ties validation + the Binance client together and
shapes the result into a plain dict that's easy for the CLI layer to print,
independent of Binance's raw response schema.
"""

from .client import BinanceFuturesTestnetClient, BinanceClientError
from .logging_config import get_logger
from .validators import validate_order_request, ValidationError

logger = get_logger(__name__)


class OrderResult:
    """Simple container so the CLI doesn't need to know Binance's response schema."""

    def __init__(self, success: bool, request: dict, raw_response: dict = None, error: str = None):
        self.success = success
        self.request = request
        self.raw_response = raw_response or {}
        self.error = error

    @property
    def order_id(self):
        return self.raw_response.get("orderId")

    @property
    def status(self):
        return self.raw_response.get("status")

    @property
    def executed_qty(self):
        return self.raw_response.get("executedQty")

    @property
    def avg_price(self):
        # Binance returns avgPrice for MARKET orders once filled;
        # LIMIT orders that haven't filled yet may show "0" or omit it.
        return self.raw_response.get("avgPrice")


def place_order(client: BinanceFuturesTestnetClient, symbol, side, order_type, quantity, price=None) -> OrderResult:
    """
    Validates input, then places the order via the client.
    Never raises: all failures (validation, API, network) are captured
    into a failed OrderResult so the CLI can print a clean message either way.
    """
    try:
        clean = validate_order_request(symbol, side, order_type, quantity, price)
    except ValidationError as e:
        logger.warning("Validation failed for order request | error=%s", str(e))
        return OrderResult(success=False, request={"symbol": symbol, "side": side, "order_type": order_type,
                                                     "quantity": quantity, "price": price}, error=str(e))

    try:
        raw_response = client.place_order(
            symbol=clean["symbol"],
            side=clean["side"],
            order_type=clean["order_type"],
            quantity=clean["quantity"],
            price=clean["price"],
        )
        return OrderResult(success=True, request=clean, raw_response=raw_response)

    except BinanceClientError as e:
        return OrderResult(success=False, request=clean, error=str(e))
