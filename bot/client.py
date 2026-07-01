"""
Binance Futures Testnet API Client.
"""

import hashlib
import hmac
import logging
import time
from urllib.parse import urlencode

import httpx

from bot import BinanceAPIError, NetworkError

logger = logging.getLogger("trading_bot.client")

BASE_URL = "https://testnet.binancefuture.com"
REQUEST_TIMEOUT = 10


class BinanceClient:
    """Low-level API client for Binance Futures Testnet."""

    def __init__(self, api_key: str, api_secret: str):
        """Initialize the client and session."""
        if not api_key or not api_secret:
            raise ValueError(
                "API credentials are required. Set BINANCE_TESTNET_API_KEY "
                "and BINANCE_TESTNET_API_SECRET in the environment."
            )

        self.api_key = api_key
        self.api_secret = api_secret
        self._client = httpx.Client(
            base_url=BASE_URL,
            timeout=REQUEST_TIMEOUT,
            headers={"X-MBX-APIKEY": self.api_key},
        )
        logger.debug("BinanceClient initialized with base URL: %s", BASE_URL)

    def _generate_signature(self, query_string: str) -> str:
        """Generate HMAC-SHA256 signature."""
        return hmac.new(
            self.api_secret.encode("utf-8"),
            query_string.encode("utf-8"),
            hashlib.sha256,
        ).hexdigest()

    def _sign_params(self, params: dict) -> dict:
        """Add timestamp and HMAC-SHA256 signature to request parameters."""
        params = {**params}
        params["timestamp"] = int(time.time() * 1000)
        query_string = urlencode(params)
        params["signature"] = self._generate_signature(query_string)
        return params

    def _request(
        self,
        method: str,
        endpoint: str,
        params: dict | None = None,
        signed: bool = True,
    ) -> dict:
        """Send HTTP request to Binance API."""
        params = params or {}

        if signed:
            params = self._sign_params(params)

        logger.debug(
            "API Request: %s %s | Params: %s",
            method,
            endpoint,
            {k: v for k, v in params.items() if k != "signature"},
        )

        try:
            response = self._client.request(method, endpoint, params=params)
            logger.debug(
                "API Response: [%d] %s",
                response.status_code,
                response.text[:500],
            )
            data = response.json()

            if response.status_code >= 400:
                error_code = data.get("code", -1)
                error_msg = data.get("msg", "Unknown error")
                logger.error(
                    "Binance API error: [%d] %d - %s",
                    response.status_code,
                    error_code,
                    error_msg,
                )
                raise BinanceAPIError(response.status_code, error_code, error_msg)

            return data

        except httpx.TimeoutException as e:
            logger.error("Request timed out: %s %s - %s", method, endpoint, str(e))
            raise NetworkError(
                f"Request to {endpoint} timed out after {REQUEST_TIMEOUT}s. "
                f"Check network connectivity."
            ) from e

        except httpx.ConnectError as e:
            logger.error("Connection failed: %s %s - %s", method, endpoint, str(e))
            raise NetworkError(
                f"Failed to connect to Binance API at {BASE_URL}."
            ) from e

        except httpx.HTTPError as e:
            logger.error("HTTP error: %s %s - %s", method, endpoint, str(e))
            raise NetworkError(
                f"Network error during request to {endpoint}: {str(e)}"
            ) from e

    def place_order(
        self,
        symbol: str,
        side: str,
        order_type: str,
        quantity: float,
        price: float | None = None,
        stop_price: float | None = None,
        time_in_force: str | None = None,
    ) -> dict:
        """Place an order on the futures exchange."""
        params = {
            "symbol": symbol,
            "side": side,
            "type": order_type,
            "quantity": quantity,
        }

        if price is not None:
            params["price"] = price

        if stop_price is not None:
            params["stopPrice"] = stop_price

        if time_in_force is not None:
            params["timeInForce"] = time_in_force
        elif order_type == "LIMIT":
            params["timeInForce"] = "GTC"

        logger.info(
            "Placing %s %s order: %s %s @ %s",
            side, order_type, quantity, symbol, price or "MARKET",
        )

        return self._request("POST", "/fapi/v1/order", params)

    def get_exchange_info(self) -> dict:
        """Fetch exchange metadata and symbols info."""
        return self._request("GET", "/fapi/v1/exchangeInfo", signed=False)

    def get_account_info(self) -> dict:
        """Fetch account balances and open positions."""
        return self._request("GET", "/fapi/v2/account")

    def close(self):
        """Close connection pools."""
        self._client.close()
        logger.debug("BinanceClient connection closed.")
