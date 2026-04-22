"""Binance USD-M Futures REST API wrapper."""

from __future__ import annotations

import hashlib
import hmac
import logging
import os
import time
from typing import Any
from urllib.parse import urlencode

import requests

try:
    from dotenv import load_dotenv
except ImportError:  # pragma: no cover - installed through requirements.txt
    load_dotenv = None


DEFAULT_BASE_URL = "https://testnet.binancefuture.com"
ORDER_ENDPOINT = "/fapi/v1/order"
DEFAULT_RECV_WINDOW = 5000
REQUEST_TIMEOUT_SECONDS = 10
API_KEY_ENV_VARS = (
    "BINANCE_API_KEY",
    "BINANCE_FUTURES_API_KEY",
    "BINANCE_FUTURES_TESTNET_API_KEY",
)
API_SECRET_ENV_VARS = (
    "BINANCE_API_SECRET",
    "BINANCE_FUTURES_API_SECRET",
    "BINANCE_FUTURES_TESTNET_API_SECRET",
)


class MissingCredentialsError(RuntimeError):
    """Raised when Binance API credentials are not configured."""


class BinanceAPIError(RuntimeError):
    """Raised when Binance returns an API error response."""

    def __init__(self, status_code: int, message: str, payload: dict[str, Any] | None = None):
        super().__init__(f"Binance API error ({status_code}): {message}")
        self.status_code = status_code
        self.payload = payload or {}


class BinanceNetworkError(RuntimeError):
    """Raised when the network request to Binance fails."""


class BinanceFuturesClient:
    """Small signed REST client for Binance USD-M Futures Testnet."""

    def __init__(
        self,
        api_key: str | None = None,
        api_secret: str | None = None,
        base_url: str | None = None,
        timeout: int = REQUEST_TIMEOUT_SECONDS,
    ) -> None:
        if load_dotenv is not None:
            load_dotenv()

        self.api_key = api_key or self._get_first_env(API_KEY_ENV_VARS)
        self.api_secret = api_secret or self._get_first_env(API_SECRET_ENV_VARS)
        self.base_url = (base_url or os.getenv("BINANCE_FUTURES_BASE_URL") or DEFAULT_BASE_URL).rstrip("/")
        self.timeout = timeout
        self.session = requests.Session()

        if not self.api_key or not self.api_secret:
            raise MissingCredentialsError(
                "Missing API keys. Set BINANCE_API_KEY and BINANCE_API_SECRET."
            )

    def place_order(self, payload: dict[str, Any]) -> dict[str, Any]:
        """Place a signed order using POST /fapi/v1/order."""
        request_payload = {
            **payload,
            "recvWindow": DEFAULT_RECV_WINDOW,
            "timestamp": int(time.time() * 1000),
        }
        request_payload["signature"] = self._sign(request_payload)

        url = f"{self.base_url}{ORDER_ENDPOINT}"
        headers = {"X-MBX-APIKEY": self.api_key}

        logging.info("Binance order request: %s", self._redact_sensitive(request_payload))

        try:
            response = self.session.post(
                url,
                data=request_payload,
                headers=headers,
                timeout=self.timeout,
            )
        except requests.RequestException as exc:
            logging.exception("Network failure while placing Binance order")
            raise BinanceNetworkError(f"Network failure while placing order: {exc}") from exc

        response_payload = self._parse_response(response)
        logging.info("Binance order response: %s", response_payload)

        if response.status_code >= 400:
            message = response_payload.get("msg") or response.text or "Unknown Binance API error"
            logging.error("Binance API error: status=%s payload=%s", response.status_code, response_payload)
            raise BinanceAPIError(response.status_code, message, response_payload)

        return response_payload

    def _sign(self, payload: dict[str, Any]) -> str:
        query_string = urlencode(payload, doseq=True)
        return hmac.new(
            self.api_secret.encode("utf-8"),
            query_string.encode("utf-8"),
            hashlib.sha256,
        ).hexdigest()

    @staticmethod
    def _parse_response(response: requests.Response) -> dict[str, Any]:
        try:
            payload = response.json()
        except ValueError:
            payload = {"raw": response.text}
        return payload

    @staticmethod
    def _redact_sensitive(payload: dict[str, Any]) -> dict[str, Any]:
        redacted = dict(payload)
        if "signature" in redacted:
            redacted["signature"] = "***"
        return redacted

    @staticmethod
    def _get_first_env(names: tuple[str, ...]) -> str | None:
        for name in names:
            value = os.getenv(name)
            if value:
                return value
        return None
