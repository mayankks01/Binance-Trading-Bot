"""Low-level Binance Futures Testnet REST client."""

from __future__ import annotations

import hashlib
import hmac
import time
from typing import Any
from urllib.parse import urlencode

import requests

from bot.logging_config import setup_logger

BASE_URL = "https://testnet.binancefuture.com"
logger = setup_logger("client")


class BinanceAPIError(Exception):
    """Raised when the Binance API returns an error response."""

    def __init__(self, code: int, message: str):
        self.code = code
        self.message = message
        super().__init__(f"Binance API error {code}: {message}")


class BinanceClient:
    """Thin wrapper around the Binance Futures Testnet REST API."""

    def __init__(self, api_key: str, api_secret: str):
        self._api_key = api_key
        self._api_secret = api_secret
        self._session = requests.Session()
        self._session.headers.update(
            {
                "X-MBX-APIKEY": self._api_key,
                "Content-Type": "application/json",
            }
        )

    # ------------------------------------------------------------------ #
    # Internal helpers                                                     #
    # ------------------------------------------------------------------ #

    def _sign(self, params: dict) -> dict:
        """Add server timestamp and HMAC-SHA256 signature to params."""
        params["timestamp"] = int(time.time() * 1000)
        query_string = urlencode(params)
        signature = hmac.new(
            self._api_secret.encode("utf-8"),
            query_string.encode("utf-8"),
            hashlib.sha256,
        ).hexdigest()
        params["signature"] = signature
        return params

    def _get(self, path: str, params: dict | None = None, signed: bool = False) -> Any:
        params = params or {}
        if signed:
            params = self._sign(params)
        url = BASE_URL + path
        logger.debug("GET %s | params=%s", url, {k: v for k, v in params.items() if k != "signature"})
        try:
            resp = self._session.get(url, params=params, timeout=10)
        except requests.RequestException as exc:
            logger.error("Network error on GET %s: %s", url, exc)
            raise
        return self._handle(resp)

    def _post(self, path: str, params: dict) -> Any:
        params = self._sign(params)
        url = BASE_URL + path
        logger.debug("POST %s | params=%s", url, {k: v for k, v in params.items() if k != "signature"})
        try:
            resp = self._session.post(url, params=params, timeout=10)
        except requests.RequestException as exc:
            logger.error("Network error on POST %s: %s", url, exc)
            raise
        return self._handle(resp)

    @staticmethod
    def _handle(resp: requests.Response) -> Any:
        try:
            data = resp.json()
        except ValueError:
            resp.raise_for_status()
            return resp.text

        if isinstance(data, dict) and "code" in data and data["code"] != 200:
            # Binance error codes are negative integers
            if isinstance(data["code"], int) and data["code"] < 0:
                logger.error("API error response: %s", data)
                raise BinanceAPIError(data["code"], data.get("msg", "Unknown error"))

        resp.raise_for_status()
        logger.debug("Response: %s", data)
        return data

    # ------------------------------------------------------------------ #
    # Public API                                                           #
    # ------------------------------------------------------------------ #

    def get_exchange_info(self) -> dict:
        """Fetch exchange info (symbols, filters, etc.)."""
        return self._get("/fapi/v1/exchangeInfo")

    def get_account(self) -> dict:
        """Fetch account balance and positions."""
        return self._get("/fapi/v2/account", signed=True)

    def new_order(
        self,
        symbol: str,
        side: str,
        order_type: str,
        quantity: float,
        price: float | None = None,
        stop_price: float | None = None,
        time_in_force: str = "GTC",
    ) -> dict:
        """Place a new order and return the raw API response."""
        params: dict[str, Any] = {
            "symbol": symbol,
            "side": side,
            "type": order_type,
            "quantity": quantity,
        }

        if order_type == "LIMIT":
            params["price"] = price
            params["timeInForce"] = time_in_force

        if order_type == "STOP_MARKET":
            params["stopPrice"] = stop_price

        logger.info(
    "Placing order -> symbol=%s side=%s type=%s qty=%s price=%s stopPrice=%s",
    symbol, side, order_type, quantity, price, stop_price,
)
        return self._post("/fapi/v1/order", params)
