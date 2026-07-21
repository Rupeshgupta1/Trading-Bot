"""
Thin wrapper around python-binance's Futures client, scoped to the
USDT-M Futures Testnet.

Keeping this as its own layer (separate from orders.py and cli.py) means:
- credentials / base URL config live in exactly one place
- API-level errors are caught and logged here, then re-raised as a
  single custom exception type that the rest of the app can handle
"""

import os

from binance.client import Client
from binance.exceptions import BinanceAPIException, BinanceOrderException

from .logging_config import get_logger

logger = get_logger(__name__)

# Binance retired the standalone testnet.binancefuture.com site in favor of
# "Demo Trading" API keys generated from within a regular Binance account.
# This is the current (2026) USDT-M Futures demo/testnet REST base URL.
FUTURES_TESTNET_BASE_URL = "https://demo-fapi.binance.com"


class BinanceClientError(Exception):
    """Raised for any failure talking to the Binance Futures Testnet API."""


class BinanceFuturesTestnetClient:
    """
    Wraps python-binance's Client, pointed at the Futures Testnet.

    Credentials are read from environment variables so that no secrets
    are ever hard-coded or committed:
        BINANCE_TESTNET_API_KEY
        BINANCE_TESTNET_API_SECRET
    """

    def __init__(self, api_key: str = None, api_secret: str = None):
        api_key = api_key or os.getenv("BINANCE_TESTNET_API_KEY")
        api_secret = api_secret or os.getenv("BINANCE_TESTNET_API_SECRET")

        if not api_key or not api_secret:
            raise BinanceClientError(
                "Missing API credentials. Set BINANCE_TESTNET_API_KEY and "
                "BINANCE_TESTNET_API_SECRET environment variables (see README)."
            )

        # python-binance's Client pings the SPOT API on init by default, and
        # testnet=True would point that ping at the spot testnet - not what
        # we want for a futures-only client. So we disable the automatic
        # ping (ping=False) and manually repoint FUTURES_URL at the Futures
        # Testnet base URL instead.
        try:
            self._client = Client(api_key, api_secret, testnet=False, ping=False)
            self._client.FUTURES_URL = FUTURES_TESTNET_BASE_URL + "/fapi"
        except Exception as e:
            logger.error("Failed to initialize Binance client: %s", str(e))
            raise BinanceClientError(f"Failed to initialize Binance client: {e}") from e

        logger.info("Initialized Binance Futures Testnet client (base_url=%s)", FUTURES_TESTNET_BASE_URL)

    def place_order(self, symbol: str, side: str, order_type: str, quantity: float, price: float = None) -> dict:
        """
        Places a MARKET or LIMIT order on Futures Testnet.
        Logs the outgoing request and the raw response (or error).
        Returns the raw order response dict from Binance on success.
        """
        params = {
            "symbol": symbol,
            "side": side,
            "type": order_type,
            "quantity": quantity,
        }

        if order_type == "LIMIT":
            params["price"] = price
            params["timeInForce"] = "GTC"  # Good-Til-Cancelled, required for LIMIT orders

        logger.info("Placing order | request=%s", params)

        try:
            response = self._client.futures_create_order(**params)
            logger.info("Order placed successfully | response=%s", response)
            return response

        except BinanceOrderException as e:
            logger.error("Order rejected by Binance | code=%s msg=%s | request=%s", e.code, e.message, params)
            raise BinanceClientError(f"Order rejected: {e.message} (code {e.code})") from e

        except BinanceAPIException as e:
            logger.error("Binance API error | code=%s msg=%s | request=%s", e.code, e.message, params)
            raise BinanceClientError(f"API error: {e.message} (code {e.code})") from e

        except Exception as e:
            # Covers network failures (requests.exceptions.ConnectionError, Timeout, etc.)
            logger.error("Network or unexpected error while placing order | error=%s | request=%s", str(e), params)
            raise BinanceClientError(f"Network or unexpected error: {e}") from e
